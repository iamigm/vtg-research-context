/* Browser history controls shared by family, detail and comparison views. */
(() => {
  // The parent viewer already provides the navigation bar, even while media loads.
  if (window !== window.top && document.documentElement.hasAttribute('data-experiment-detail')) {
    document.querySelectorAll('[data-experiment-home]').forEach(bar => bar.hidden = true);
  }
  function refresh() {
    const navigation = window.navigation;
    document.querySelectorAll('[data-history-back]').forEach(button => {
      button.disabled = navigation ? !navigation.canGoBack : history.length <= 1;
    });
    document.querySelectorAll('[data-history-forward]').forEach(button => {
      // Older browsers do not expose the forward stack; history.forward() is safe at its end.
      button.disabled = navigation ? !navigation.canGoForward : false;
    });
  }
  document.addEventListener('click', event => {
    const button = event.target.closest('[data-history-back], [data-history-forward], [data-refresh-current]');
    if (!button || button.disabled) return;
    if (button.hasAttribute('data-refresh-current')) {
      const refresh = new CustomEvent('experiment-refresh', {cancelable: true});
      if (window.dispatchEvent(refresh)) location.reload();
      return;
    }
    if (button.hasAttribute('data-history-back')) history.back(); else history.forward();
  });
  for (const method of ['pushState', 'replaceState']) {
    const original = history[method];
    history[method] = function(...args) {
      const result = original.apply(this, args);
      refresh();
      return result;
    };
  }
  window.navigation?.addEventListener('currententrychange', refresh);
  window.addEventListener('popstate', refresh);
  window.addEventListener('pageshow', refresh);
  refresh();
})();

// Every generated detail document loads this shared entry, including standalone views.
if (document.documentElement.hasAttribute('data-experiment-detail')) {
  const rows = document.createElement('script');
  rows.src = new URL('result_rows.js', document.currentScript.src);
  document.head.append(rows);
}
