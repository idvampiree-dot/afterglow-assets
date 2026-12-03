from pathlib import Path
import base64, zipfile, re, json, subprocess, shutil
root=Path(".")
parts=sorted((root/"_transfer").glob("site16-*.txt"))
if len(parts)!=21:
    raise SystemExit(f"Expected 21 archive chunks, found {len(parts)}")
encoded="".join(p.read_text(encoding="ascii") for p in parts)
archive=base64.b64decode("".join(encoded.split()))
zpath=Path("/tmp/site16.zip"); zpath.write_bytes(archive)
out=Path("/tmp/site16-unpacked"); shutil.rmtree(out, ignore_errors=True); out.mkdir(exist_ok=True)
with zipfile.ZipFile(zpath) as z: z.extractall(out)
files=sorted(p for p in out.rglob("*") if p.is_file())
lines=["# Extracted site archive inspection","",f"Archive bytes: {len(archive)}",f"Files: {len(files)}",""]
for p in files:
    rel=p.relative_to(out).as_posix(); lines.append(f"- {rel} ({p.stat().st_size} bytes)")
lines += ["","## HTML documents",""]
htmls=[p for p in files if p.suffix.lower() in (".html",".htm")]
for p in htmls:
    rel=p.relative_to(out).as_posix()
    try: txt=p.read_text(encoding="utf-8")
    except UnicodeDecodeError: txt=p.read_text(encoding="latin-1")
    lines += [f"### {rel}","","--- HTML SOURCE ---",txt,"--- END HTML ---",""]
lines += ["## Media references",""]
for p in [p for p in files if p.suffix.lower() in (".html",".css",".js")]:
    try: txt=p.read_text(encoding="utf-8")
    except Exception: continue
    rel=p.relative_to(out).as_posix()
    refs=sorted(set(re.findall(r"""[^\s"'<>]+\.(?:mp4|webm|mov|m4v|ogg|jpg|jpeg|png|webp|svg)(?:\?[^\s"'<>]*)?""",txt,re.I)))
    if refs:
        lines.append(f"### {rel}"); lines.extend(f"- {x}" for x in refs)
(root/"_transfer/site-inspection.md").write_text("\n".join(lines),encoding="utf-8")
site=out/"afterglow-site"
source=root/"_transfer/source"; source.mkdir(parents=True,exist_ok=True)
for name in ("index.html","styles.css","script.js","social-links.js","README.md"):
    p=site/name
    if p.exists():
        dest=source/name
        shutil.copy2(p,dest)
video=site/"assets/afterglow-demo.mp4"
info={}
if video.exists():
    cmd=["ffprobe","-v","error","-show_entries","format=duration,size,format_name:stream=index,codec_name,profile,width,height,r_frame_rate,pix_fmt,codec_type","-of","json",str(video)]
    info=json.loads(subprocess.check_output(cmd,text=True))
    (root/"_transfer/video-info.json").write_text(json.dumps(info,indent=2),encoding="utf-8")
    duration=float(info.get("format",{}).get("duration",0))
    previews=root/"_transfer/previews"; previews.mkdir(parents=True,exist_ok=True)
    for i,t in enumerate(sorted(set([0, min(1,duration/3), min(3,duration/2), max(0,duration-0.2)]))):
        jpg=previews/f"frame-{i:02d}.jpg"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",str(t),"-i",str(video),"-frames:v","1","-vf","scale=960:-2","-q:v","5",str(jpg)],check=True)
        (previews/f"frame-{i:02d}.b64.txt").write_text(base64.b64encode(jpg.read_bytes()).decode("ascii"),encoding="ascii")
print(f"Extracted {len(files)} files; embedded video: {info.get('format',{}).get('duration')} sec; codec(s): {[x.get('codec_name') for x in info.get('streams',[])]}")
