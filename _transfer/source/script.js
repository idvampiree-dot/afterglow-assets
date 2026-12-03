(() => {
  'use strict';

  const sections = [
    'home',
    'ragebot',
    'anti-aim',
    'visuals',
    'misc'
  ];

  const screenAssets = [
    'assets/screens/home.png?v=3x-20261202c-edge1',
    'assets/screens/ragebot.png?v=3x-20261202c-edge1',
    'assets/screens/anti-aim.png?v=3x-20261202c-edge1',
    'assets/screens/visuals.png?v=3x-20261202c-edge1',
    'assets/screens/misc.png?v=3x-20261202c-edge1'
  ];

  // Source ranges are mapped to the 2.5x speed-up capture.
  const demoSegments = [
    [0.08, 5.08],
    [5.32, 12.68],
    [12.92, 25.88],
    [26.12, 35.08],
    [35.32, 49.88]
  ];

  const front = document.getElementById('frontFace');
  const back = document.getElementById('backFace');
  const flipCard = document.getElementById('flipCard');
  const tiltShell = document.getElementById('tiltShell');
  const stage = document.getElementById('stage');
  const pageViewport = document.getElementById('pageViewport');
  const pageBook = document.getElementById('pageBook');
  const purchaseLink = document.getElementById('purchaseLink');
  const backToShowcase = document.getElementById('backToShowcase');
  const themeToggle = document.getElementById('themeToggle');
  const themeLabel = document.getElementById('themeLabel');
  const sectionNumber = document.getElementById('sectionNumber');
  const sectionTitle = document.getElementById('sectionTitle');
  const sectionDescription = document.getElementById('sectionDescription');

  const sectionCopy = [
    {
      title: 'home',
      description: 'the command center. a clear view of your setup, session and configuration — composed to keep every essential within reach.'
    },
    {
      title: 'ragebot',
      description: 'ffi links the lua layer with the client’s internal interfaces. ragebot features work at game level, with targeting and movement integrated into the client instead of sitting apart as detached add-ons.'
    },
    {
      title: 'anti-aim',
      description: 'within behavior, defensive states, delay timing and anti-bruteforce responses can be tuned independently. layered tweaks offer exceptional control without getting in the way of comfortable, consistent play.'
    },
    {
      title: 'visuals',
      description: 'clarity with character. overlays, world elements, indicators and a considered presentation — every detail has its place.'
    },
    {
      title: 'misc',
      description: 'the finishing layer. practical utilities and subtle quality-of-life features that complete the afterglow experience.'
    }
  ];

  let current = 0;
  let busy = false;
  let lastWheel = 0;
  let transitionTimer = null;
  let demoToken = 0;
  const pad = value => String(value + 1).padStart(2, '0');

  function screenshotFace(index) {
    const name = sections[index];
    return `
      <div class="screenshot-stage">
        <img class="screen-still" src="${screenAssets[index]}" alt="${name} menu" draggable="false">
        <video class="screen-motion" muted playsinline preload="none" disablepictureinpicture aria-label="${name} interaction demo">
          <source src="assets/afterglow-demo.mp4?v=3x-20261202c-edge1" type='video/mp4'>
        </video>
        <div class="screen-hotspots" aria-label="menu navigation">
          <div class="screen-native-tabs" role="tablist" aria-label="menu sections">
            ${sections.map((item, i) => `<button type="button" role="tab" aria-selected="${i === index}" data-section="${i}" aria-label="open ${item}" title="${item}"></button>`).join('')}
          </div>
        </div>
      </div>`;
  }

  function bindMenuNavigation(root) {
    root.querySelectorAll('button[data-section]').forEach(button => {
      button.addEventListener('click', event => {
        event.preventDefault();
        event.stopPropagation();
        goTo(Number(button.dataset.section));
      });
    });
  }

  function setFace(root, index) {
    root.innerHTML = screenshotFace(index);
    bindMenuNavigation(root);
  }

  function syncSectionCopy() {
    const copy = sectionCopy[current];
    if (!copy) return;
    if (sectionNumber) sectionNumber.textContent = `${pad(current)} / ${pad(sections.length - 1)}`;
    if (sectionTitle) sectionTitle.textContent = copy.title;
    if (sectionDescription) sectionDescription.textContent = copy.description;
  }

  function stopSectionDemo(root) {
    demoToken++;
    const video = root && root.querySelector('.screen-motion');
    if (!video) return;
    video.pause();
    const frame = video.closest('.screenshot-stage');
    if (frame) frame.classList.remove('is-playing');
  }

  function playSectionDemo(root, index) {
    if (index < 0 || index >= demoSegments.length) return;
    const video = root.querySelector('.screen-motion');
    const frame = video && video.closest('.screenshot-stage');
    if (!video || !frame) return;

    const token = ++demoToken;
    const [start, end] = demoSegments[index];
    let started = false;

    const onTime = () => {
      if (token !== demoToken) return;
      if (video.currentTime >= end) {
        video.pause();
        frame.classList.remove('is-playing');
        video.removeEventListener('timeupdate', onTime);
      }
    };

    const startPlayback = () => {
      if (started || token !== demoToken || !video.isConnected) return;
      started = true;
      video.currentTime = start;
      video.addEventListener('timeupdate', onTime);
      const onSeeked = () => {
        if (token !== demoToken || !video.isConnected) return;
        video.play().then(() => {
          if (token === demoToken) frame.classList.add('is-playing');
        }).catch(() => frame.classList.remove('is-playing'));
      };
      video.addEventListener('seeked', onSeeked, { once: true });
      if (video.readyState >= 2 && Math.abs(video.currentTime - start) < 0.08) onSeeked();
    };

    video.addEventListener('loadedmetadata', startPlayback, { once: true });
    video.load();
    if (video.readyState >= 1) startPlayback();
  }

  function goTo(next) {
    if (busy || next < 0 || next >= sections.length || next === current) return;
    busy = true;
    stopSectionDemo(front);
    setFace(back, next);
    tiltShell.classList.add('is-turning');
    flipCard.style.transition = 'transform 900ms cubic-bezier(.18,.76,.2,1)';
    flipCard.style.transform = 'rotateY(180deg)';

    if (transitionTimer) clearTimeout(transitionTimer);
    transitionTimer = window.setTimeout(() => {
      current = next;
      syncSectionCopy();
      front.innerHTML = back.innerHTML;
      bindMenuNavigation(front);
      playSectionDemo(front, current);
      setFace(back, (current + 1) % sections.length);
      flipCard.style.transition = 'none';
      flipCard.style.transform = 'rotateY(0deg)';
      void flipCard.offsetWidth;
      flipCard.style.transition = '';
      tiltShell.classList.remove('is-turning');
      busy = false;
    }, 930);
  }

  let pageTurning = false;
  let lastPageWheel = 0;
  let pageTurnTimer = null;

  function showPricing() {
    if (!pageBook || pageTurning || pageBook.classList.contains('is-pricing')) return;
    pageTurning = true;
    stopSectionDemo(front);
    pageBook.classList.add('is-pricing');
    pageViewport.classList.add('is-turning');
    if (pageTurnTimer) clearTimeout(pageTurnTimer);
    pageTurnTimer = window.setTimeout(() => {
      pageTurning = false;
      pageViewport.classList.remove('is-turning');
    }, 1080);
  }

  function showShowcase() {
    if (!pageBook || pageTurning || !pageBook.classList.contains('is-pricing')) return;
    pageTurning = true;
    pageBook.classList.remove('is-pricing');
    pageViewport.classList.add('is-turning');
    if (pageTurnTimer) clearTimeout(pageTurnTimer);
    pageTurnTimer = window.setTimeout(() => {
      pageTurning = false;
      pageViewport.classList.remove('is-turning');
      playSectionDemo(front, current);
    }, 1080);
  }

  if (backToShowcase) backToShowcase.addEventListener('click', showShowcase);

  document.querySelectorAll('.price-card').forEach(card => {
    card.addEventListener('click', () => {
      document.querySelectorAll('.price-card').forEach(item => {
        const selected = item === card;
        item.classList.toggle('is-selected', selected);
        item.setAttribute('aria-pressed', selected ? 'true' : 'false');
      });
    });
  });

  pageViewport.addEventListener('wheel', event => {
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

  function syncTheme() {
    const light = document.documentElement.dataset.theme === 'light';
    themeLabel.textContent = light ? 'dark' : 'light';
    themeToggle.querySelector('.theme-icon').textContent = light ? '☼' : '◐';
    document.querySelector('meta[name="theme-color"]').content = light ? '#f0f0ed' : '#090909';
  }

  function setTheme(theme) {
    document.documentElement.dataset.theme = theme === 'light' ? 'light' : 'dark';
    try { localStorage.setItem('afterglow-theme', document.documentElement.dataset.theme); } catch (_) {}
    syncTheme();
  }

  function setupSocialLink(id, value, label) {
    const anchor = document.getElementById(id);
    if (!anchor) return;
    const url = typeof value === 'string' ? value.trim() : '';
    if (/^https:\/\//i.test(url) && !/your[-_ ]?(invite|channel)|example\.com/i.test(url)) {
      anchor.href = url;
      anchor.target = '_blank';
      anchor.rel = 'noopener noreferrer';
      anchor.classList.remove('is-unconfigured');
      anchor.removeAttribute('aria-disabled');
      anchor.title = `open ${label}`;
    } else {
      anchor.href = '#';
      anchor.setAttribute('aria-disabled', 'true');
      anchor.classList.add('is-unconfigured');
      anchor.title = `add your ${label} link in social-links.js`;
      anchor.addEventListener('click', event => event.preventDefault());
    }
  }

  themeToggle.addEventListener('click', () => {
    setTheme(document.documentElement.dataset.theme === 'light' ? 'dark' : 'light');
  });

  stage.addEventListener('wheel', event => {
    if (event.target.closest('input,select,button')) return;
    event.preventDefault();
    if (busy || pageTurning || Math.abs(event.deltaY) < 2) return;
    const now = Date.now();
    if (now - lastWheel < 950) return;
    lastWheel = now;
    if (event.deltaY > 0 && current === sections.length - 1) {
      showPricing();
      return;
    }
    goTo(Math.max(0, Math.min(sections.length - 1, current + (event.deltaY > 0 ? 1 : -1))));
  }, { passive: false });

  window.addEventListener('keydown', event => {
    if (event.target.closest('input,select,textarea,button,a')) return;
    if (event.key === 'PageDown') { event.preventDefault(); showPricing(); return; }
    if (event.key === 'PageUp' || event.key === 'Escape') { event.preventDefault(); showShowcase(); return; }
    if (['ArrowDown', 'ArrowRight'].includes(event.key)) {
      if (event.target.closest('input,select,textarea,button,a')) return;
      event.preventDefault();
      goTo(Math.min(sections.length - 1, current + 1));
    }
    if (['ArrowUp', 'ArrowLeft'].includes(event.key)) {
      if (event.target.closest('input,select,textarea,button,a')) return;
      event.preventDefault();
      goTo(Math.max(0, current - 1));
    }
  });

  let touchY = 0;
  stage.addEventListener('touchstart', event => { touchY = event.touches[0].clientY; }, { passive: true });
  stage.addEventListener('touchend', event => {
    const delta = touchY - event.changedTouches[0].clientY;
    if (Math.abs(delta) > 36) goTo(Math.max(0, Math.min(sections.length - 1, current + (delta > 0 ? 1 : -1))));
  }, { passive: true });

  let px = 0, py = 0, tx = 0, ty = 0, pressure = 0, targetPressure = 0, last = performance.now();
  stage.addEventListener('pointermove', event => {
    const rect = stage.getBoundingClientRect();
    tx = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    ty = ((event.clientY - rect.top) / rect.height) * 2 - 1;
    targetPressure = 1;
  });
  stage.addEventListener('pointerleave', () => { tx = 0; ty = 0; targetPressure = 0; });

  function animate(now) {
    const delta = Math.min(40, now - last);
    last = now;
    const ease = 1 - Math.pow(.89, delta / 16.67);
    px += (tx - px) * ease;
    py += (ty - py) * ease;
    pressure += (targetPressure - pressure) * ease;
    const rotateX = -py * 2.1 * pressure;
    const rotateY = px * 2.8 * pressure;
    const retreat = -13 * pressure;
    if (!tiltShell.classList.contains('is-turning')) {
      tiltShell.style.transform = `translateZ(${retreat}px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(${1 - .004 * pressure})`;
    }
    requestAnimationFrame(animate);
  }

  const socials = window.AFTERGLOW_SOCIAL_LINKS || {};
  setupSocialLink('discordLink', socials.discord, 'discord');
  setupSocialLink('telegramLink', socials.telegram, 'telegram');
  if (purchaseLink) {
    purchaseLink.href = '#pricing';
    purchaseLink.classList.remove('is-unconfigured');
    purchaseLink.removeAttribute('aria-disabled');
    purchaseLink.title = 'view plans';
    purchaseLink.addEventListener('click', event => { event.preventDefault(); showPricing(); });
  }

  let savedTheme = 'dark';
  try { savedTheme = localStorage.getItem('afterglow-theme') || 'dark'; } catch (_) {}
  document.documentElement.dataset.theme = savedTheme === 'light' ? 'light' : 'dark';
  setFace(front, 0);
  setFace(back, 1);
  syncSectionCopy();
  syncTheme();
  playSectionDemo(front, 0);
  requestAnimationFrame(animate);
})();
