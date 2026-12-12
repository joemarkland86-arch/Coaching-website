// Native details keeps the menu usable before the homepage has rendered.
function closeExplore(event) {
  const menu = document.querySelector('.site-header details[open]');
  if (!menu) return;
  if (event.key === 'Escape') {
    menu.open = false;
    menu.querySelector('summary').focus();
  } else if (!menu.contains(event.target) || (event.type === 'click' && event.target.closest('a'))) {
    menu.open = false;
  }
}

document.addEventListener('click', closeExplore);
document.addEventListener('focusin', closeExplore);
document.addEventListener('keydown', function (event) {
  if (event.key === 'Escape') closeExplore(event);
});
