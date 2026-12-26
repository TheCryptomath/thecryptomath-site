"""Edit tools/resources.json and run python3 tools/build_resources.py. No dependencies."""
from html import escape as esc
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'tools/resources.json').read_text(encoding='utf8'))


def build(lang, filename):
    page = root / filename
    html = page.read_text(encoding='utf8')
    cfg = data[lang]
    fr = lang == 'fr'
    title, desc = cfg['title'], cfg['description']
    html = html.replace(re.search(r'<title>(.*?)</title>', html)[1], esc(title))
    html = html.replace(re.search(r'<meta content="([^"]*)" name="description"', html)[1], esc(desc))
    if '/css/resources.css' not in html:
        html = html.replace('</head>', '<link href="/css/resources.css" rel="stylesheet"/>\n<script defer src="/js/resources.js"></script>\n</head>')
    for asset, version in (('/css/resources.css', '20261226-1'), ('/js/resources.js', '20261226-2')):
        html = re.sub(re.escape(asset) + r'(?:\?v=[\w.-]+)?(?=")', asset + '?v=' + version, html)
    if 'name="referrer"' not in html:
        html = html.replace('<meta charset="utf-8"/>', '<meta charset="utf-8"/>\n<meta name="referrer" content="strict-origin"/>')
    sections = cfg['sections']
    ids = ['tools','market','explore','protect','use']
    label = 'Publicité · Lien affilié' if fr else 'Advertising · Affiliate link'
    intro = 'Ressources' if fr else 'Resources'
    disclosure = ('Je peux recevoir une commission via les liens signalés « Publicité · Lien affilié ».'
                  if fr else 'I may earn a commission through links marked “Advertising · Affiliate link”.')
    nav = ''.join(f'<a href="#{key}">{esc(group["name"])}</a>' for key, group in zip(ids, sections))
    main = [f'''<main class="resources" id="content">
<section class="section"><div class="container">
<div class="section-header"><h1>{intro}</h1>
<p class="section-sub">{esc(cfg["intro"])}</p></div>
<p class="note">{cfg["date"]} · {disclosure}</p>
<p class="note">{esc(cfg["risk"])}</p>
<nav class="resource-nav" aria-label="{intro}">{nav}</nav>
</div></section>''']
    items = []
    for key, group in zip(ids, sections):
        odd = ' odd' if len(group['tools']) % 2 else ''
        main.append(f'<section id="{key}" class="section"><div class="container"><div class="section-header"><h2>{esc(group["name"])}</h2></div><div class="grid-2{odd}">')
        for name in group['tools']:
            tool = data[name]
            urls = tool.get(lang+'_urls', tool['urls'])
            if key != 'tools':
                official = tool.get(lang+'_official_url') or tool.get('official_url')
                if tool['affiliate'] and not official:
                    raise ValueError(f'Missing official URL for {name}')
                items.append({'@type':'ListItem','position':len(items)+1,'name':name,'url':official or urls[0]})
            desc1, limit = map(esc, tool[lang])
            text = 'Ouvrir' if fr else 'Open'
            labels = ['Bitcoin','Ethereum'] if name == 'Farside' else [text,'Calendrier des déblocages' if fr else 'Unlocks']
            links = []
            dests = list(zip(labels, urls))
            if tool.get('tutorial'):
                dests.append(('Voir le tutoriel' if fr else 'Watch tutorial',tool['tutorial']))
            for i,(caption,url) in enumerate(dests):
                assert url.startswith('https://')
                action = 'open'
                if name == 'Farside':
                    action = ('bitcoin', 'ethereum')[i]
                elif i:
                    action = 'tutorial' if url == tool.get('tutorial') else 'unlocks'
                ad = i == 0 and tool['affiliate']
                rel = 'sponsored nofollow noopener' if ad else 'noopener noreferrer'
                hint = f'{caption} · {name}' + (' · '+label if ad else '')
                links.append(f'<a class="card-link" data-resource="{esc(name)}" data-action="{action}" aria-label="{esc(hint)}" href="{esc(url)}" target="_blank" rel="{rel}">{caption}</a>')
                if ad:
                    links.append(f'<span class="ad">{label}</span>')
            tag = 'Limite' if fr else 'Limit'
            main.append(f'''<article class="card project-card">
<h3>{esc(name)}</h3><p class="card-desc">{desc1}</p>
<p class="card-desc"><strong>{tag}</strong> · {limit}</p>
<div class="resource-actions">{" ".join(links)}</div></article>''')
        main.append('</div>')
        if key == 'protect':
            warning = ('Pour un Ledger neuf, achetez directement sur le site officiel. Laissez l’appareil générer votre phrase de récupération lors de la configuration. N’utilisez jamais une phrase fournie dans la boîte.' if fr else 'Buy a new Ledger directly from the official store. Let the device generate your recovery phrase during setup. Never use a phrase supplied in the box.')
            main.append(f'<p class="note resource-note">{warning}</p>')
        if key == 'use':
            main.append(f'<p class="note resource-note">{esc(cfg["tax"])}</p>')
        main.append('</div></section>')
    assert len(items) == 17
    main.append('<section class="section"><div class="container grid-2">')
    for extra in cfg['extras']:
        main.append(f'<div class="card extra"><h2>{esc(extra["name"])}</h2>')
        for caption,url in extra['links']:
            main.append(f'<a href="{esc(url)}">{esc(caption)}</a>')
        main.append('</div>')
    main.append('</div></section><section class="section"><div class="container"><div class="section-header"><h2>FAQ</h2></div><div class="faq-grid">')
    for q,a in cfg['faq']:
        main.append(f'<div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>')
    heading, copy = map(esc, cfg['end'])
    main.append(f'</div></div></section><section class="section"><div class="container"><div class="cta-block"><h2>{heading}</h2><p>{copy}</p>')
    html = html.split('<main ')[0] + '\n'.join(main) + '\n<div class="u-flex-center-wrap">' + html.split('class="cta-block">')[1].split('<div class="u-flex-center-wrap">',1)[1]
    def schema(match):
        obj = json.loads(match[1])
        if obj.get('@type') == 'FAQPage':
            obj['mainEntity'] = [{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in cfg['faq']]
        elif obj.get('@graph',[{}])[0].get('@type') == 'CollectionPage':
            collection, listing = obj['@graph']
            collection.update(name=title, description=desc)
            listing.update(itemListElement=items,numberOfItems=len(items))
        else:
            return match[0]
        return '<script type="application/ld+json">'+json.dumps(obj, indent=2, ensure_ascii=False)+'</script>'
    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>',schema,html,flags=re.S)
    page.write_text(html,encoding='utf8')


if __name__ == '__main__':
    build('fr','fr/resources/index.html')
    build('en','resources.html')
