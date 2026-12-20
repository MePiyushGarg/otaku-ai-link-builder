import re, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from .utils import clean_text

HEADERS = {'User-Agent':'OtakuOriginalsBacklinkResearch/1.0'}

def get_sitemap_urls(site_url, timeout=15, limit=500):
    candidates = [urljoin(site_url, '/sitemap.xml'), urljoin(site_url, '/sitemap_index.xml')]
    found=[]; seen=set()
    for sitemap in candidates:
        try:
            r=requests.get(sitemap, headers=HEADERS, timeout=timeout); r.raise_for_status()
            soup=BeautifulSoup(r.text, 'xml')
            locs=[x.get_text(strip=True) for x in soup.find_all('loc')]
            for loc in locs:
                if loc.endswith('.xml') and 'sitemap' in loc.lower():
                    try:
                        sr=requests.get(loc, headers=HEADERS, timeout=timeout); sr.raise_for_status()
                        sub=BeautifulSoup(sr.text,'xml')
                        locs.extend(x.get_text(strip=True) for x in sub.find_all('loc'))
                    except requests.RequestException: pass
            for u in locs:
                if u.startswith(site_url) and u not in seen:
                    seen.add(u); found.append(u)
                if len(found)>=limit: return found
        except requests.RequestException: continue
    return found

def extract_page(url, timeout=15, user_agent=None):
    headers={'User-Agent':user_agent or HEADERS['User-Agent']}
    r=requests.get(url, headers=headers, timeout=timeout); r.raise_for_status()
    soup=BeautifulSoup(r.text,'html.parser')
    for x in soup(['script','style','noscript','svg']): x.decompose()
    title=clean_text(soup.title.get_text(' ',strip=True) if soup.title else '',200)
    desc=''
    md=soup.find('meta',attrs={'name':'description'})
    if md: desc=clean_text(md.get('content',''),500)
    h1=clean_text(soup.h1.get_text(' ',strip=True) if soup.h1 else '',200)
    text=clean_text(soup.get_text(' ',strip=True),1500)
    product=False
    for script in soup.find_all('script',type='application/ld+json'):
        raw=script.string or script.get_text()
        if 'Product' in raw: product=True
    if any(k in (url+' '+title+' '+h1).lower() for k in ['/product','/products/','figure','manga']): product=True
    return {'url':url,'title':title,'description':desc or h1 or text[:300], 'content_excerpt':text[:700], 'is_product':product}
