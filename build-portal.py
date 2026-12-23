#!/usr/bin/env python3
"""Compile one static portal from the maintained Markdown, source images, field guide and registers."""
from pathlib import Path
from lxml import html
import json,re,copy
from html import escape
R=Path(__file__).parent
parse=lambda name:html.parse(str(R/name))
serialize=lambda e:html.tostring(e,encoding='unicode',method='html',with_tail=False)
legacy=parse('field-guide-legacy.html');docs=parse('proposal-markup.html');water=parse('water-reference.html');draw=parse('drawings.html');cool=parse('cooling-review.html')
raw=(R/'proposal-data.js').read_text().strip();pages=json.loads(raw[raw.index('=')+1:].rstrip(';'))
indexraw=(R/'search-data.js').read_text().strip();idx=json.loads(indexraw[indexraw.index('=')+1:].rstrip(';'))
# Reuse original content; normalize routes to shared shell, with citations opening a comparison pane.
def transform(el,mode):
 for a in el.xpath('.//a[@href]'):
  h=a.get('href')
  m=re.fullmatch(r'proposal\.html#page=(\d+)',h)
  if m:
   a.set('href','#source/page-'+m[1]);a.set('data-compare-page',m[1]);continue
  m=re.fullmatch(r'proposal\.html#trace=(\w+)(?:&step=(\d+))?',h)
  if m:a.set('href','#trace/'+m[1]+'/'+(m[2] or '1'));continue
  if h.startswith('proposal-markup.html'):
   a.set('href','#docs/'+(h.split('#',1)[1] if '#' in h else 'overview'));continue
  if h.startswith('drawings.html'):
   m=re.search(r'#drawing-(\d+)',h);a.set('href','#drawings/'+('page-'+m[1] if m else 'register'));continue
  if h.startswith('pdf.html'):
   if 'edition=summary' in h:a.set('href','#summary/page-1')
   elif 'edition=original' in h:a.set('href','#source/page-'+(re.search(r'page=(\d+)',h).group(1) if re.search(r'page=(\d+)',h) else '1'))
   else:a.set('href','#report/'+('compact' if 'edition=short' in h else 'full')+'/page-1')
   continue
  if h.startswith('search.html'):a.set('href','#index');continue
  if h.startswith('water-reference.html'):a.set('href','#water/overview');continue
  if h.startswith('cooling-review.html'):a.set('href','#review');continue
  if h.startswith('index.html#'):h=h.split('#',1)[1];a.set('href','#home' if h=='home' else '#guide/'+h);continue
  if h.startswith('#') and not h.startswith('#home'):
   id=h[1:];a.set('href',f'#{mode}/{id}');continue
 return el

def node(x,selector):return copy.deepcopy(x.xpath(selector)[0])
home=node(legacy,'//*[@id="home"]');home.attrib.pop('class',None);home.set('id','portal-home-content');transform(home,'guide')
for a in home.xpath('.//a[@data-compare-page]'):a.attrib.pop('data-compare-page',None)
# Keep homepage links even though the existing header is replaced by the single shell.
for a in home.xpath('.//a[@id="resume"]'):a.getparent().remove(a)
# Help is part of the same report reader, not an external document.
for a in home.xpath('.//a[@class="simple-summary"]'):
 a.addnext(html.fragment_fromstring('<a class="simple-summary user-guide-link" href="#report/userguide/page-1">Portal user guide</a>'))
stream=node(docs,'//div[contains(concat(" ",normalize-space(@class)," ")," markup-stream ")]');transform(stream,'docs')
nav=node(docs,'//*[@id="page-nav"]');transform(nav,'docs')
for a in nav.xpath('.//a[@href="#docs/top"]'):a.set('href','#docs/overview')
# Full field guide retained, with per-page footer controls replaced by shared navigation.
guide_sections=[];guide_nav=[]
for e in legacy.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," leaf ")]'):
 k=e.get('id')
 if k in {'home','subjects','contents'}:continue
 sect=e.xpath('./article/section')
 if not sect:continue
 a=copy.deepcopy(sect[0]);a.set('id','guide-'+k);a.set('class','guide-section');ctx=e.xpath('./article/div[@class="context"]/small/a');
 if ctx:
  link=copy.deepcopy(ctx[0]);m=re.search(r'page=(\d+)',link.get('href'));a.set('data-guide-source',m[1]);link.set('class','guide-source');a.insert(0,link)
 else:a.set('data-guide-source','7')
 transform(a,'guide');title=' '.join(a.xpath('./h1')[0].text_content().split());guide_nav.append({'id':k,'title':title});guide_sections.append(serialize(a))
# Water pilot content exact.
wrecords=node(water,'//*[@id="water-records"]');transform(wrecords,'water')
for art in wrecords.xpath('./article'):art.set('id','water-'+art.get('id'))
water_intro=node(water,'//section[@class="water-intro"]');transform(water_intro,'water')
for n in water_intro.xpath('.//nav'):n.getparent().remove(n)
# Cooling review, retain source citations and original authored text.
review=node(cool,'//main');transform(review,'review')
for h in review.xpath('.//header|.//nav'):
 if h.get('class') in ('journey-header','journey-row'):h.getparent().remove(h)
# Drawing data exact from original register.
drawrows=[]
for a in draw.xpath('//a[contains(@class,"sheet-link")]'):
 n=int(a.get('id').split('-')[-1]);group=a.getparent().getparent().getparent();name_node=a.xpath('.//span[@class="sheet-name"]')[0];title=' '.join(' '.join(name_node.xpath('./text()')).split());code=a.xpath('.//span[@class="sheet-id"]')[0].text_content().strip();drawrows.append({'n':n,'title':title,'id':code,'group':group.xpath('./h2')[0].text_content().strip()})
assert len(drawrows)==20 and len(pages)==178 and len(guide_nav)==26
# Original source uses pre-generated pages, no iframe or independent reader application.
source=''.join(f'<figure class="scan-page" id="source-page-{p["n"]}" data-source-page="{p["n"]}"><figcaption><span>Source p. {p["n"]} · {escape(p["title"])}</span><a href="#docs/page-{p["n"]}">Read transcription</a></figcaption><div class="scan-pan"><img src="source-pages/{p["n"]:03}.webp" width="{p["w"]}" height="{p["h"]}" alt="Original GXED proposal, PDF page {p["n"]}: {escape(p["title"])}" loading="lazy" decoding="async"></div></figure>' for p in pages)
# Script contains only data from the original sources; no HTML fragments fetched at runtime.
trace_src=(R/'proposal.js').read_text();trace=trace_src[trace_src.index('const traces='):trace_src.index('let current=')].replace('const traces=','window.PORTAL_TRACES=')
(R/'portal-data.js').write_text('window.PORTAL_GUIDE='+json.dumps(guide_nav,ensure_ascii=False)+';\nwindow.PORTAL_DRAWINGS='+json.dumps(drawrows,ensure_ascii=False)+';\n'+trace)
views={
'home':serialize(home), 'docs':serialize(stream),'guide':'<header class="view-heading"><p class="eyebrow">Authored reference</p><h1>Engineering field guide</h1><p>26 edited chapters with source citations.</p></header>'+''.join(guide_sections),
'source':'<header class="view-heading"><p class="eyebrow">GXED · Original proposal</p><h1>Original source</h1><p>178 original pages, including 20 drawing sheets. Scroll continuously or use the page control.</p></header>'+source,
'report':'<header class="view-heading"><p class="eyebrow" id="report-eyebrow">Technical reference</p><h1 id="report-title">Expanded Field Guide</h1><p id="report-description"></p><a id="report-download" download>Download PDF</a></header><div id="report-pages" class="report-pages"></div>',
'summary':'<header class="view-heading"><p class="eyebrow">Technical proposal</p><h1>Summary</h1><p>Two-page executive summary of the proposed plant.</p><a href="Arifwala-Technical-Proposal-Summary.pdf" download>Download PDF</a></header><div id="summary-pages" class="report-pages"></div>',
'drawings':'<header class="view-heading"><p class="eyebrow">Annex III</p><h1>Engineering drawings</h1><p>20 original sheets. Drawing numbers and source pages are retained.</p></header><div id="drawing-register-view"></div><div id="drawing-preview" hidden></div>',
'index':'<header class="view-heading"><p class="eyebrow">Engineering reference</p><h1>Search &amp; index</h1><p>Search the proposal, subject register, edited guide and drawings.</p></header><form id="index-mobile-search" class="mobile-index-search" role="search"><label class="sr-only" for="index-mobile-query">Search the engineering reference</label><input id="index-mobile-query" type="search" placeholder="Find a topic or drawing ID…" autocomplete="off"><button type="submit">Search</button></form><div id="search-results" aria-live="polite"></div>',
'water':serialize(water_intro)+serialize(wrecords), 'review':''.join(serialize(e) for e in review)
,'trace':'<header class="view-heading"><p class="eyebrow">Source walkthrough</p><h1 id="trace-title"></h1><p id="trace-description"></p></header><div id="trace-content"></div>'}
if (R/'publication-home.html').exists():
    views['home']=(R/'publication-home.html').read_text()
body=''.join(f'<section id="view-{k}" class="portal-view view-{k}" data-view="{k}"'+(' hidden' if k!='home' else '')+'>'+v+'</section>' for k,v in views.items())
shell=(R/'portal-shell.html').read_text().replace('<!-- DOC_NAV -->',serialize(nav)).replace('<!-- PORTAL_VIEWS -->',body)
(R/'index.html').write_text(shell)
print('Portal:',len(views),'views,',len(pages),'source pages,',len(guide_sections),'guide chapters,',len(drawrows),'drawings')

# Compatibility routes. Keep full legacy HTML as build inputs, but visitors enter the portal.
for filename in ('proposal-markup.html','proposal.html','drawings.html','pdf.html','search.html','water-reference.html','cooling-review.html','field-guide-legacy.html'):
    path=R/filename;src=path.read_text()
    if 'src="legacy-route.js"' not in src:path.write_text(src.replace('<head>','<head><script src="legacy-route.js"></script>',1))
