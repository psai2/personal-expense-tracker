
const root = document.documentElement;
const themeButtons = document.querySelectorAll('[data-theme-toggle]');

function updateThemeButtons() {
  const darkMode = root.dataset.theme === 'dark';

  themeButtons.forEach(button => {
    button.textContent = darkMode ? '☀ Light mode' : '☾ Dark mode';
    button.setAttribute('aria-pressed', String(darkMode));
  });
}

themeButtons.forEach(button => {
  button.addEventListener('click', () => {
    const theme = root.dataset.theme === 'dark'
      ? 'light'
      : 'dark';

    root.dataset.theme = theme;

    try {
      localStorage.setItem('pet-theme', theme);
    } catch (error) {
      // The theme still works if browser storage is unavailable.
    }

    updateThemeButtons();
  });
});

updateThemeButtons();

const sidebar = document.getElementById('sidebar');
const menuToggle = document.getElementById('menu-toggle');

if (sidebar && menuToggle) {

  function closeSidebar() {
    sidebar.classList.remove('open');
    menuToggle.setAttribute('aria-expanded', 'false');
  }

  menuToggle.addEventListener('click', () => {
    const isOpen = sidebar.classList.toggle('open');

    menuToggle.setAttribute(
      'aria-expanded',
      String(isOpen)
    );
  });

  document.addEventListener('click', event => {
    if (!sidebar.contains(event.target) &&
      !menuToggle.contains(event.target)) {
      closeSidebar();
    }
  });

  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      closeSidebar();
    }
  });
}
