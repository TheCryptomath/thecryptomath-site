// Expose click events to a first-party analytics listener. No visitor IDs or referral URLs.
document.addEventListener('click', event => {
  const link = event.target.closest('a[data-resource]');
  if (!link) return;
  const detail = {
    tool: link.dataset.resource,
    language: document.documentElement.lang,
    affiliate: link.relList.contains('sponsored'),
    action: link.textContent.trim()
  };
  window.dispatchEvent(new CustomEvent('resource-click', { detail }));
});
