from pathlib import Path
import fitz
from PIL import Image
import json
root=Path(__file__).parent
files={'full':'Arifwala-Expanded-Technical-Field-Guide.pdf','compact':'Arifwala-Plant-Systems-Print.pdf','summary':'Arifwala-Technical-Proposal-Summary.pdf','userguide':'Arifwala-Portal-User-Guide.pdf'}
meta={}
for key,name in files.items():
 d=fitz.open(root/name);out=root/'report-pages'/key;out.mkdir(parents=True,exist_ok=True);rows=[]
 for i,p in enumerate(d,1):
  dest=out/f'{i:03}.webp';pix=p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);im.save(dest,'WEBP',quality=84,method=2);rows.append({'w':pix.width,'h':pix.height})
 meta[key]={'file':name,'pages':rows,'toc':[{'level':int(t[0]),'title':t[1],'page':int(t[2])} for t in d.get_toc() if t[2]>0]}
 if key=='userguide':meta[key]['toc']=[{'level': 1, 'title': 'Get started', 'page': 1}, {'level': 1, 'title': 'Find information in the proposal', 'page': 2}, {'level': 1, 'title': 'Verify against the original', 'page': 3}, {'level': 1, 'title': 'Find an engineering drawing', 'page': 4}, {'level': 1, 'title': 'Read a report or use a phone', 'page': 5}]
 print(key,len(d),flush=True)
(root/'report-metadata.js').write_text('window.REPORT_META='+json.dumps(meta,ensure_ascii=False,separators=(',',':'))+';')
