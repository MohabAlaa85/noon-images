# Jumia PO builder (08.12.2026). Same as mkpo02.py, but reads jumia_po_map.json,
# so packs, mixed packs and sets put every component on the PO.
# Usage: python3 mkpo03.py <orders.csv> PO-J-ddmm dd.mm.2026 <list date dd.mm> x
# orders.csv columns: Order Number, Seller Sku, Status, Created At
# Needs in the same folder: jumia_po_map.json, <stock list json> (new02.json = STOCK_2.12), po2.html (template)
import csv,json,re,html,sys
from collections import Counter
norm=lambda s: re.sub(r'\s+',' ',s or '').strip().upper()
src,pono,date,listdate,out=sys.argv[1:6]
LIST=sys.argv[6] if len(sys.argv)>6 else 'new02.json'
rows=list(csv.DictReader(open(src,encoding='utf-8-sig')))
MAP=json.load(open('jumia_po_map.json'))   # sku -> {"items": [[M&A list name, pieces], ...]}
new=json.load(open(LIST)); idx={norm(r['name']):i for i,r in enumerate(new)}
q=Counter(); missing=[]
for r in rows:
    if r['Status']!='Ready To Ship': continue
    e=MAP.get(r['Seller Sku'])
    if not e: missing.append(r['Seller Sku']); continue
    for name,pcs in e['items']: q[name]+=pcs
if missing: sys.exit(f"Jumia SKUs not in jumia_po_map.json (add them with their M&A list name): {sorted(set(missing))}")
lines=[];flags=[];notlisted=[]
for n,c in q.items():
    if norm(n) not in idx: notlisted.append(f"{n} x{c}"); continue
    L=new[idx[norm(n)]]; cost=205.0 if L['bc']=='5010622018258' else round(float(L['cost']),2)
    warn=c>float(L['qty'] or 0)
    if warn: flags.append(f"{L['name']}: {c} ordered, list has {L['qty']}")
    lines.append((idx[norm(n)],L,c,cost,warn))
lines.sort(key=lambda x:x[0])
f=lambda v:f"{v:,.2f}"
tr=''.join(f"<tr><td>{k}</td><td class=p>{'⚠ ' if w else ''}{html.escape(L['name'])}</td><td class=bc>{L['bc']}</td><td class=c>{c}</td><td class=r>{f(cost)}</td><td class=r>{f(c*cost)}</td></tr>" for k,(_,L,c,cost,w) in enumerate(lines,1))
tot=sum(c*cost for _,L,c,cost,w in lines); pcs=sum(c for _,L,c,cost,w in lines)
H=open('po2.html',encoding='utf-8').read()
H=re.sub(r'(<table><tr><th>#</th>.*?</tr>).*?(</table>)',lambda mm:mm.group(1)+tr+mm.group(2),H,count=1,flags=re.S)
H=re.sub(r'PO-J-\d+',pono,H).replace('Date: 18.11.2026','Date: '+date).replace('M&amp;A list 16.11','M&amp;A list '+listdate).replace('stock list of 16.11.2026','stock list of '+listdate+'.2026')
H=re.sub(r'<td>Lines</td><td class=r>\d+',f'<td>Lines</td><td class=r>{len(lines)}',H)
H=re.sub(r'<td>Pieces</td><td class=r>\d+',f'<td>Pieces</td><td class=r>{pcs}',H)
H=re.sub(r'<td>Total EGP</td><td class=r>[\d,.]+',f'<td>Total EGP</td><td class=r>{f(tot)}',H)
open('po_cur.html','w',encoding='utf-8').write(H)
print('lines',len(lines),'pieces',pcs,'total',round(tot,2))
print('more ordered than list qty:',flags)
print('NOT on this stock list (out of stock -> OOS list):',notlisted)
print('orders',sorted({r['Order Number'] for r in rows if r['Status']=='Ready To Ship'}), min(r['Created At'] for r in rows), max(r['Created At'] for r in rows))
