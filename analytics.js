// Google Tag Manager loads only after a visitor accepts analytics cookies.
// The choice is kept in this browser; /privacy/ has a button to change it.
(function () {
  const KEY = 'analytics-cookies';
  const ASK_AGAIN_AFTER = 182 * 24 * 60 * 60 * 1000; // six months

  function readChoice() {
    try {
      const saved = JSON.parse(localStorage.getItem(KEY));
      return saved && Date.now() - saved.at < ASK_AGAIN_AFTER ? saved.choice : null;
    } catch (e) { return null; }
  }
  function saveChoice(choice) {
    try { localStorage.setItem(KEY, JSON.stringify({ choice: choice, at: Date.now() })); } catch (e) {}
  }

  let loaded = false;
  function loadTagManager() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    function gtag() { dataLayer.push(arguments); }
    gtag('consent', 'default', {
      analytics_storage: 'granted',
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied'
    });
    gtag('js', new Date());
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-TXQ6RDNJ';
    document.head.appendChild(script);
  }

  function deleteAnalyticsCookies() {
    document.cookie.split('; ').forEach(function (pair) {
      const name = pair.split('=')[0];
      if (name !== '_ga' && !name.startsWith('_ga_')) return;
      const expired = name + '=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT';
      document.cookie = expired;
      document.cookie = expired + '; domain=' + location.hostname;
    });
  }

  function showBanner(moveFocus) {
    if (document.querySelector('.cookie-banner')) return;
    const banner = document.createElement('section');
    banner.className = 'cookie-banner';
    banner.setAttribute('aria-label', 'Analytics cookies');
    banner.innerHTML =
      '<p>Can I use Google Analytics cookies to see which pages people read? <a href="/privacy/">Privacy and cookies</a></p>' +
      '<div><button type="button" data-choice="declined">Decline</button><button type="button" data-choice="accepted">Accept</button></div>';
    banner.addEventListener('click', function (event) {
      const button = event.target.closest('button');
      if (!button) return;
      const choice = button.dataset.choice;
      saveChoice(choice);
      banner.remove();
      if (choice === 'accepted') loadTagManager();
      else {
        deleteAnalyticsCookies();
        if (loaded) return location.reload(); // stops a tag that is already running
      }
      showStatus();
      if (settings) settings.focus();
    });
    document.querySelector('.skip-link').after(banner);
    if (moveFocus) banner.querySelector('button').focus();
  }

  const settings = document.querySelector('[data-cookie-settings]');
  const status = document.querySelector('[data-cookie-status]');
  function showStatus() {
    if (!status) return;
    const choice = readChoice();
    status.textContent = choice === 'accepted' ? 'You’ve accepted analytics cookies in this browser.'
      : choice === 'declined' ? 'You’ve declined analytics cookies in this browser.'
      : 'You haven’t chosen yet, so analytics cookies are off.';
  }
  if (settings) settings.addEventListener('click', function () { showBanner(true); });

  showStatus();
  const choice = readChoice();
  if (choice === 'accepted') loadTagManager();
  else if (choice === 'declined') deleteAnalyticsCookies();
  else showBanner(false);
})();
