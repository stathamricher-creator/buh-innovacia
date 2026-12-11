(() => {
  'use strict';
  const source = new URLSearchParams(location.search).get('utm_source')?.toLowerCase();
  if (!['yandex', 'vk', 'max'].includes(source)) return;
  document.querySelectorAll('[data-source-link]').forEach(link => {
    link.addEventListener('click', () => {
      const url = new URL(link.href);
      if (url.origin !== location.origin || url.pathname === location.pathname) return;
      url.searchParams.set('utm_source', source);
      link.href = url.href;
    });
  });
})();
