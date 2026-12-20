from ddgs import DDGS
from .utils import clean_text, domain_of, polite_sleep

def find_prospects(queries, site_domain, limit=8):
    rows=[]; seen=set()
    with DDGS() as ddgs:
        for item in queries:
            q=item.get('query','') if isinstance(item,dict) else str(item)
            try:
                results=ddgs.text(q, max_results=limit)
                for r in results:
                    url=r.get('href') or r.get('url')
                    if not url or site_domain in domain_of(url): continue
                    key=url.split('#')[0].rstrip('/')
                    if key in seen: continue
                    seen.add(key)
                    rows.append({'url':url,'domain':domain_of(url),'title':clean_text(r.get('title',''),250),
                                 'snippet':clean_text(r.get('body',''),500),'query':q,
                                 'intent':item.get('intent','') if isinstance(item,dict) else ''})
                polite_sleep(1.2)
            except Exception as e:
                rows.append({'url':'','domain':'','title':'Search provider error','snippet':str(e)[:300],'query':q,'intent':'error'})
    return rows
