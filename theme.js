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
    color.content = dark ? '#161817' : '#f8f7f2';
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
  theme.addEventListener('click', toggle);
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
