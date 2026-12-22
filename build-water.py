from pathlib import Path
import json,re,html
root=Path(__file__).resolve().parent
data=json.loads((root/'water-reference.json').read_text())
esc=html.escape
header=re.search(r'<header class="journey-header">.*?</header>',(root/'proposal-markup.html').read_text(), re.S).group()
parts=[]
for r in data:
    sources=lambda lab,n:f'<a class="evidence" href="proposal.html#page={n}" data-source="{n}">{esc(lab)}</a>'
    rows=''.join(f'<div class="datum"><dt>{esc(k)}</dt><dd><strong>{esc(v)}</strong><small>{sources(ref,n)}</small></dd></div>' for k,v,ref,n in r['rows'])
    parts.append(f'<article class="work-record" id="{r["id"]}" data-tags="{esc(r["tags"])}"><p class="record-status">{esc(r["status"])}</p><h2>{esc(r["name"])}</h2><p class="record-lead">{esc(r["lead"])}</p><dl>{rows}</dl><p class="review-note"><strong>Review before approval:</strong> {esc(r["review"])}</p><p class="related-drawing">{sources(r["drawing"][1],r["drawing"][0])}</p></article>')
nav=''.join(f'<li><a href="#{r["id"]}" data-record="{r["id"]}">{esc(r["name"])}</a></li>' for r in data)
doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Water systems · Engineering reference</title><link rel="stylesheet" href="proposal.css"><link rel="stylesheet" href="journey.css"><link rel="stylesheet" href="water-reference.css"><script defer src="journey.js"></script><script defer src="water-reference.js"></script></head><body class="water-ref">
{header}<main class="water-main"><section class="water-intro"><p class="kicker">Engineering reference / Water systems</p><h1>Water systems</h1><p>Design basis, equipment requirements and interfaces from the May 2018 technical proposal. These records are proposed, not an approved design or operating procedure.</p><nav class="related-views"><a href="proposal-markup.html#page-15">Read the full Markdown proposal</a><a href="drawings.html#drawing-169">Engineering drawings</a><a href="index.html#home" data-journey-mode="home">Project homepage</a></nav></section><div class="water-grid"><aside class="water-rail"><form id="water-find" role="search"><label for="water-query">Find a requirement</label><div><input type="search" id="water-query" placeholder="370 m³/h, cooling tower, drawing ID" autocomplete="off"><button type="submit">Find</button></div></form><p id="water-result-count" role="status">8 reference records</p><nav aria-label="Water system reference"><ul>{nav}</ul></nav></aside><div id="water-records"><p id="no-water-results" hidden>No matching requirement in the water system pilot. <a href="search.html">Search the entire proposal</a>.</p>{"".join(parts)}</div></div></main>
<dialog id="water-source" aria-labelledby="water-source-title"><div class="water-source-head"><div><small>Original GXED source</small><h2 id="water-source-title">Original page</h2></div><button id="water-source-close">Return to reference ×</button></div><div class="water-source-tools"><a id="water-source-full" href="proposal.html#page=1">Open full source reader</a><a href="index.html#home" data-journey-mode="home">Project home</a></div><div class="water-source-pan" tabindex="0"><img id="water-source-image" alt="Original proposal page"></div></dialog>
</body></html>'''
(root/'water-reference.html').write_text(doc)
