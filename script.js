(function() {
  const root = document.documentElement;
  const prefersLight = window.matchMedia('(prefers-color-scheme: light)').matches;
  const saved = localStorage.getItem('theme');
  if (saved === 'light' || (!saved && prefersLight)) {
    root.classList.add('light');
  }

  const nav = document.getElementById('site-nav');
  const navToggle = document.querySelector('.nav-toggle');
  const navMenu = document.getElementById('nav-menu');
  const themeToggle = document.getElementById('theme-toggle');
  const year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  function setTheme(isLight) {
    root.classList.toggle('light', isLight);
    localStorage.setItem('theme', isLight ? 'light' : 'dark');
    if (themeToggle) {
      themeToggle.setAttribute('aria-pressed', String(isLight));
      themeToggle.textContent = isLight ? 'Dark' : 'Light';
    }
  }

  // Initialize toggle label/state to match current theme
  setTheme(root.classList.contains('light'));

  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const isLight = !root.classList.contains('light');
      setTheme(isLight);
    });
  }

  if (navToggle && nav && navMenu) {
    function updateNav(open) {
      nav.dataset.open = String(open);
      navToggle.setAttribute('aria-expanded', String(open));
    }

    navToggle.addEventListener('click', () => {
      const open = nav.dataset.open !== 'true';
      updateNav(open);
    });

    // Close menu when clicking a link
    navMenu.addEventListener('click', (e) => {
      const target = e.target;
      if (target && target.tagName === 'A') updateNav(false);
    });
  }

  // Smooth scroll for in-page anchors
  document.addEventListener('click', (e) => {
    const anchor = e.target.closest('a[href^="#"]');
    if (!anchor) return;
    const id = anchor.getAttribute('href');
    if (!id || id.length < 2) return;
    const el = document.querySelector(id);
    if (!el) return;
    e.preventDefault();
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    history.replaceState(null, '', id);
  });

  // Simple form handling (client-side only)
  const form = document.getElementById('contact-form');
  const statusEl = document.querySelector('.form-status');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const formData = new FormData(form);
      const name = String(formData.get('name') || '').trim();
      const email = String(formData.get('email') || '').trim();
      const message = String(formData.get('message') || '').trim();
      if (!name || !email || !message) {
        if (statusEl) statusEl.textContent = 'Please fill in all fields.';
        return;
      }
      try {
        await new Promise((r) => setTimeout(r, 700));
        if (statusEl) statusEl.textContent = 'Thanks! Your message has been sent (demo).';
        form.reset();
      } catch (err) {
        if (statusEl) statusEl.textContent = 'Something went wrong. Please try again.';
      }
    });
  }
})();
