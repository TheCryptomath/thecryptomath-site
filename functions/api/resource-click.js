import resources from '../../tools/resources.json';

const channels = new Set(['telegram', 'x', 'newsletter', 'youtube', 'discord']);
const actions = new Map();
for (const section of resources.fr.sections) {
  for (const name of section.tools) {
    const tool = resources[name];
    const keys = name === 'Farside' ? ['bitcoin', 'ethereum'] : ['open'];
    if (name === 'DefiLlama') keys.push('unlocks');
    if (tool.tutorial) keys.push('tutorial');
    actions.set(name, new Map(keys.map((key, index) => [key, index === 0 && tool.affiliate])));
  }
}

function reply(status) {
  return new Response(null, {status, headers: {'Cache-Control': 'no-store', 'Allow': 'POST'}});
}

export async function onRequest({request, env}) {
  if (request.method !== 'POST') return reply(405);
  const url = new URL(request.url);
  if (request.headers.get('Origin') !== url.origin) return reply(403);
  if (url.search) return reply(400);
  if (request.headers.get('Content-Type')?.split(';')[0] !== 'application/json') return reply(415);
  if (!request.body || Number(request.headers.get('Content-Length')) > 512) return reply(413);
  let body;
  try {
    let size = 0;
    const bytes = new Uint8Array(512);
    for await (const chunk of request.body) {
      if (chunk.length + size > bytes.length) return reply(413);
      bytes.set(chunk, size);
      size += chunk.length;
    }
    body = JSON.parse(new TextDecoder().decode(bytes.subarray(0, size)));
  } catch {
    return reply(400);
  }
  if (!body || Object.keys(body).sort().join(',') !== 'action,affiliate,channel,language,tool') return reply(400);
  const {tool, language, affiliate, action} = body;
  if (!['fr','en'].includes(language) || typeof affiliate !== 'boolean' ||
      actions.get(tool)?.get(action) !== affiliate) return reply(400);
  const source = typeof body.channel === 'string' ? body.channel.toLowerCase() : '';
  const channel = channels.has(source) ? source : 'autre';
  const date = new Date().toISOString().slice(0, 10);
  if (!env.RESOURCE_CLICKS) return reply(503);
  try {
    await env.RESOURCE_CLICKS.prepare(
      'INSERT INTO resource_clicks (date, tool, language, affiliate, action, channel) ' +
      'VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT DO UPDATE SET clicks = clicks + 1'
    ).bind(date, tool, language, Number(affiliate), action, channel).run();
    return reply(204);
  } catch {
    return reply(503);
  }
}
