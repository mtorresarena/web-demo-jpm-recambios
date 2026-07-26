(() => {
  const menu = document.querySelector('.mobile-menu');
  if (!menu) return;

  const toggle = menu.querySelector('summary');
  const nav = menu.querySelector('#nav');
  const syncState = () => {
    const open = menu.open;
    toggle.setAttribute('aria-expanded', String(open));
    nav.dataset.open = String(open);
  };

  menu.addEventListener('toggle', syncState);
  menu.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => {
      menu.removeAttribute('open');
      syncState();
    });
  });

  menu.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menu.open) {
      menu.removeAttribute('open');
      syncState();
      toggle.focus();
    }
  });

  document.addEventListener('click', (event) => {
    if (menu.open && !menu.contains(event.target)) {
      menu.removeAttribute('open');
      syncState();
    }
  });

  syncState();
})();
