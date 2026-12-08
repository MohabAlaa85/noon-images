import csv,json,re,html,sys
from collections import Counter
norm=lambda s: re.sub(r'\s+',' ',s or '').strip().upper()
src,pono,date,listdate,out=sys.argv[1:6]
rows=list(csv.DictReader(open(src,encoding='utf-8-sig')))
MJ=json.load(open('mapped.json')); m={x['sku']:x['names'] for x in MJ}; PK={x['sku']:x.get('pack',1) or 1 for x in MJ}
for k,v in json.load(open('extra_map.json')).items(): m.setdefault(k,v['company'])
new=json.load(open('new02.json')); idx={norm(r['name']):i for i,r in enumerate(new)}
q=Counter()
for r in rows:
    if r['Status']=='Ready To Ship': q[m[r['Seller Sku']][0]]+=PK.get(r['Seller Sku'],1)
lines=[];flags=[]
for n,c in q.items():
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
print(len(lines),pcs,round(tot,2),flags,sorted({r['Order Number'] for r in rows}), min(r['Created At'] for r in rows), max(r['Created At'] for r in rows))
