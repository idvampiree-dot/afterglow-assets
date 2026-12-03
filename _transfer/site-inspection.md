# Extracted site archive inspection

Archive bytes: 6160199
Files: 12

- afterglow-site/README.md (893 bytes)
- afterglow-site/assets/afterglow-demo.mp4 (3268947 bytes)
- afterglow-site/assets/screens/anti-aim.png (565925 bytes)
- afterglow-site/assets/screens/home.png (844770 bytes)
- afterglow-site/assets/screens/misc.png (567134 bytes)
- afterglow-site/assets/screens/ragebot.png (526271 bytes)
- afterglow-site/assets/screens/visuals.png (594912 bytes)
- afterglow-site/index.html (6671 bytes)
- afterglow-site/script.js (14016 bytes)
- afterglow-site/social-links.js (155 bytes)
- afterglow-site/start-local.bat (37 bytes)
- afterglow-site/styles.css (38844 bytes)

## HTML documents

### afterglow-site/index.html

--- HTML SOURCE ---
<!doctype html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#090909">
  <meta name="description" content="afterglow interface showcase by lenora">
  <title>afterglow — lenora</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <main class="site" id="top">
    <header class="topbar">
      <a class="wordmark" href="#top" aria-label="afterglow home">afterglow</a>
      <nav class="social-nav" aria-label="social links">
        <a class="social-link is-unconfigured" id="discordLink" href="#" aria-label="discord" title="add your discord invite in social-links.js">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.7 5.2a18 18 0 0 0-4.4-1.4l-.5 1a16.8 16.8 0 0 0-5.6 0l-.5-1a18 18 0 0 0-4.4 1.4C1.5 9.3.8 13.3 1.2 17.2a18 18 0 0 0 5.4 2.7l1.2-2a11.5 11.5 0 0 1-1.9-.9l.5-.4a12.8 12.8 0 0 0 11.2 0l.5.4a11.5 11.5 0 0 1-1.9.9l1.2 2a18 18 0 0 0 5.4-2.7c.5-4.5-.8-8.5-3.1-12Zm-12 9.6c-1.1 0-1.9-1-1.9-2.2s.8-2.2 1.9-2.2 1.9 1 1.9 2.2-.8 2.2-1.9 2.2Zm8.6 0c-1.1 0-1.9-1-1.9-2.2s.8-2.2 1.9-2.2 1.9 1 1.9 2.2-.8 2.2-1.9 2.2Z"/></svg>
          <span>discord</span>
        </a>
        <a class="social-link is-unconfigured" id="telegramLink" href="#" aria-label="telegram" title="add your telegram link in social-links.js">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.4 4.2 18.2 19c-.2 1.1-.9 1.4-1.8.8l-4.8-3.5-2.3 2.2c-.3.3-.5.5-1 .5l.4-4.9 9-8.1c.4-.4-.1-.6-.6-.2L6 12.7l-4.7-1.5c-1-.3-1-1 .2-1.5l18.3-7.1c.9-.3 1.8.2 1.6 1.6Z"/></svg>
          <span>telegram</span>
        </a>
      </nav>
      <button class="theme-toggle" id="themeToggle" type="button" aria-label="switch theme">
        <span class="theme-icon" aria-hidden="true">◐</span><span id="themeLabel">light</span>
      </button>
    </header>

    <div class="page-viewport" id="pageViewport">
      <div class="page-book" id="pageBook">
        <section class="book-face book-front" aria-label="showcase page">
    <section class="showcase" aria-label="afterglow menu">
      <aside class="section-copy" aria-live="polite" aria-atomic="true">
        <div class="section-copy-meta"><span id="sectionNumber">01 / 05</span><span class="section-copy-mark"></span></div>
        <h1 id="sectionTitle">home</h1>
        <p id="sectionDescription">the command center. a clear view of your setup, session and configuration — composed to keep every essential within reach.</p>
        <div class="section-copy-rule"></div>
        <p class="section-copy-foot">crafted with intent<br>built to stay precise</p>
      </aside>

      <div class="menu-column">
        <div class="stage" id="stage">
          <div class="tilt-shell" id="tiltShell">
            <div class="flip-card" id="flipCard">
              <section class="face face-front" id="frontFace" aria-label="current menu section"></section>
              <section class="face face-back" id="backFace" aria-label="next menu section"></section>
            </div>
          </div>
          <div class="stage-shadow" aria-hidden="true"></div>
        </div>
      </div>

      <aside class="side-actions" aria-label="purchase">
        <a class="side-purchase is-unconfigured" id="purchaseLink" href="#" aria-disabled="true" title="add your purchase link in social-links.js">
          <svg class="purchase-symbol" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 4h2l2.25 11.1a2 2 0 0 0 1.96 1.6h8.95a2 2 0 0 0 1.94-1.5L22 8H6"/><path d="M9.5 20h.01M18 20h.01"/></svg>
          <span>purchase</span>
        </a>
      </aside>
    </section>
        </section>

        <section class="book-face book-back" id="pricingFace" aria-label="pricing page">
          <div class="pricing-page">
            <div class="pricing-heading">
              <div class="pricing-kicker"><span>afterglow</span><i></i><span>access / 02</span></div>
              <h1>choose your <em>build.</em></h1>
              <p>three release tracks. one uncompromising standard.</p>
              <button class="pricing-back" id="backToShowcase" type="button">
                <span aria-hidden="true">←</span> back to showcase
              </button>
            </div>

            <div class="pricing-plans" aria-label="available plans">
              <button class="price-card" type="button" data-plan="beta" aria-pressed="false">
                <span class="price-card-top"><span>01 / preview</span><span class="price-dot"></span></span>
                <span class="price-name">beta</span>
                <span class="price-caption">early access</span>
                <span class="price-amount"><strong>2 500 ₽</strong><small>/ $30.17</small></span>
                <span class="price-card-bottom">explore what comes next <b>↗</b></span>
              </button>

              <button class="price-card" type="button" data-plan="stable" aria-pressed="false">
                <span class="price-card-top"><span>02 / release</span><span class="price-dot"></span></span>
                <span class="price-name">stable</span>
                <span class="price-caption">the current standard</span>
                <span class="price-amount"><strong>1 250 ₽</strong><small>/ $15.09</small></span>
                <span class="price-card-bottom">built for consistency <b>↗</b></span>
              </button>

              <button class="price-card" type="button" data-plan="dev" aria-pressed="false">
                <span class="price-card-top"><span>03 / development</span><span class="price-dot"></span></span>
                <span class="price-name">dev</span>
                <span class="price-caption">the evolving branch</span>
                <span class="price-amount"><strong>5 000 ₽</strong><small>/ $60.35</small></span>
                <span class="price-card-bottom">closer to the process <b>↗</b></span>
              </button>
            </div>

            <div class="pricing-footer">
              <span>all prices are listed in rubles</span>
              <span>usd estimates · 02 dec 2026 · mid-market rate</span>
              <span>03 plans / 01 standard</span>
            </div>
          </div>
        </section>
      </div>
    </div>
  </main>
  <script src="social-links.js"></script>
  <script src="script.js"></script>
</body>
</html>

--- END HTML ---

## Media references

### afterglow-site/script.js
- assets/afterglow-demo.mp4?v=3x-20261202c-edge1
- assets/screens/anti-aim.png?v=3x-20261202c-edge1
- assets/screens/home.png?v=3x-20261202c-edge1
- assets/screens/misc.png?v=3x-20261202c-edge1
- assets/screens/ragebot.png?v=3x-20261202c-edge1
- assets/screens/visuals.png?v=3x-20261202c-edge1