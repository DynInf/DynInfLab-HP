from bs4 import BeautifulSoup as B
from pathlib import Path
from urllib.parse import urljoin
pages={'/'+(p.parent.name+'/' if p.parent.name!='app' else ''):B(p.read_text(),'html.parser') for p in Path('src/app').rglob('content.html')}
for url,d in pages.items():
 ids=[x['id'] for x in d.select('[id]')]
 assert len(ids)==len(set(ids)),url
 for a in d.select('a[href]'):
  p,_,i=urljoin(url,a['href']).partition('#')
  if p.startswith('/'):assert p in pages and i!='supervision' and (not i or pages[p].find(id=i)),(url,p,i)
 print(url,len(d.select('a[href]')))
h=pages['/']
assert [a['href'][1:] for a in h.nav.select('a')]==[s['id'] for s in h.select('section')]
assert h.select_one('#members #supervision')
