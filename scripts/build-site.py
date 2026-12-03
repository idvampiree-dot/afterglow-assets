from pathlib import Path
import base64, zipfile, shutil, subprocess, json, os

ROOT = Path(".")
parts = sorted((ROOT / "_transfer").glob("site16-*.txt"))
if len(parts) != 21:
    raise SystemExit(f"Expected 21 original archive chunks; got {len(parts)}")
encoded = "".join(p.read_text(encoding="ascii") for p in parts)
archive = base64.b64decode("".join(encoded.split()))

unpacked = Path("/tmp/site16-unpacked")
shutil.rmtree(unpacked, ignore_errors=True)
unpacked.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(Path("/tmp/site16.zip"), "w") as z:
    pass
zip_path = Path("/tmp/site16-build-source.zip")
zip_path.write_bytes(archive)
with zipfile.ZipFile(zip_path) as z:
    z.extractall(unpacked)
site = unpacked / "afterglow-site"
assets = site / "assets"
assets.mkdir(exist_ok=True)

source = Path("/tmp/hkrn/source.mp4")
if not source.exists():
    raise SystemExit("Imported source video is missing: /tmp/hkrn/source.mp4")

def run(cmd):
    subprocess.run(cmd, check=True)

# Re-encode the original menu-demo asset for reliable browser playback and fast progressive start.
demo = assets / "afterglow-demo.mp4"
demo_tmp = assets / "afterglow-demo-fixed.mp4"
run([
    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(demo),
    "-map", "0:v:0", "-map", "0:a?",
    "-vf", "format=yuv420p",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
    "-profile:v", "high", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
    str(demo_tmp)
])
demo_tmp.replace(demo)

# Keep the complete 84-second recording. Only create two focus windows from the same footage:
# left/top = the Skeet watermark settings panel; center/right = the live in-game watermark.
for name, x in (("feature-watermark-menu.mp4", 0), ("feature-watermark-game.mp4", 384)):
    target = assets / name
    vf = f"crop=1536:864:{x}:0,scale=1920:1080:flags=lanczos,setsar=1,fps=60,format=yuv420p"
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
        "-map", "0:v:0", "-map", "0:a?",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
        str(target)
    ])

# Posters are extracted from the cropped outputs, so the still image and motion framing match.
for name, time_s, poster in (
    ("feature-watermark-menu.mp4", "12", "feature-watermark-menu-poster.jpg"),
    ("feature-watermark-game.mp4", "42", "feature-watermark-game-poster.jpg")
):
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", time_s, "-i", str(assets / name), "-frames:v", "1", "-q:v", "2",
        str(assets / poster)
    ])

feature_html = """
        <section class="feature-overview" id="featureOverview" aria-labelledby="featureOverviewTitle">
          <div class="feature-overview-head">
            <div class="feature-overview-heading">
              <div class="feature-kicker"><span>afterglow</span><i></i><span>capabilities / 02</span></div>
              <h2 id="featureOverviewTitle">feature <em>overview.</em></h2>
              <p>two details, shown in context — from the client settings to the live in-game result.</p>
            </div>
            <div class="feature-controls" aria-label="feature carousel controls">
              <span class="feature-count" id="featureCount">01 / 02</span>
              <button class="feature-arrow" type="button" data-feature-step="-1" aria-label="previous feature">←</button>
              <button class="feature-arrow" type="button" data-feature-step="1" aria-label="next feature">→</button>
            </div>
          </div>

          <div class="feature-viewport" id="featureViewport" role="region" aria-roledescription="carousel" aria-label="Afterglow feature videos">
            <div class="feature-track" id="featureTrack">
              <article class="feature-slide is-active" data-feature-slide="0" aria-label="1 of 2: watermark setup">
                <div class="feature-media">
                  <video class="feature-video" controls playsinline preload="metadata" poster="assets/feature-watermark-menu-poster.jpg">
                    <source src="assets/feature-watermark-menu.mp4" type="video/mp4">
                  </video>
                  <span class="feature-media-tag">01 / skeet settings</span>
                </div>
                <div class="feature-slide-copy">
                  <span class="feature-slide-index">01 — configuration</span>
                  <h3>watermark setup</h3>
                  <p>The settings window, isolated from the gameplay so the controls stay readable while the original recording continues in full.</p>
                  <span class="feature-slide-note">full recording · focused menu view</span>
                </div>
              </article>

              <article class="feature-slide" data-feature-slide="1" aria-label="2 of 2: in-game watermark" aria-hidden="true">
                <div class="feature-media">
                  <video class="feature-video" controls playsinline preload="metadata" poster="assets/feature-watermark-game-poster.jpg">
                    <source src="assets/feature-watermark-game.mp4" type="video/mp4">
                  </video>
                  <span class="feature-media-tag">02 / live in-game</span>
                </div>
                <div class="feature-slide-copy">
                  <span class="feature-slide-index">02 — in context</span>
                  <h3>the live watermark</h3>
                  <p>The same recording, focused on the watermark as it appears during gameplay — not a mockup or a recreated overlay.</p>
                  <span class="feature-slide-note">full recording · focused game view</span>
                </div>
              </article>
            </div>
          </div>

          <div class="feature-footer">
            <div class="feature-pagination" aria-label="choose feature slide">
              <button type="button" class="feature-dot is-active" data-feature-index="0" aria-label="show watermark setup" aria-pressed="true"></button>
              <button type="button" class="feature-dot" data-feature-index="1" aria-label="show in-game watermark" aria-pressed="false"></button>
            </div>
            <span class="feature-footer-hint">scroll to continue <b>↓</b></span>
          </div>
        </section>
"""

index_path = site / "index.html"
html = index_path.read_text(encoding="utf-8")
marker = '        </section>\n\n        <section class="book-face book-back"'
if marker not in html:
    raise SystemExit("Could not locate the end of the showcase front page in index.html")
html = html.replace(marker, '        </section>\n' + feature_html + '\n        <section class="book-face book-back"', 1)
index_path.write_text(html, encoding="utf-8")

css_add = """
/* feature overview: a scrollable, two-slide showcase beneath the menu */
.book-front {
  overflow-x: hidden;
  overflow-y: auto;
  scrollbar-width: none;
  overscroll-behavior-y: contain;
}
.book-front::-webkit-scrollbar { display: none; }
.book-front > .showcase {
  height: calc(100vh - 76px);
  min-height: 520px;
  flex: 0 0 auto;
}
.feature-overview {
  width: 100%;
  min-height: 600px;
  padding: clamp(38px, 6vw, 82px) clamp(8px, 1.4vw, 20px) clamp(34px, 4vw, 56px);
  border-top: 1px solid var(--line);
  background: var(--page);
  scroll-margin-top: 18px;
}
.feature-overview-head {
  display: flex;
  justify-content: space-between;
  align-items: end;
  gap: 24px;
  margin: 0 auto 26px;
}
.feature-overview-heading { max-width: 700px; }
.feature-kicker {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  font: 500 9px/1 "IBM Plex Mono", monospace;
  letter-spacing: .1em;
  text-transform: lowercase;
  margin-bottom: 17px;
}
.feature-kicker i { display: block; width: 22px; height: 1px; background: var(--accent); }
.feature-overview-heading h2 {
  margin: 0;
  color: var(--text);
  font: 500 clamp(34px, 4vw, 56px)/.98 "DM Sans", sans-serif;
  letter-spacing: -.075em;
  text-transform: lowercase;
}
.feature-overview-heading h2 em { color: var(--muted); font-style: normal; }
.feature-overview-heading p {
  max-width: 42em;
  margin: 13px 0 0;
  color: var(--muted);
  font: 400 12px/1.7 "DM Sans", sans-serif;
}
.feature-controls { display: flex; align-items: center; gap: 8px; flex: 0 0 auto; }
.feature-count {
  margin-right: 8px;
  color: var(--muted);
  font: 500 9px/1 "IBM Plex Mono", monospace;
  letter-spacing: .1em;
}
.feature-arrow {
  width: 38px;
  height: 38px;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  background: transparent;
  color: var(--text);
  font: 16px/1 "IBM Plex Mono", monospace;
  cursor: pointer;
  transition: background .2s ease, color .2s ease, border-color .2s ease;
}
.feature-arrow:hover { background: var(--text); color: var(--page); border-color: var(--text); }
.feature-viewport {
  width: 100%;
  overflow: hidden;
  border: 1px solid var(--line-strong);
  background: var(--menu-bg);
}
.feature-track {
  display: flex;
  width: 100%;
  transform: translateX(0);
  transition: transform .68s cubic-bezier(.2,.72,.18,1);
  will-change: transform;
}
.feature-slide {
  flex: 0 0 100%;
  min-width: 0;
  display: grid;
  grid-template-columns: minmax(0, 1.65fr) minmax(235px, .7fr);
  align-items: stretch;
  background: var(--menu-bg);
}
.feature-media {
  min-width: 0;
  position: relative;
  aspect-ratio: 16 / 9;
  overflow: hidden;
  background: #050505;
  border-right: 1px solid var(--line);
}
.feature-video {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
  background: #050505;
}
.feature-media-tag {
  position: absolute;
  top: 13px;
  left: 14px;
  z-index: 2;
  padding: 8px 9px;
  border: 1px solid rgba(255,255,255,.2);
  background: rgba(5,5,5,.78);
  color: #ededed;
  font: 500 8px/1 "IBM Plex Mono", monospace;
  letter-spacing: .09em;
  text-transform: lowercase;
  pointer-events: none;
}
.feature-slide-copy {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: flex-start;
  min-width: 0;
  padding: clamp(20px, 3vw, 42px);
}
.feature-slide-index {
  color: var(--muted);
  font: 500 8px/1 "IBM Plex Mono", monospace;
  letter-spacing: .12em;
  text-transform: lowercase;
}
.feature-slide-copy h3 {
  margin: 16px 0 12px;
  color: var(--text);
  font: 500 clamp(24px, 2.5vw, 34px)/1.05 "DM Sans", sans-serif;
  letter-spacing: -.065em;
  text-transform: lowercase;
}
.feature-slide-copy p {
  margin: 0;
  max-width: 28em;
  color: var(--muted);
  font: 400 11px/1.8 "DM Sans", sans-serif;
}
.feature-slide-note {
  margin-top: 27px;
  padding-top: 12px;
  width: 100%;
  border-top: 1px solid var(--line);
  color: var(--subtle);
  font: 500 8px/1.4 "IBM Plex Mono", monospace;
  letter-spacing: .06em;
  text-transform: lowercase;
}
.feature-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding-top: 15px;
}
.feature-pagination { display: flex; align-items: center; gap: 8px; }
.feature-dot {
  width: 22px;
  height: 3px;
  padding: 0;
  border: 0;
  background: var(--line-strong);
  cursor: pointer;
  transition: width .25s ease, background .25s ease;
}
.feature-dot.is-active { width: 38px; background: var(--accent); }
.feature-footer-hint {
  color: var(--subtle);
  font: 500 8px/1 "IBM Plex Mono", monospace;
  letter-spacing: .1em;
  text-transform: lowercase;
}
.feature-footer-hint b { color: var(--muted); font-size: 12px; font-weight: 400; margin-left: 5px; }
@media (max-width: 980px) {
  .book-front > .showcase { height: calc(100svh - 56px); min-height: 500px; }
  .feature-overview { min-height: 0; padding: 36px 4px 34px; }
  .feature-slide { grid-template-columns: minmax(0, 1.3fr) minmax(205px, .7fr); }
  .feature-slide-copy { padding: 20px; }
}
@media (max-width: 640px) {
  .book-front > .showcase { height: calc(100svh - 56px); min-height: 510px; }
  .feature-overview-head { align-items: flex-end; gap: 12px; margin-bottom: 17px; }
  .feature-overview-heading h2 { font-size: 32px; }
  .feature-overview-heading p { font-size: 10px; }
  .feature-controls { gap: 5px; }
  .feature-count { font-size: 8px; margin-right: 2px; }
  .feature-arrow { width: 31px; height: 31px; }
  .feature-slide { grid-template-columns: 1fr; }
  .feature-media { border-right: 0; border-bottom: 1px solid var(--line); }
  .feature-slide-copy { padding: 18px; }
  .feature-slide-copy h3 { margin: 11px 0 8px; font-size: 25px; }
  .feature-slide-copy p { font-size: 10px; line-height: 1.65; }
  .feature-slide-note { margin-top: 16px; }
}
@media (prefers-reduced-motion: reduce) {
  .feature-track, .feature-arrow, .feature-dot { transition-duration: .01ms !important; }
}
"""
css_path = site / "styles.css"
css_path.write_text(css_path.read_text(encoding="utf-8") + "\n" + css_add, encoding="utf-8")

js_path = site / "script.js"
js = js_path.read_text(encoding="utf-8")

def replace_once(text, old, new, label):
    if old not in text:
        raise SystemExit(f"Could not patch JS section: {label}")
    return text.replace(old, new, 1)

start = js.index("  function playSectionDemo(root, index) {")
end = js.index("  function goTo(next) {", start)
new_play = """  function playSectionDemo(root, index) {
    if (index < 0 || index >= demoSegments.length) return;
    const video = root.querySelector('.screen-motion');
    const frame = video && video.closest('.screenshot-stage');
    if (!video || !frame) return;

    const token = ++demoToken;
    const [start, end] = demoSegments[index];
    video.pause();
    video.muted = true;
    video.playsInline = true;
    video.preload = 'metadata';
    let finished = false;

    const fail = () => {
      if (token !== demoToken) return;
      video.pause();
      frame.classList.remove('is-playing');
    };

    const onTime = () => {
      if (token !== demoToken || finished) return;
      if (video.currentTime >= Math.min(end, video.duration || end)) {
        finished = true;
        video.pause();
        frame.classList.remove('is-playing');
        video.removeEventListener('timeupdate', onTime);
      }
    };

    const ready = () => {
      if (token !== demoToken || !video.isConnected) return;
      const duration = Number.isFinite(video.duration) ? video.duration : end;
      const seekTo = Math.max(0, Math.min(start, Math.max(0, duration - 0.15)));
      const begin = () => {
        if (token !== demoToken || !video.isConnected) return;
        video.removeEventListener('seeked', begin);
        video.addEventListener('timeupdate', onTime);
        video.play().then(() => {
          if (token === demoToken) frame.classList.add('is-playing');
        }).catch(fail);
      };
      video.addEventListener('seeked', begin, { once: true });
      try {
        video.currentTime = seekTo;
        if (video.readyState >= 2 && Math.abs(video.currentTime - seekTo) < 0.04) begin();
      } catch (_) {
        fail();
      }
    };

    video.addEventListener('error', fail, { once: true });
    if (video.readyState >= 1) ready();
    else {
      video.addEventListener('loadedmetadata', ready, { once: true });
      video.load();
    }
  }

"""
js = js[:start] + new_play + js[end:]

# scroll the feature section into view after the fifth menu screen, rather than flipping to pricing immediately.
scroll_helper = """  function scrollToFeatureOverview() {
    const frontPage = document.querySelector('.book-front');
    const featureOverview = document.getElementById('featureOverview');
    if (frontPage && featureOverview) {
      frontPage.scrollTo({ top: featureOverview.offsetTop, behavior: 'smooth' });
    } else {
      showPricing();
    }
  }

"""
js = replace_once(js, "  function showPricing() {", scroll_helper + "  function showPricing() {", "feature scroll helper")
js = replace_once(js, "    stopSectionDemo(front);\n    pageBook.classList.add('is-pricing');", "    stopSectionDemo(front);\n    pauseFeatureVideos();\n    pageBook.classList.add('is-pricing');", "pause feature videos when opening pricing")
js = replace_once(js, "      pageViewport.classList.remove('is-turning');\n      playSectionDemo(front, current);", "      pageViewport.classList.remove('is-turning');\n      const frontPage = document.querySelector('.book-front');\n      if (frontPage) frontPage.scrollTo({ top: 0, behavior: 'instant' });\n      playSectionDemo(front, current);", "reset front scroll on return")
js = replace_once(js, "    if (event.deltaY > 0 && current === sections.length - 1) {\n      showPricing();\n      return;\n    }", "    if (event.deltaY > 0 && current === sections.length - 1) {\n      scrollToFeatureOverview();\n      return;\n    }", "route from showcase to feature overview")

old_wheel = """  pageViewport.addEventListener('wheel', event => {
    if (event.target.closest('#stage')) return;
    const now = Date.now();
    if (now - lastPageWheel < 1100 || pageTurning) return;
    const isPricing = pageBook.classList.contains('is-pricing');
    if (!isPricing && event.deltaY > 8) {
      event.preventDefault();
      lastPageWheel = now;
      showPricing();
      return;
    }
    if (isPricing && event.deltaY < -8) {
      const pricing = document.querySelector('.pricing-page');
      if (pricing && pricing.scrollTop > 0) return;
      event.preventDefault();
      lastPageWheel = now;
      showShowcase();
    }
  }, { passive: false });
"""
new_wheel = """  pageViewport.addEventListener('wheel', event => {
    if (event.target.closest('#stage')) return;
    const now = Date.now();
    if (now - lastPageWheel < 1100 || pageTurning) return;
    const isPricing = pageBook.classList.contains('is-pricing');
    if (!isPricing && event.deltaY > 8) {
      const frontPage = document.querySelector('.book-front');
      if (frontPage && frontPage.scrollTop + frontPage.clientHeight < frontPage.scrollHeight - 8) return;
      event.preventDefault();
      lastPageWheel = now;
      showPricing();
      return;
    }
    if (isPricing && event.deltaY < -8) {
      const pricing = document.querySelector('.pricing-page');
      if (pricing && pricing.scrollTop > 0) return;
      event.preventDefault();
      lastPageWheel = now;
      showShowcase();
    }
  }, { passive: false });
"""
js = replace_once(js, old_wheel, new_wheel, "allow front page to scroll down to feature overview")

feature_js = """
  const featureTrack = document.getElementById('featureTrack');
  const featureViewport = document.getElementById('featureViewport');
  const featureSlides = Array.from(document.querySelectorAll('[data-feature-slide]'));
  const featureDots = Array.from(document.querySelectorAll('[data-feature-index]'));
  const featureCount = document.getElementById('featureCount');
  let activeFeature = 0;

  function pauseFeatureVideos() {
    featureSlides.forEach(slide => {
      const video = slide.querySelector('video');
      if (video) video.pause();
    });
  }

  function setFeature(next) {
    if (!featureSlides.length || !featureTrack) return;
    activeFeature = (next + featureSlides.length) % featureSlides.length;
    featureTrack.style.transform = 'translateX(-' + (activeFeature * 100) + '%)';
    featureSlides.forEach((slide, index) => {
      const active = index === activeFeature;
      slide.classList.toggle('is-active', active);
      slide.setAttribute('aria-hidden', active ? 'false' : 'true');
      const video = slide.querySelector('video');
      if (video && !active) video.pause();
    });
    featureDots.forEach((dot, index) => {
      const active = index === activeFeature;
      dot.classList.toggle('is-active', active);
      dot.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    if (featureCount) {
      featureCount.textContent = String(activeFeature + 1).padStart(2, '0') + ' / ' + String(featureSlides.length).padStart(2, '0');
    }
  }

  document.querySelectorAll('[data-feature-step]').forEach(button => {
    button.addEventListener('click', () => setFeature(activeFeature + Number(button.dataset.featureStep)));
  });
  featureDots.forEach(dot => {
    dot.addEventListener('click', () => setFeature(Number(dot.dataset.featureIndex)));
  });

  let featureTouchX = 0;
  if (featureViewport) {
    featureViewport.addEventListener('touchstart', event => {
      featureTouchX = event.touches[0].clientX;
    }, { passive: true });
    featureViewport.addEventListener('touchend', event => {
      const delta = featureTouchX - event.changedTouches[0].clientX;
      if (Math.abs(delta) > 42) setFeature(activeFeature + (delta > 0 ? 1 : -1));
    }, { passive: true });
  }
  setFeature(0);

"""
js = replace_once(js, "  themeToggle.addEventListener('click'", feature_js + "  themeToggle.addEventListener('click'", "feature carousel logic")
js = js.replace('preload="none" disablepictureinpicture', 'preload="metadata" muted playsinline disablepictureinpicture')
js = js.replace('assets/afterglow-demo.mp4?v=3x-20261202c-edge1', 'assets/afterglow-demo.mp4?v=20261203-h264')
js_path.write_text(js, encoding="utf-8")

# Basic static sanity checks before packaging.
if "feature-watermark-menu.mp4" not in html or "feature-watermark-game.mp4" not in html:
    raise SystemExit("Feature video markup is incomplete")
if "function setFeature(next)" not in js or "function pauseFeatureVideos()" not in js:
    raise SystemExit("Feature carousel script is incomplete")
for name in ("feature-watermark-menu.mp4", "feature-watermark-game.mp4", "afterglow-demo.mp4"):
    p = assets / name
    if not p.exists() or p.stat().st_size < 100_000:
        raise SystemExit(f"Video asset missing or unexpectedly small: {name}")

out_dir = ROOT / "_out"
out_dir.mkdir(exist_ok=True)
zip_out = out_dir / "afterglow-site-fixed.zip"
if zip_out.exists():
    zip_out.unlink()
with zipfile.ZipFile(zip_out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=5) as z:
    for p in sorted(site.rglob("*")):
        if p.is_file():
            rel = (Path("afterglow-site") / p.relative_to(site)).as_posix()
            # MP4/JPEG/PNG payloads are already compressed.
            z.write(p, arcname=rel, compress_type=zipfile.ZIP_STORED if p.suffix.lower() in (".mp4", ".png", ".jpg", ".jpeg") else zipfile.ZIP_DEFLATED)

summary = {
    "archive": zip_out.name,
    "archive_bytes": zip_out.stat().st_size,
    "site_files": sum(1 for p in site.rglob("*") if p.is_file()),
    "videos": {}
}
for name in ("afterglow-demo.mp4", "feature-watermark-menu.mp4", "feature-watermark-game.mp4"):
    p = assets / name
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_name,width,height,r_frame_rate,pix_fmt",
        "-of", "json", str(p)
    ], text=True))
    summary["videos"][name] = {"bytes": p.stat().st_size, "probe": probe}
(ROOT / "_out/build-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
