from pathlib import Path
import base64, zipfile, re
root=Path('.')
parts=sorted((root/'_transfer').glob('site16-*.txt'))
if len(parts)!=21:
    raise SystemExit(f'Expected 21 archive chunks, found {len(parts)}')
encoded=''.join(p.read_text(encoding='ascii').strip() for p in parts)
archive=base64.b64decode(''.join(encoded.split()))
zpath=Path('/tmp/site16.zip'); zpath.write_bytes(archive)
out=Path('/tmp/site16-unpacked'); out.mkdir(exist_ok=True)
with zipfile.ZipFile(zpath) as z: z.extractall(out)
files=sorted(p for p in out.rglob('*') if p.is_file())
lines=['# Extracted site archive inspection','',f'Archive bytes: {len(archive)}',f'Files: {len(files)}','']
for p in files:
    rel=p.relative_to(out).as_posix(); lines.append(f'- {rel} ({p.stat().st_size} bytes)')
lines += ['', '## HTML documents', '']
htmls=[p for p in files if p.suffix.lower() in ('.html','.htm')]
for p in htmls:
    rel=p.relative_to(out).as_posix()
    try: txt=p.read_text(encoding='utf-8')
    except UnicodeDecodeError: txt=p.read_text(encoding='latin-1')
    lines += [f'### {rel}', '', '--- HTML SOURCE ---', txt[:35000], '--- END HTML ---', '']
lines += ['## Media references','']
for p in [p for p in files if p.suffix.lower() in ('.html','.css','.js')]:
    try: txt=p.read_text(encoding='utf-8')
    except Exception: continue
    rel=p.relative_to(out).as_posix()
    refs=sorted(set(re.findall(r"[^\\s\\\"'<>]+\\.(?:mp4|webm|mov|m4v|ogg|jpg|jpeg|png|webp|svg)(?:\\?[^\\s\\\"'<>]*)?",txt,re.I)))
    if refs:
        lines.append(f'### {rel}'); lines.extend(f'- {x}' for x in refs)
(root/'_transfer/site-inspection.md').write_text('\\n'.join(lines),encoding='utf-8')
print(f'Extracted {len(files)} files; archive {len(archive)} bytes')
