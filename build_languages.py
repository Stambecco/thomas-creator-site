"""Generate the six static editions. Edit the English HTML and the parallel rows in ui.txt."""
from pathlib import Path
import html, json, re, shutil

OUT = Path('public')
SITE = 'https://thomascreatormusic.com'
LANGS = dict(en='English', it='Italiano', es='Español', fr='Français', de='Deutsch', pt='Português (Brasil)')
OFFERS = dict(en='View in English', it='Leggi in italiano', es='Ver en español', fr='Voir en français', de='Auf Deutsch lesen', pt='Ver em português')
PAGES = dict(index='Home', music='Music', media='Media', **{'media-gallery':'Song Gallery'}, bio='Bio', contacts='Contacts', privacy='Privacy Policy')
rows = [line.split('|') for line in Path('ui.txt').read_text().splitlines() if line.strip()]
assert all(len(row)==6 for row in rows) and len({r[0] for r in rows})==len(rows)
def tag(l):
    return 'pt-BR' if l=='pt' else l
def path(l,page):
    return ('/' if l=='en' else '/'+l+'/') + ('' if page=='index' else page)
def read(page):
    return Path(('Bio' if page=='bio' else page)+'.html').read_text()
def js(value):
    return json.dumps(value,ensure_ascii=False)
def menu(lang,page,tr):
    links = ''.join(f'<a href="{path(l,page)}" data-lang="{l}" lang="{tag(l)}" hreflang="{tag(l)}" data-offer="{OFFERS[l]}"'+(' aria-current="true"' if l==lang else '')+f'>{name}</a>' for l,name in LANGS.items())
    return f'''<details class="locale">
        <summary aria-label="{tr('Language')} — {LANGS[lang]}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4" ry="10"/><path d="M2 12H22"/></svg>{lang.upper()}</summary>
        <nav aria-label="{tr('Language')}">{links}</nav>
      </details>'''
def build(lang, page, words):
    def tr(s):
        return words[s]
    s=read(page).replace('Apri menu','Open menu').replace('href="favicon.png"','href="/assets/icons/favicon.png"')
    s=re.sub('<html lang="[^"]+">',f'<html lang="{tag(lang)}">',s)
    # Translate whole labels only. Never modify song titles, media identifiers or external URLs.
    def text(m):
        raw=m[1]
        key=html.unescape(raw.strip())
        if key in words:
            return raw.replace(raw.strip(),html.escape(tr(key),quote=False))
        if 'All rights reserved' in raw:
            return raw.replace('All rights reserved',tr('All rights reserved'))
        if len(key)>38 and not key.startswith('Thomas Creator Music'):
            raise ValueError(f'Add a translation for {key!r} in ui.txt')
        return raw
    def attr(m):
        name,value=m.groups()
        label=words.get(value,value)
        if value=='Thomas Creator portrait': label=tr('{} cover').format('Face The Darkness')
        elif value.startswith('Show '): label=tr('Show {}').format(value[5:])
        elif value.endswith(' cover'): label=tr('{} cover').format(value[:-6])
        elif value.startswith('Watch ') and value.endswith(' on YouTube'): label=tr('Watch {} on YouTube').format(value[6:-11])
        return name+'="'+html.escape(label,quote=True)+'"'
    def convert(fragment):
        fragment=re.sub(r'(?<=>)([^<>]+)(?=<)',text,fragment)
        fragment=re.sub(r'(aria-label|alt|placeholder)="([^"]+)"',attr,fragment)
        def local(m):
            name,query=m.groups()
            return 'href="'+path(lang,name or 'index')+(query or '')+'"'
        return re.sub(r'href="/?(?:(media-gallery|media|music|contacts|bio|privacy)\.html)?(\?[^"]*)?"',local,fragment)
    parts=re.split(r'(<script\b.*?</script>)',s,flags=re.S)
    s=''.join(v if n%2 else convert(v) for n,v in enumerate(parts))
    title=tr(PAGES[page])+' – Thomas Creator Music'
    desc=tr(next(x for x in words if x.startswith({'bio':'Thomas Creator blends','contacts':'Direct lines','privacy':'This website is operated','media':'Explore the artwork','media-gallery':'Explore the artwork','index':'Independent artist Thomas','music':'Explore Thomas’s music'}[page])))
    url=SITE+path(lang,page)
    s=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',s)
    s=re.sub(r'<meta (name|property)="(description|keywords|og:description|twitter:description|og:title|twitter:title|og:url)"[^>]*>','',s)
    head=[f'<link rel="canonical" href="{url}">',f'<meta property="og:url" content="{url}">']
    for l in LANGS:
        head.append(f'<link rel="alternate" hreflang="{tag(l)}" href="{SITE+path(l,page)}">')
    head.append(f'<link rel="alternate" hreflang="x-default" href="{SITE+path("en",page)}">')
    for prefix in ('','og:','twitter:'):
        for field,val in [('description',desc),('title',title)]:
            if field=='title' and not prefix: continue
            key='property' if prefix=='og:' else 'name'
            head.append(f'<meta {key}="{prefix+field}" content="{html.escape(val)}">')
    head.extend(['<link rel="stylesheet" href="/languages.css">','<script defer src="/languages.js"></script>'])
    s=s.replace('</head>','\n  '.join(head)+'\n</head>')
    selector=menu(lang,page,tr)
    if page=='privacy':
        s=s.replace('<h1 ',f'<div id="privacy-nav"><a href="{path(lang,"index")}">← {tr("Home")}</a>{selector}</div>\n    <h1 ')
    else:
        s=s.replace('<button id="mobileToggle"',selector+'\n      <button id="mobileToggle"')
    if page=='index' and lang=='en':
        s=s.replace('</header>','</header>\n  <div id="suggestion" hidden><button aria-label="Stay in English">×</button></div>')
    if page=='media-gallery':
        s=s.replace("'Watch ' + song.title + ' on YouTube (new tab)'",js(tr('Watch {} on YouTube'))+".replace('{}',song.title)")
        s=s.replace("'Official cover art'",js(tr('Official cover art'))).replace('" — Cover art"',js(' — '+tr('Cover art')))
        s=s.replace("'Video' : 'Frame'",js(tr('Video'))+' : '+js(tr('Frame'))).replace('– Frame ${index','– '+tr('Frame')+' ${index')
        s=s.replace(' – Media | Thomas Creator Music',' – '+tr('Media')+' | Thomas Creator Music')
    if lang!='en': s=s.replace('src="/releases.js"',f'src="/{lang}/releases.js"')
    assert s.count('class="locale"')==1
    return s
OUT.mkdir(exist_ok=True)
for folder in ('assets','Media'):
    shutil.copytree(folder,OUT/folder,dirs_exist_ok=True)
for asset in ('releases.css','languages.css','languages.js'):
    shutil.copy2(asset,OUT/asset)
for i,l in enumerate(LANGS):
    words={r[0]:r[i] for r in rows}
    directory=OUT if l=='en' else OUT/l
    directory.mkdir(exist_ok=True)
    for page in PAGES:
        (directory/(page+'.html')).write_text(build(l,page,words))
    source=Path('releases.js').read_text()
    for label in ('Close menu','Open menu',' result',' results','No matches. Try another title or clear the filters.'):
        source=source.replace("'"+label+"'",js((' ' if label.startswith(' ') else '')+words[label.strip()]))
    (directory/'releases.js').write_text(source)
print('Built',len(PAGES)*len(LANGS),'localized pages')
