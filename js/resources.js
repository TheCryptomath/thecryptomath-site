// Limit the channel before sending. Never transmit the query string as event data.
const allowedChannels = new Set(['telegram', 'x', 'newsletter', 'youtube', 'discord']);

const resourceSources = [...new URLSearchParams(location.search)]
  .filter(([name]) => name.toLowerCase() === 'src');
const resourceSource = resourceSources.length === 1 ? resourceSources[0][1].toLowerCase() : '';
const resourceChannel = allowedChannels.has(resourceSource) ? resourceSource : 'autre';

if (resourceChannel !== 'autre') {
  for (const link of document.querySelectorAll('.lang-switch a[lang]')) {
    const url = new URL(link.href);
    if (url.origin !== location.origin) continue;
    url.searchParams.set('src', resourceChannel);
    link.href = url.href;
  }
}

function sendResourceClick(event) {
  const link = event.target.closest('a[data-resource][data-action]');
  if (!link || event.defaultPrevented) return;
  const detail = {
    tool: link.dataset.resource,
    language: document.documentElement.lang,
    affiliate: link.relList.contains('sponsored'),
    action: link.dataset.action,
    channel: resourceChannel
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
