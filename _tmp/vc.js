window.jUp=async function(type,act,url,name){const w=ms=>new Promise(r=>setTimeout(r,ms));
for(let i=0;i<20 && !/Add multiple products/.test(document.body.innerText);i++) await w(500); await w(1000);
const h=[...document.querySelectorAll('*')].find(e=>e.childElementCount==0&&/Add multiple products/.test(e.textContent));
let el=h; while(el && !el.querySelector('button')) el=el.parentElement; el.querySelector('button').click();
for(let i=0;i<20 && document.querySelectorAll('mat-select').length<3;i++) await w(500);
const sels=document.querySelectorAll('mat-select');
sels[0].click(); await w(800); [...document.querySelectorAll('mat-option')].find(o=>new RegExp(type).test(o.textContent)).click(); await w(800);
sels[1].click(); await w(800); [...document.querySelectorAll('mat-option')].find(o=>new RegExp(act).test(o.textContent)).click(); await w(800);
for(let k=0;k<2;k++){const bt=[...document.querySelectorAll('button')].filter(b=>/^Next$/i.test(b.textContent.trim())&&b.offsetParent).pop(); if(bt){bt.click(); await w(1500);}}
const blob=await fetch(url+'?'+Date.now()).then(r=>r.blob());
const f=new File([blob],name,{type:name.endsWith('csv')?'text/csv':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});
const inp=document.querySelector('input[type=file]'); if(!inp) return 'no file input'; const dt=new DataTransfer(); dt.items.add(f); inp.files=dt.files; inp.dispatchEvent(new Event('change',{bubbles:true}));
return blob.size;};
window.jHist=async function(){const w=ms=>new Promise(r=>setTimeout(r,ms));[...document.querySelectorAll('span')].find(s=>s.textContent.trim()=='refresh')?.click(); await w(3000); return [...document.querySelectorAll('tr')].slice(1,3).map(r=>r.innerText.replace(/\s+/g,' ')).join('\n');};
window.readX=async function(url){const buf=new Uint8Array(await fetch(url).then(r=>r.arrayBuffer()));
const dv=new DataView(buf.buffer); let eocd=buf.length-22; while(dv.getUint32(eocd,true)!==0x06054b50) eocd--;
let off=dv.getUint32(eocd+16,true), n=dv.getUint16(eocd+10,true); const files={};
for(let i=0;i<n;i++){const nl=dv.getUint16(off+28,true),el=dv.getUint16(off+30,true),cl=dv.getUint16(off+32,true),lo=dv.getUint32(off+42,true),cs=dv.getUint32(off+20,true),m=dv.getUint16(off+10,true);const name=new TextDecoder().decode(buf.slice(off+46,off+46+nl));files[name]={lo,cs,m};off+=46+nl+el+cl;}
async function rd(nm){const f=files[nm]; const lnl=dv.getUint16(f.lo+26,true),lel=dv.getUint16(f.lo+28,true); const data=buf.slice(f.lo+30+lnl+lel,f.lo+30+lnl+lel+f.cs); if(f.m===0) return new TextDecoder().decode(data); const s=new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw')); return await new Response(s).text();}
const ss=files['xl/sharedStrings.xml']?await rd('xl/sharedStrings.xml'):''; const strs=[...ss.matchAll(/<si>([\s\S]*?)<\/si>/g)].map(m=>m[1].replace(/<[^>]+>/g,''));
const sh=await rd('xl/worksheets/sheet1.xml');
const rows=[...sh.matchAll(/<row[^>]*>([\s\S]*?)<\/row>/g)].map(r=>{const o={}; for(const c of r[1].matchAll(/<c r="([A-Z]+)\d+"([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g)){const attrs=c[2], inner=c[3]||''; let v=(inner.match(/<v>([\s\S]*?)<\/v>/)||[])[1]; const t=(inner.match(/<t[^>]*>([\s\S]*?)<\/t>/)||[])[1]; if(/t="s"/.test(attrs)) v=strs[+v]; else if(t!==undefined) v=t; o[c[1]]=v||'';} return o;});
const h=rows[0]; const sk=Object.keys(h).find(k=>h[k]=='SellerSKU'), ek=Object.keys(h).find(k=>h[k]=='ERROR_MESSAGES');
return rows.slice(1).map(o=>o[sk]+' :: '+(o[ek]||'').slice(0,250)).join('\n');};
window.lastErr=async function(){const tr=[...document.querySelectorAll('tr')][1]; const a=[...tr.querySelectorAll('a')].map(x=>x.href).pop(); return a.endsWith('.csv')? (await fetch(a).then(r=>r.text())).slice(0,3000) : await readX(a);};
'loaded'
