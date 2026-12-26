// Limit the channel before sending. Never transmit the query string as event data.
const allowedChannels = new Set(['telegram', 'x', 'newsletter', 'youtube', 'discord']);

function sendResourceClick(event) {
  const link = event.target.closest('a[data-resource][data-action]');
  if (!link || event.defaultPrevented) return;
  const sources = new URLSearchParams(location.search).getAll('src');
  const channel = sources.length === 1 && allowedChannels.has(sources[0]) ? sources[0] : 'autre';
  const detail = {
    tool: link.dataset.resource,
    language: document.documentElement.lang,
    affiliate: link.relList.contains('sponsored'),
    action: link.dataset.action,
    channel
  };
  if (navigator.sendBeacon) {
    const body = new Blob([JSON.stringify(detail)], {type: 'application/json'});
    navigator.sendBeacon('/api/resource-click', body);
  }
  window.dispatchEvent(new CustomEvent('resource-click', { detail }));
}

document.addEventListener('click', sendResourceClick);
document.addEventListener('auxclick', event => {
  if (event.button === 1) sendResourceClick(event);
});
