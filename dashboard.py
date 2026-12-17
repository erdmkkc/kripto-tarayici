"""Kağıt işlem günlüğünden tek dosyalık web paneli (docs/index.html) üretir.

GitHub Pages ile yayınlanır: Settings > Pages > Branch: main, Folder: /docs.
Veri HTML içine gömülür; harici kütüphane/ağ isteği yok.
"""
import json
import os
import time

KEEP = ("name", "dir", "mode", "live", "setup", "score", "entry", "stop", "tp1", "target", "exit",
        "reason", "r_net", "r_gross", "fee_r", "ts", "closed_ts", "tp1_hit", "status", "rr2", "pnl_net_usd")


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _compact(sig, default_mode):
    out = {k: sig.get(k) for k in KEEP if sig.get(k) is not None}
    out["mode"] = sig.get("mode", default_mode)
    out["live"] = bool(sig.get("live"))
    jr = sig.get("journal") or {}
    ind = jr.get("indicators") or {}
    if "setup" not in out and ind.get("setup"):
        out["setup"] = ind["setup"]
    out["regime"] = ind.get("h_dir") or jr.get("regime")
    out["btc_regime"] = ind.get("btc_trend_4h")
    out["adx_4h"] = ind.get("adx_4h")
    return out


def build_payload(hourly):
    # Older state files may still contain scalp records; exclude them from this dashboard.
    trades = [_compact(s, "hourly") for s in hourly.get("signals", [])
              if s.get("mode", "hourly") == "hourly"]
    watch = []
    for key, w in (hourly.get("watch") or {}).items():
        name, d = key.split("|")
        watch.append({"name": name, "dir": d, "since": w.get("since"), "entry_score": w.get("entry_score"),
                      "last_score": w.get("last_score"), "reasons": w.get("reasons", []),
                      "missing": w.get("missing", [])})
    return {"generated": int(time.time() * 1000), "trades": trades, "watch": watch,
            "exits": hourly.get("watch_exits", [])}


TEMPLATE = r"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kripto Fırsat Paneli</title>
<style>
:root{--bg:#0d1117;--card:#161b22;--line:#30363d;--tx:#e6edf3;--mut:#8b949e;--g:#3fb950;--r:#f85149;--b:#58a6ff;--y:#d29922}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:14px}
h1{font-size:20px;margin:6px 0}h2{font-size:15px;margin:22px 0 8px;color:var(--b)}
.mut{color:var(--mut)}.g{color:var(--g)}.r{color:var(--r)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px}
.card b{display:block;font-size:20px}.card span{font-size:12px;color:var(--mut)}
.bar{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
button{background:var(--card);color:var(--tx);border:1px solid var(--line);border-radius:6px;padding:5px 10px;cursor:pointer}
button.on{background:var(--b);color:#04121f;border-color:var(--b)}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:640px}
th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap;font-size:13px}
th{color:var(--mut);font-weight:600}
.tag{padding:1px 6px;border-radius:10px;font-size:11px;border:1px solid var(--line)}
.warn{background:#2d2208;border:1px solid var(--y);color:#f2cc60;border-radius:8px;padding:8px 10px;margin:10px 0}
svg{width:100%;height:190px;background:var(--card);border:1px solid var(--line);border-radius:8px}
</style></head><body><div class="wrap">
<h1>🧭 Kripto Fırsat Paneli</h1>
<div class="mut" id="gen"></div>
<div class="warn">Bu panel fırsat tarayıcısının planlarını ve otomatik kâğıt takibini gösterir; gerçek portföyünü veya senin açtığın işlemleri temsil etmez. Karar ve işlem yönetimi sana aittir.</div>
<div class="warn" id="evidence"></div>
<div class="bar" id="f1"></div>
<div class="cards" id="cards"></div>
<h2>Kazanç eğrisi (kümülatif net R)</h2><svg id="eq" viewBox="0 0 800 190" preserveAspectRatio="none"></svg>
<h2>Son 14 gün (günlük net R)</h2><div class="scroll"><table id="days"></table></div>
<h2>Kırılım (segment)</h2><div class="scroll"><table id="seg"></table></div>
<h2>Takip edilen fırsat planları (kâğıt kayıt)</h2><div class="scroll"><table id="open"></table></div>
<h2>İzleme listesi</h2><div class="scroll"><table id="watch"></table></div>
<h2>Takipten çıkanlar (son tarama)</h2><div class="scroll"><table id="exits"></table></div>
<h2>Kapanan kâğıt planları (son 80)</h2><div class="bar" id="f2"></div><div class="scroll"><table id="closed"></table></div>
</div>
<script>
const D=__DATA__;
const TZ='Europe/Istanbul';
const fmt=(ms)=>ms?new Date(ms).toLocaleString('tr-TR',{timeZone:TZ,day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}):'-';
const num=(x,d=2)=>x==null?'-':(Math.abs(x)>=100?x.toFixed(1):Math.abs(x)>=1?x.toFixed(3):x.toPrecision(4));
const sgn=(x,d=2)=>x==null?'-':(x>0?'+':'')+x.toFixed(d);
const cls=x=>x>0?'g':x<0?'r':'';
document.getElementById('gen').textContent='Güncelleme: '+fmt(D.generated)+' (TSİ)';
let F1='all',F2='all';
const closedAll=()=>D.trades.filter(t=>t.status==='closed'&&t.r_net!=null).sort((a,b)=>(a.closed_ts||0)-(b.closed_ts||0));
function pick(list,f){
  if(f==='live')return list.filter(t=>t.live&&t.mode==='hourly');
  if(f==='shadow')return list.filter(t=>!t.live&&t.mode==='hourly');
  if(f==='hourly')return list.filter(t=>t.mode==='hourly');
  if(f==='win')return list.filter(t=>t.r_net>0);
  if(f==='loss')return list.filter(t=>t.r_net<=0);
  return list;
}
function stats(L){
  const n=L.length;if(!n)return null;
  const w=L.filter(t=>t.r_net>0),l=L.filter(t=>t.r_net<0);
  const gw=w.reduce((a,t)=>a+t.r_net,0),gl=Math.abs(l.reduce((a,t)=>a+t.r_net,0));
  let eq=0,pk=0,dd=0;L.forEach(t=>{eq+=t.r_net;pk=Math.max(pk,eq);dd=Math.max(dd,pk-eq)});
  const tp1=L.filter(t=>t.tp1_hit).length,full=L.filter(t=>t.reason==='hedef').length;
  const z=1.96,p=w.length/n,z2=z*z,den=1+z2/n,center=(p+z2/(2*n))/den;
  const margin=z*Math.sqrt(p*(1-p)/n+z2/(4*n*n))/den,lo=Math.max(0,(center-margin)*100),hi=Math.min(100,(center+margin)*100);
  return {n,win:w.length/n*100,net:eq,exp:eq/n,pf:gl?gw/gl:null,dd,tp1:tp1/n*100,full:full/n*100,
    lo,hi,aw:w.length?gw/w.length:0,al:l.length?-gl/l.length:0};
}
function btns(id,opts,cur,set){
  const el=document.getElementById(id);el.innerHTML='';
  opts.forEach(([k,t])=>{const b=document.createElement('button');b.textContent=t;if(k===cur)b.className='on';b.onclick=()=>{set(k);render()};el.appendChild(b)});
}
function cards(s){
  const el=document.getElementById('cards');
  if(!s){el.innerHTML='<div class="card"><b>0</b><span>kapanan işlem</span></div>';return}
  const c=(v,l,k='')=>`<div class="card"><b class="${k}">${v}</b><span>${l}</span></div>`;
  el.innerHTML=c(s.n,'kapanan işlem')+c(sgn(s.net)+'R','toplam net',cls(s.net))+c(sgn(s.exp,3)+'R','işlem başına beklenti',cls(s.exp))
   +c(s.win.toFixed(0)+'%','kazanma; geçmiş %95 aralık '+s.lo.toFixed(0)+'–'+s.hi.toFixed(0))
   +c(s.full.toFixed(0)+'%','tam hedef (TP2)')+c(s.tp1.toFixed(0)+'%','TP1\'e ulaşan')
   +c(s.pf==null?'-':s.pf.toFixed(2),'profit factor')+c(s.dd.toFixed(1)+'R','maks. düşüş','r')
   +c(sgn(s.aw)+'R / '+sgn(s.al)+'R','ort. kazanç / kayıp');
}
function equity(L){
  const svg=document.getElementById('eq');let eq=0;const pts=[0];L.forEach(t=>{eq+=t.r_net;pts.push(eq)});
  if(pts.length<2){svg.innerHTML='<text x="20" y="95" fill="#8b949e">Henüz kapanan işlem yok</text>';return}
  const mn=Math.min(...pts),mx=Math.max(...pts),pad=(mx-mn)*.1||1,lo=mn-pad,hi=mx+pad;
  const X=i=>10+i*(780/(pts.length-1)),Y=v=>180-(v-lo)/(hi-lo)*170;
  const path=pts.map((v,i)=>(i?'L':'M')+X(i).toFixed(1)+' '+Y(v).toFixed(1)).join(' ');
  svg.innerHTML=`<line x1="10" x2="790" y1="${Y(0)}" y2="${Y(0)}" stroke="#30363d" stroke-dasharray="4"/><path d="${path}" fill="none" stroke="${eq>=0?'#3fb950':'#f85149'}" stroke-width="2"/><text x="14" y="16" fill="#8b949e" font-size="12">${hi.toFixed(1)}R</text><text x="14" y="186" fill="#8b949e" font-size="12">${lo.toFixed(1)}R</text>`;
}
function days(L){
  const m={};L.forEach(t=>{const k=new Date(t.closed_ts||t.ts).toLocaleDateString('sv-SE',{timeZone:TZ});(m[k]=m[k]||{n:0,r:0});m[k].n++;m[k].r+=t.r_net});
  const ks=Object.keys(m).sort().slice(-14).reverse();
  document.getElementById('days').innerHTML='<tr><th>Gün</th><th>İşlem</th><th>Net R</th></tr>'+(ks.map(k=>`<tr><td>${k}</td><td>${m[k].n}</td><td class="${cls(m[k].r)}">${sgn(m[k].r)}</td></tr>`).join('')||'<tr><td colspan=3 class="mut">veri yok</td></tr>');
}
function seg(L){
  const rows=[];
  const add=(label,f)=>{const s=stats(L.filter(f));if(s)rows.push(`<tr><td>${label}</td><td>${s.n}</td><td>${s.win.toFixed(0)}% (${s.lo.toFixed(0)}–${s.hi.toFixed(0)})</td><td class="${cls(s.net)}">${sgn(s.net)}</td><td class="${cls(s.exp)}">${sgn(s.exp,3)}</td><td>${s.pf==null?'-':s.pf.toFixed(2)}</td></tr>`)};
  add('Yön: LONG',t=>t.dir==='LONG');add('Yön: SHORT',t=>t.dir==='SHORT');
  add('Kurulum: geri çekilme (PB)',t=>t.setup==='PB');add('Kurulum: kırılım (BO)',t=>t.setup==='BO');add('Kurulum: eski motor',t=>!t.setup);
  add('Üst trend: yükseliş',t=>t.regime==='up');add('Üst trend: düşüş',t=>t.regime==='down');add('BTC 4s: yükseliş',t=>t.btc_regime===true);add('BTC 4s: düşüş',t=>t.btc_regime===false);
  add('PB + LONG',t=>t.setup==='PB'&&t.dir==='LONG');add('PB + SHORT',t=>t.setup==='PB'&&t.dir==='SHORT');
  add('BO + LONG',t=>t.setup==='BO'&&t.dir==='LONG');add('BO + SHORT',t=>t.setup==='BO'&&t.dir==='SHORT');
  add('Skor ≥ 7',t=>t.score>=7);add('Skor 6-7',t=>t.score>=6&&t.score<7);add('Skor < 6',t=>t.score<6);
  add('Canlı (kağıt)',t=>t.live);add('Gölge (ölçüm)',t=>!t.live);
  document.getElementById('seg').innerHTML='<tr><th>Segment</th><th>İşlem</th><th>Kazanma (%95 geçmiş aralığı)</th><th>Net R</th><th>Beklenti</th><th>PF</th></tr>'+(rows.join('')||'<tr><td colspan=6 class="mut">veri yok</td></tr>');
}
function openT(){
  const L=D.trades.filter(t=>t.status==='open').sort((a,b)=>b.ts-a.ts);
  document.getElementById('open').innerHTML='<tr><th>Açılış</th><th>Coin</th><th>Yön</th><th>Tür</th><th>Giriş</th><th>Stop</th><th>TP1</th><th>TP2</th><th>Durum</th></tr>'+
  (L.map(t=>`<tr><td>${fmt(t.ts)}</td><td><b>${t.name}</b></td><td class="${t.dir==='LONG'?'g':'r'}">${t.dir}</td><td>${t.live?'canlı':'gölge'}${t.setup?' • '+t.setup:''}</td><td>${num(t.entry)}</td><td>${num(t.stop)}</td><td>${t.tp1!=null?num(t.tp1):'-'}</td><td>${num(t.target)}</td><td>${t.tp1_hit?'<span class="g">TP1 alındı, stop girişte</span>':'<span class="mut">bekliyor</span>'}</td></tr>`).join('')||'<tr><td colspan=9 class="mut">Açık işlem yok</td></tr>');
}
function watchT(){
  document.getElementById('watch').innerHTML='<tr><th>Coin</th><th>Yön</th><th>Skor</th><th>Neden takipte</th><th>Tetik için eksik</th></tr>'+
  (D.watch.map(w=>`<tr><td><b>${w.name}</b></td><td class="${w.dir==='LONG'?'g':'r'}">${w.dir}</td><td>${w.last_score} <span class="mut">(giriş ${w.entry_score})</span></td><td style="white-space:normal">${(w.reasons||[]).join('; ')}</td><td style="white-space:normal">${(w.missing||[]).join('; ')||'-'}</td></tr>`).join('')||'<tr><td colspan=5 class="mut">Takipte coin yok</td></tr>');
  document.getElementById('exits').innerHTML='<tr><th>Coin</th><th>Yön</th><th>Neden çıktı</th></tr>'+
  ((D.exits||[]).map(e=>`<tr><td><b>${e.name}</b></td><td>${e.dir}</td><td style="white-space:normal">${e.why}</td></tr>`).join('')||'<tr><td colspan=3 class="mut">-</td></tr>');
}
function closedT(L){
  const R=pick(L,F2).slice(-80).reverse();
  document.getElementById('closed').innerHTML='<tr><th>Kapanış</th><th>Coin</th><th>Yön</th><th>Tür</th><th>Giriş</th><th>Çıkış</th><th>Neden</th><th>Net R</th></tr>'+
  (R.map(t=>`<tr><td>${fmt(t.closed_ts)}</td><td><b>${t.name}</b></td><td class="${t.dir==='LONG'?'g':'r'}">${t.dir}</td><td>${t.live?'canlı':'gölge'}${t.setup?' • '+t.setup:''}</td><td>${num(t.entry)}</td><td>${num(t.exit)}</td><td>${t.reason||''}${t.tp1_hit?' (TP1 alındı)':''}</td><td class="${cls(t.r_net)}">${sgn(t.r_net)}</td></tr>`).join('')||'<tr><td colspan=8 class="mut">Kapanan işlem yok</td></tr>');
}
function render(){
  const all=closedAll(),L=pick(all,F1);
  const evidence=stats(L),e=document.getElementById('evidence');
  e.textContent=evidence?`Tarihsel kazanma oranı için Wilson %95 aralığı gösterilir (${evidence.n} kapanmış plan). Bağımsız sonuç varsayar; birbiriyle ilişkili coin sinyalleri aralığı gereğinden daraltabilir. Gelecek başarı olasılığı değildir; 50 işlemin altındaki segmentleri temkinli yorumla.`:'Henüz tarihsel performans örneği yok.';
  btns('f1',[['all','Hepsi'],['hourly','Saatlik'],['live','Saatlik canlı'],['shadow','Gölge']],F1,k=>F1=k);
  btns('f2',[['all','Hepsi'],['win','Kazananlar'],['loss','Kaybedenler'],['live','Canlı']],F2,k=>F2=k);
  cards(stats(L));equity(L);days(L);seg(L);openT();watchT();closedT(L);
}
render();
</script></body></html>
"""


def write_dashboard(state_path, out_path):
    payload = build_payload(_load(state_path))
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.replace("__DATA__", data)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(html)
    os.replace(tmp, out_path)
    # Pages Jekyll isleme yapmasin
    open(os.path.join(os.path.dirname(out_path) or ".", ".nojekyll"), "a").close()
    return out_path
