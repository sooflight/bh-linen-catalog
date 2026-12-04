import json,re
cat=json.load(open('cat_all.json'))
M={}
for ln in open('swatches_raw.txt',encoding='utf-8'):
    ln=ln.strip()
    if not ln or '|' not in ln: continue
    sku,h=ln.split('|',1)
    M.setdefault(sku.strip().upper(),h.strip())   # first wins
FAM={'LND-':'swatch-linen-novelty-herringbone-yarn-dyed-stripe','LNG-':'swatch-linen-novelty-herringbone-yarn-dyed','LNF':'swatch-pure-linen-herringbone-fabric-10oz'}
SKU_OVR={'LNG-GZ2T':'swatch-pure-linen-2-tone-gauze-fabric-3-5-oz-y',
 'LNY-LHLC':'swatch-pure-linen-2-tone-houndstooth-largecheck-fabric-natural-ivory-copy',
 'LNY-JS35':'pure-linen-3-tone-jacquard-stripe-fabric','LNE-STY1':'swatch-pure-linen-dense-flower-embroidered-fabric',
 'LNE-STY2':'swatch-pure-linen-tile-flower-embroidered-fabric'}
NAMEMAP=[('shadow stripe','swatch-pure-linen-yarn-dyed-shadow-stripe-3-tone'),
 ('stripe 3-tone','swatch-pure-linen-yarn-dyed-stripe-3tone-fabric'),
 ('crinkled gauze','swatch-pure-linen-crinkled-gauze-3-6-oz-y-fabric-lsg-cgz3'),
 ('windmill','swatch-pure-linen-windmill-interwoven-2-tone-fabric-lny-wi2t'),
 ('houndstooth checker','swatch-pure-linen-houndstooth-checker-fabric-lny-htck'),
 ('3-tone jacquard stripe','pure-linen-3-tone-jacquard-stripe-fabric'),
 ('dense flower','swatch-pure-linen-dense-flower-embroidered-fabric'),
 ('tile flower','swatch-pure-linen-tile-flower-embroidered-fabric'),
 ('2-tone gauze','swatch-pure-linen-2-tone-gauze-fabric-3-5-oz-y'),
 ('linen/silk','swatch-linen-silk-blend-fabric'),
 ('gauze','swatch-pure-linen-gauze-2oz-fabric'),
 ('7.2','swatch-pure-linen-7oz-fabric'),
 ('10.5','pure-linen-10oz-fabric'),
 ('7 oz','swatch-pure-linen-7oz-fabric')]
def nt(t):
    t=re.sub(r'\([^)]*\)','',t); t=re.sub(r'\[[^\]]*\]','',t)
    return re.sub(r'\s+',' ',t.lower()).strip()
def look(sku,title):
    s=(sku or '').strip().strip('()').upper()
    if s and s in M: return M[s],'exact'
    if s in SKU_OVR: return SKU_OVR[s],'ovr'
    for pre,h in FAM.items():
        if s.startswith(pre): return h,'fam'
    best=None
    for k,h in M.items():
        if len(k)>=6 and s.startswith(k):
            if not best or len(k)>len(best[0]): best=(k,h)
    if best: return best[1],'prefix'
    n=nt(title)
    for key,h in NAMEMAP:
        if key in n: return h,'name'
    return '','none'
out={};rep={}
for n in cat:
    h,src=look((n.get('m') or {}).get('sku'),n['title'])
    out[n['id']]=h
    rep[src]=rep.get(src,0)+1
json.dump(out,open('swatch_by_id.json','w'),ensure_ascii=False)
tot=len(cat);matched=sum(1 for v in out.values() if v)
print('products',tot,'| swatch linked',matched,'| collection fallback',tot-matched)
print('by source:',rep)
print('--- fallback (no swatch) ---')
for n in cat:
    if not out[n['id']]: print('   ',n['title'])
