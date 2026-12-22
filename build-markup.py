#!/usr/bin/env python3
"""Build proposal-markup.html from arifwala-proposal.md. Needs Pandoc, lxml and Pillow."""
from pathlib import Path
from subprocess import run
from html import escape
import re
from lxml import html
from PIL import Image

ROOT = Path(__file__).resolve().parent
source = (ROOT/'arifwala-proposal.md').read_text()
rendered = run(['pandoc','--from=gfm-raw_html','--to=html5','--wrap=none'],
               input=source,text=True,capture_output=True,check=True).stdout
dom=html.fragment_fromstring(rendered,create_parent=True)
pages=[]; notes=[]; number=0
for el in list(dom):
    is_page=el.tag=='h2' and re.fullmatch(r'Page ([0-9]+)',el.text_content().strip())
    if is_page:
        number=int(is_page[1]); pages.append((number,[]))
        continue
    if not number:
        if el.tag!='h1':notes.append(el)
        continue
    pages[-1][1].append(el)
assert [i for i,_ in pages]==list(range(1,179))
def out(e):return html.tostring(e,encoding='unicode',method='html',with_tail=False)
def prepare(e):
    nodes=e.xpath('self::img|.//img')
    for image in nodes:
        ref=image.get('src','')
        assert re.fullmatch(r'source-pages/[0-9]{3}\.webp',ref)
        with Image.open(ROOT/ref) as fp:
            image.set('width',str(fp.width));image.set('height',str(fp.height))
        image.set('loading','lazy');image.set('decoding','async')
    for a in e.xpath('self::a|.//a'):
        target=a.get('href','')
        m=re.fullmatch(r'source-pages/([0-9]{3})\.webp',target)
        if m:
            a.set('href','proposal.html#page='+str(int(m[1])))
rail=[
 ('Design proposal',[(1,'Cover and annex index'),(4,'Scope and site'),(5,'Equipment ratings'),(7,'Boiler and auxiliaries'),
 (13,'Turbine and auxiliaries'),(15,'Water systems'),(20,'Water chemistry'),(22,'Coal handling'),(25,'Ash handling'),
 (29,'Electrical systems'),(34,'Instrumentation and controls'),(40,'Civil works'),(42,'Supply boundaries')]),
 ('Annex I',[(44,'Equipment schedules'),(45,'Boiler equipment'),(50,'Turbine equipment'),(59,'Electrical equipment'),
 (76,'Coal handling equipment'),(79,'Ash handling equipment'),(85,'Hydraulic equipment'),(102,'Water treatment equipment'),(104,'Control equipment')]),
 ('Annex II',[(119,'Boiler manufacturer material'),(133,'Turbine manufacturer material'),(144,'Generator manufacturer material'),(156,'Generator curves')]),
 ('Annex III',[(159,'Engineering drawings'),(169,'Water supply drawing'),(171,'Electrical single-line drawing'),(178,'Control room layout')])]
starts=[1,44,119,159];ends=[43,118,158,178]
titles={n:els[0].xpath('./strong')[0].text_content().strip() for n,els in pages}
rail[-1] = ('Annex III · Engineering drawings', [(n,titles[n]) for n in range(159,179)])
rail[0] = ('Design proposal',rail[0][1])
rail[1] = ('Annex I · Equipment schedules',rail[1][1])
rail[2] = ('Annex II · Manufacturer documents',rail[2][1])
chapter_titles={n:label for _,group in rail for n,label in group}
chapter_ends={n:(group[j+1][0]-1 if j+1<len(group) else ends[i]) for i,(_,group) in enumerate(rail) for j,(n,_) in enumerate(group)}
def topic(n,label,end):
    return f'<li><a href="#page-{n}" data-cue="{n}"><span>{escape(label)}</span><small>{n}'+(f'–{end}' if end!=n else '')+'</small></a></li>'
toc=''.join(f'<details class="toc-section"'+(' open' if i==0 else '')+f'><summary>{escape(name)}</summary><ul>'+''.join(topic(n,label,chapter_ends[n]) for n,label in group)+'</ul></details>' for i,(name,group) in enumerate(rail))

def section(n,els):
    assert els and els[0].xpath('./strong') and "Original page" in els[0].text_content(), n
    title=els[0].xpath('./strong')[0].text_content().strip()
    def element(e):
        if e.tag != 'table': return out(e)
        return f'<div class="markup-table" role="region" tabindex="0" aria-label="Table on source page {n}">{out(e)}</div>'
    for j,e in enumerate(els[1:]):
        prepare(e)
        if e.tag in ('h3','h4','h5'):
            e.set('id',f'heading-{n}-{j}')
            e.set('data-outline','')
            txt=e.text_content().strip()
            m=re.match(r'^(\d+(?:\.\d+)*)\s',txt)
            if m:e.set('data-depth',str(m[1].count('.')+1))
    label=escape(title)
    return (f'<section class="markup-page'+(' chapter-start' if n in chapter_titles else '')+f'" id="page-{n}" aria-labelledby="folio-{n}" data-page="{n}">'
            f'<header class="markup-folio"><div class="folio-rule"><a href="proposal.html#page={n}" aria-label="View original page {n}">View source · p. {n}</a></div>'
            + (f'<h2 class="chapter-title" id="folio-{n}">{escape(chapter_titles[n])}</h2>' if n in chapter_titles else f'<h2 class="visually-hidden" id="folio-{n}">{label}</h2>')+'</header>' 
            +''.join(element(e) for e in els[1:])+'</section>')
for e in notes:prepare(e)
parts=''.join(section(n,els) for n,els in pages)
opening=[]
for i,e in enumerate(notes):
    if e.tag=='h2' and e.get('id')=='where-the-150-mw-comes-from':
        j=i+1
        while j<len(notes) and notes[j].tag!='h2':j+=1
        opening=notes[i:j];break
if opening:notes=[e for e in notes if e not in opening]
editorial=''.join(('<div class="markup-table" role="region" tabindex="0" aria-label="Reference table">'+out(e)+'</div>') if e.tag=='table' else out(e) for e in notes)
opening_html=''.join(out(e) for e in opening)
base=(ROOT/'cooling-review.html').read_text()
nav=re.search(r'<header class="journey-header">.*?</header>',base,re.S).group().replace('data-journey-mode="home">Home','data-journey-mode="home" aria-label="Back to the project homepage">← Project home').replace('>Reader</a>','>Source</a>')
top='''<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arifwala proposal · Docs-as-code edition</title>
<link rel="stylesheet" href="proposal.css"><link rel="stylesheet" href="journey.css">
<link rel="stylesheet" href="proposal-markup.css"><script defer src="journey.js"></script>
<script defer src="proposal-markup.js"></script></head><body class="markup-body">'''
intro='''<header class="markup-intro">
<p class="markup-kicker">Arifwala / Technical proposal</p>
<h1>150 MW Coal-Fired Power Project</h1>
<p>GXED · May 2018 · Sahiwal, Punjab, Pakistan</p>
<nav class="file-links" aria-label="Proposal files"><a href="arifwala-proposal.md" download><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/></svg> Markdown</a><a href="pdf.html?edition=original">Original PDF</a></nav>
</header>
<div class="reader-overview"><div class="reader-meta"><span>Design proposal</span><span>Equipment schedules</span><span>Manufacturer documents</span><span>Engineering drawings</span></div><p class="source-note">Continuous transcription of the original proposal. Page references match the PDF; drawings and scan-only pages remain images.</p>'''+opening_html+'''<div class="overview-links"><a href="water-reference.html">Water system engineering reference <span>→</span></a></div></div>'''
side='''<aside class="markup-rail" id="markup-contents" aria-label="Proposal navigation">
<div class="rail-title"><strong>Technical proposal</strong><button type="button" id="close-contents" aria-label="Close contents">×</button></div>
<form id="wiki-find" role="search"><label for="wiki-query">Find in proposal</label><input id="wiki-query" type="search" placeholder="Search the proposal…" autocomplete="off"></form>
<details id="mobile-outline"><summary>In this chapter</summary><nav id="mobile-chapter-outline" aria-label="Chapter headings"></nav></details><div id="wiki-results" hidden><p id="wiki-result-count" role="status"></p><ol id="wiki-result-list"></ol></div>
<nav aria-label="Proposal contents" id="page-nav"><a class="overview-nav" href="#top">Overview</a>'''+toc+'''<a class="notes-link" href="#editorial-notes">Editorial notes</a></nav>
</aside>'''
controls='''<div class="markup-locator" aria-label="Reading position and navigation">
<button type="button" id="toggle-contents" aria-controls="markup-contents" aria-expanded="false">Contents</button>
<div class="markup-location"><span id="markup-position">Proposal pages</span><span id="markup-current-title"></span></div>
<div class="markup-controls"><span class="jump-label">Source page</span><a id="markup-prev" href="#page-1" aria-label="Previous source page">‹</a>
<form id="markup-jump"><label for="markup-number" class="visually-hidden">Go to page</label><input id="markup-number" type="number" min="1" max="178" required inputmode="numeric" placeholder="1"><button type="submit">Go</button></form>
<a id="markup-next" href="#page-2" aria-label="Next source page">›</a><a id="markup-start" href="#top" title="Start of document">Top ↑</a></div>
</div>'''
source_view='''<dialog id="wiki-source" aria-labelledby="wiki-source-title">
<div class="source-dock-head"><div><p>GXED · Original proposal</p><h2 id="wiki-source-title">Original source page</h2></div><button id="wiki-source-close" type="button">Close source ×</button></div>
<div class="source-dock-tools"><a href="index.html#home" data-journey-mode="home">Project home</a><div><button id="wiki-source-out" type="button" aria-label="Zoom original out">−</button><button id="wiki-source-fit" type="button">Fit</button><button id="wiki-source-in" type="button" aria-label="Zoom original in">+</button></div><a id="wiki-source-reader" href="proposal.html#page=1" data-separate-reader>Open full source reader</a></div>
<div class="source-dock-scroll" tabindex="0" aria-label="Original page image"><img id="wiki-source-img" alt="Original source page"></div>
</dialog>'''
outline='''<aside class="markup-outline" aria-label="Current chapter"><p class="outline-title">On this chapter</p><nav id="chapter-outline" aria-label="Chapter headings"></nav><div class="outline-source"><p>Source document</p><a id="outline-source-link" href="proposal.html#page=1">View original page</a></div></aside>'''
doc=top+nav+'<main class="markup-main" id="top">'+controls+'<div class="markup-layout">'+side+'<div class="markup-stream">'+intro+parts+f'<section class="markup-editorial" id="editorial-notes"><h2>Editorial notes</h2>{editorial}</section></div>'+outline+'</div></main>'+source_view+'</body></html>'
check=html.fromstring(doc)
ids=set(check.xpath('//@id'))
for link in check.xpath('//a[starts-with(@href,"#")]/@href'): assert link[1:] in ids, link
assert len(check.xpath('//*[@data-page]'))==178
assert len(check.xpath('//table'))>75
assert all(check.xpath(f'//*[@id="page-{n}"]//img') for n in range(159,179))
(ROOT/'proposal-markup.html').write_text(doc)
print(f"{len(pages)} source pages, {len(check.xpath('//table'))} tables, {len(check.xpath('//img'))} inline images")
