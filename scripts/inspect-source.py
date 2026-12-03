from pathlib import Path
import subprocess, json, base64, urllib.request
url="https://storage.googleapis.com/vidiq-user-videos/6d8b9950-2fee-4c9a-b789-76c0d441a57b/9c0c9eb8-cd48-4895-a149-3e35739c1896.mp4?GoogleAccessId=ai-proxy-20261001%40studious-pen-429.vid.io.iam.gserviceaccount.com&Expires=1796913789&Signature=J4NDuYMV%2FcCgdd98F4QJReb8qszPYloDDQtfeyfheN6Y7yDvkvwYNv6D9B%2FcUghcBp9vhbjwYqncCGNWNVWEtInPpT28NDh%2FXId%2BsHQ9F81uDLhpnelrJNXXSEvSLjIzN7oSwvMZkAOWMEpq2rT4XTBS3crG1581RwD6f1PYgpIHvkEAl9q3q9hGRhoPOqhJwO1Hqhh9aPLj4zChYubUlKQgjxoxWX7t0ao8WdR4h1LX0FJsh2KOeSnqZS4yCKMRCbOePKCb8XTsVCKUPg5bBVx3zvY42axEIDuHlv%2FJc%2BMEfvRJ7P6X5%2Fr7iJRJfar7VI6ARLjUf2ko70YpG4bNLQ%3D%3D"
out=Path("/tmp/hkrn"); out.mkdir(exist_ok=True)
video=out/"source.mp4"
request=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
with urllib.request.urlopen(request,timeout=120) as response, video.open("wb") as target:
    while True:
        chunk=response.read(1024*1024)
        if not chunk: break
        target.write(chunk)
info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration,size,format_name:stream=index,codec_name,profile,width,height,r_frame_rate,pix_fmt,codec_type","-of","json",str(video)],text=True))
dest=Path("_transfer/youtube-info.json"); dest.parent.mkdir(exist_ok=True,parents=True)
dest.write_text(json.dumps({"source_url":"https://youtu.be/HkrnMSTMN50","file_name":video.name,"probe":info},indent=2),encoding="utf-8")
preview=Path("_transfer/youtube-contact.jpg")
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(video),"-vf","fps=1/5,scale=384:-2,tile=5x4","-frames:v","1","-q:v","4",str(preview)],check=True)
Path("_transfer/youtube-contact.b64.txt").write_text(base64.b64encode(preview.read_bytes()).decode("ascii"),encoding="ascii")
print(f"Downloaded {video.stat().st_size} bytes, duration {info.get('format',{}).get('duration')}s")
