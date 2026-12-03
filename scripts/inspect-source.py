from pathlib import Path
import subprocess, json, base64
url="https://youtu.be/HkrnMSTMN50"
out=Path("/tmp/hkrn")
out.mkdir(exist_ok=True)
subprocess.run(["python","-m","pip","install","--quiet","yt-dlp"],check=True)
subprocess.run(["yt-dlp","--no-warnings","--no-playlist","-f","bv*[height<=1440]+ba/b[height<=1440]","--merge-output-format","mp4","-o",str(out/"source.%(ext)s"),url],check=True)
candidates=list(out.glob("source.*"))
video=next((p for p in candidates if p.suffix.lower() in (".mp4",".mkv",".webm",".mov")),None)
if not video: raise SystemExit("yt-dlp downloaded no video file")
info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration,size,format_name:stream=index,codec_name,profile,width,height,r_frame_rate,pix_fmt,codec_type","-of","json",str(video)],text=True))
dest=Path("_transfer/youtube-info.json"); dest.parent.mkdir(exist_ok=True,parents=True)
dest.write_text(json.dumps({"source_url":url,"file_name":video.name,"probe":info},indent=2),encoding="utf-8")
preview=Path("_transfer/youtube-contact.jpg")
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(video),"-vf","fps=1/5,scale=400:-2,tile=4x5","-frames:v","1","-q:v","4",str(preview)],check=True)
(Path("_transfer/youtube-contact.b64.txt")).write_text(base64.b64encode(preview.read_bytes()).decode("ascii"),encoding="ascii")
print(f"Downloaded {video.stat().st_size} bytes, duration {info.get('format',{}).get('duration')}s")
