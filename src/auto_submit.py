import json, os, requests
from pathlib import Path
from .utils import ROOT

def submit_approved_directories(settings, brand, product):
    if not settings.get('auto_submit') or os.getenv('ENABLE_APPROVED_DIRECTORY_SUBMISSIONS','').lower()!='true':
        return []
    config=json.loads((ROOT/'config/directories.json').read_text(encoding='utf-8'))
    results=[]
    for d in config.get('directories',[]):
        if not d.get('enabled'): continue
        endpoint=d.get('endpoint','')
        if not endpoint.startswith('https://') or '.example' in endpoint: continue
        token_name=d.get('auth_secret_name','')
        token=os.getenv(token_name) if token_name else None
        payload=json.loads(json.dumps(d.get('payload_template',{})))
        replacements={'brand_name':brand['brand_name'],'site_url':brand['site_url'],
                      'description':product.get('description',''),'product_url':product.get('url',''),
                      'product_title':product.get('title','')}
        def fill(x):
            if isinstance(x,dict): return {k:fill(v) for k,v in x.items()}
            if isinstance(x,list): return [fill(v) for v in x]
            if isinstance(x,str):
                for k,v in replacements.items(): x=x.replace('{{'+k+'}}',str(v))
            return x
        headers={'Content-Type':'application/json','User-Agent':'OtakuOriginalsBacklinkResearch/1.0'}
        if token: headers['Authorization']='Bearer '+token
        try:
            r=requests.post(endpoint,json=fill(payload),headers=headers,timeout=20)
            results.append({'directory':d.get('name'),'status_code':r.status_code,'success':r.ok,
                            'response_excerpt':r.text[:300]})
        except requests.RequestException as e:
            results.append({'directory':d.get('name'),'success':False,'error':str(e)[:300]})
    return results
