import json,re
from collections import defaultdict,Counter
cat=json.load(open('cat_all.json'))
pr=json.load(open('prices.json'))['rows']

def norm(s):
    s=s.lower().replace('/y²','').replace('/y2','')
    s=re.sub(r'(\d)oz',r'\1 oz',s); s=s.replace('oz','')
    s=re.sub(r"bh linen'?s",'',s); s=re.sub(r'\bfabric\b','',s); s=re.sub(r'\bnovelty\b','',s)
    s=re.sub(r'[^a-z0-9()/. ]',' ',s); s=re.sub(r'\s+',' ',s).strip(); return s
def paren(t):
    m=re.search(r'\(([^)]+)\)',t); return (m.group(1).strip().lower() if m else '')
PREM=('natural','mixed','pfd','ivory','off-white','offwhite')
def prem(color): return any(p in color for p in PREM)

pbyname={norm(r['n']):r for r in pr}
bysku=defaultdict(list)
for r in pr:
    sk=(r['s'] or '').strip().strip('()').upper()
    if sk: bysku[sk].append(r)

out={}; rep={'name':0,'skucolor':[],'skumodal':[],'quote':[]}
for n in cat:
    pid=n['id']; title=n['title']; sku=((n.get('m') or {}).get('sku') or '').strip().strip('()').upper()
    k=norm(title); r=pbyname.get(k)
    if r: out[pid]={'t':r['t'],'c':r['c'],'src':'name'}; rep['name']+=1; continue
    rows=bysku.get(sku,[]); col=paren(title)
    # 1) same SKU + exact same color -> inherit (handles weight-label typos)
    same=[x for x in rows if paren(x['n'])==col and col]
    if same:
        out[pid]={'t':same[0]['t'],'c':same[0]['c'],'src':'sku-color'}; rep['skucolor'].append((title,sku)); continue
    # 2) premium color with no exact match -> quote (don't guess a premium rate)
    if prem(col) or not rows:
        out[pid]={'t':[None,None,None],'c':1,'src':'quote'}; rep['quote'].append((title,sku)); continue
    # 3) plain dyed color -> modal price among the SKU's non-premium rows
    nonprem=[tuple(x['t']) for x in rows if not prem(paren(x['n']))]
    if nonprem:
        t=list(Counter(nonprem).most_common(1)[0][0])
        c=max(x['c'] for x in rows)
        out[pid]={'t':t,'c':c,'src':'sku'}; rep['skumodal'].append((title,sku,t)); continue
    out[pid]={'t':[None,None,None],'c':1,'src':'quote'}; rep['quote'].append((title,sku))

json.dump(out,open('price_by_id.json','w'),ensure_ascii=False)
print('exact name match      :',rep['name'])
print('SKU+exact color match :',len(rep['skucolor']))
for t,s in rep['skucolor']: print('     =',t)
print('SKU modal (std colors):',len(rep['skumodal']))
for t,s,tt in rep['skumodal']: print('     ~',t,'=> $'+str(tt[0]))
print('quote-only (for Simon):',len(rep['quote']))
for t,s in rep['quote']: print('     ?',t)
priced=rep['name']+len(rep['skucolor'])+len(rep['skumodal'])
print('PRICED:',priced,'/',len(cat),' QUOTE:',len(rep['quote']))
