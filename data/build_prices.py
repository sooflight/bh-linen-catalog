import json
rows=[]
seen=set()
dups=[]
with open('prices_raw.txt',encoding='utf-8') as f:
    for ln in f:
        ln=ln.rstrip('\n')
        if not ln.strip(): continue
        parts=ln.split('§')
        assert len(parts)==6, f"bad field count ({len(parts)}): {ln}"
        name,sku,t1,t2,t3,contact=parts
        def num(x):
            x=x.strip()
            return float(x) if x else None
        rows.append({"n":name,"s":sku,"t":[num(t1),num(t2),num(t3)],"c":int(contact)})
        key=name.strip().lower()
        if key in seen: dups.append(name)
        seen.add(key)
out={
 "_meta":{"source":"BH Linen Wholesale Pricing Sheet (Notion)","pulled":"2026-12-04",
   "tiers":["1-14 yd","15-29 yd","30-59 yd","60+ yd"],
   "note":"t = [1-14, 15-29, 30-59] $/yd. c=1 means 60+ yd tier is quote-only (sales@bhlinen.com). Join key is name (matched to Shopify title); s = SKU (secondary)."},
 "rows":rows
}
with open('prices.json','w',encoding='utf-8') as f:
    json.dump(out,f,ensure_ascii=False,indent=0)
print("rows:",len(rows))
print("unique names:",len(seen))
print("duplicate names:",dups)
