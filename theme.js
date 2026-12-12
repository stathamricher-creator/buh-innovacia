(() => {
  'use strict';
  const root = document.documentElement;
  const theme = document.getElementById('theme');
  const icon = document.getElementById('themeIcon');
  const color = document.querySelector('meta[name=theme-color]');
  const system = matchMedia('(prefers-color-scheme: dark)');
  let explicit = false;
  try { explicit = ['light', 'dark'].includes(localStorage.getItem('buh-theme')); } catch {}

  function showTheme() {
    const dark = root.dataset.theme === 'dark';
    theme.setAttribute('aria-pressed', String(dark));
    theme.title = dark ? 'Включить светлую тему' : 'Включить тёмную тему';
    color.content = dark ? '#0b1424' : '#f4f7fb';
    icon.innerHTML = dark
      ? '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.5 1.5m11.2 11.2 1.5 1.5m0-14.2-1.5 1.5M6.4 17.6l-1.5 1.5"/>'
      : '<path d="M20.5 15.4A8.8 8.8 0 0 1 8.6 3.5a8.8 8.8 0 1 0 11.9 11.9Z"/>';
  }
  function toggle() {
    explicit = true;
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('buh-theme', root.dataset.theme); } catch {}
    showTheme();
  }
  theme.addEventListener('click', () => {
    if (!document.startViewTransition || matchMedia('(prefers-reduced-motion: reduce)').matches || root.classList.contains('economy')) {
      toggle();
      return;
    }
    const rect = theme.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;
    const radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    root.classList.add('theme-transition');
    const transition = document.startViewTransition(toggle);
    transition.ready.then(() => {
      root.animate({ clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${radius}px at ${x}px ${y}px)`] },
        { duration: 360, easing: 'cubic-bezier(.2,.8,.2,1)', pseudoElement: '::view-transition-new(root)' });
    }).catch(() => {});
    transition.finished.finally(() => root.classList.remove('theme-transition'));
  });
  system.addEventListener?.('change', event => {
    if (explicit) return;
    root.dataset.theme = event.matches ? 'dark' : 'light';
    showTheme();
  });
  navigator.connection?.addEventListener?.('change', () => {
    root.classList.toggle('economy', navigator.connection.saveData === true);
  });
  showTheme();
})();
