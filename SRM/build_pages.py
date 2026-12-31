# -*- coding: utf-8 -*-
"""生成 SRM 集成的两个软件页面（风格与 SRM 2026 统一：green-700 主色 / 橙色 CTA / 雅黑）"""
import os

DIST = r"D:\vue_project\huaneng2\SRM\dist"

TPL = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{{TITLE}} · SRM 2026</title>
<script src="/assets/echarts.min.js"></script>
<style>
:root{--g700:#15803d;--g800:#166534;--g600:#16a34a;--g100:#dcfce7;--g50:#f0fdf4;
--orange:#ff6803;--txt:#1f2937;--gray:#6b7280;--line:#e5e7eb;}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Microsoft YaHei","Helvetica Neue",helvetica,arial,sans-serif;color:var(--txt);background:#fff}
a{text-decoration:none;color:inherit}
.nav{position:sticky;top:0;z-index:50;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.08);display:flex;align-items:center;justify-content:space-between;padding:0 32px;height:64px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700}
.brand .sun{width:34px;height:34px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#fde047,var(--g600));display:flex;align-items:center;justify-content:center;color:#fff;font-size:18px}
.brand b{color:var(--g800);font-size:18px}.brand small{display:block;color:var(--gray);font-weight:400;font-size:11px}
.nav-links{display:flex;gap:26px;align-items:center;font-size:14px}
.nav-links a{color:#374151;padding:6px 2px;border-bottom:2px solid transparent}
.nav-links a.on{color:var(--g700);border-bottom-color:var(--g700);font-weight:600}
.hero{background:linear-gradient(120deg,var(--g800),var(--g600));color:#fff;padding:38px 32px}
.hero .tag{display:inline-block;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.35);border-radius:999px;padding:4px 14px;font-size:12px;margin-bottom:14px}
.hero h1{font-size:28px;line-height:1.3}
.hero p{margin-top:10px;font-size:14px;opacity:.92;max-width:860px}
.hero .en{font-size:12px;opacity:.75;margin-top:6px}
.wrap{max-width:1180px;margin:0 auto;padding:28px 24px 60px}
.tabs{display:flex;gap:8px;margin-bottom:24px;border-bottom:2px solid var(--line)}
.tabs button{border:none;background:none;font-size:15px;padding:10px 22px;cursor:pointer;color:var(--gray);border-bottom:2px solid transparent;margin-bottom:-2px}
.tabs button.on{color:var(--g700);border-bottom-color:var(--g700);font-weight:700}
.panel{display:none}.panel.on{display:block}
.bar{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:16px}
select,input{border:1px solid var(--line);border-radius:8px;padding:8px 12px;font-size:14px;background:#fff;color:var(--txt)}
select:focus,input:focus{outline:2px solid var(--g100);border-color:var(--g600)}
.btn{background:var(--orange);color:#fff;border:none;border-radius:8px;padding:10px 26px;font-size:15px;cursor:pointer;font-weight:600}
.btn:hover{filter:brightness(.94)}
.btn.ghost{background:var(--g700)}
table.data{width:100%;border-collapse:collapse;font-size:13px}
table.data th{background:var(--g700);color:#fff;padding:9px 10px;text-align:left;white-space:nowrap;position:sticky;top:64px}
table.data td{padding:7px 10px;border-bottom:1px solid #f0f0f0;white-space:nowrap;max-width:340px;overflow:hidden;text-overflow:ellipsis}
table.data tr:nth-child(even) td{background:var(--g50)}
.tbl-box{border:1px solid var(--line);border-radius:10px;overflow:auto;max-height:560px}
.pager{display:flex;gap:8px;align-items:center;margin-top:14px;font-size:13px;color:var(--gray)}
.pager button{border:1px solid var(--line);background:#fff;border-radius:6px;padding:5px 12px;cursor:pointer}
.pager button:disabled{opacity:.4;cursor:default}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin:18px 0}
.card{background:var(--g50);border:1px solid var(--g100);border-radius:12px;padding:16px}
.card .k{font-size:12px;color:var(--gray)}
.card .v{font-size:24px;font-weight:700;color:var(--g800);margin-top:6px;word-break:break-all}
.card .u{font-size:12px;color:var(--gray);font-weight:400}
.form-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px}
.field label{display:block;font-size:13px;color:var(--gray);margin-bottom:5px}
.field input{width:100%}
.note{font-size:12px;color:var(--gray);margin-top:14px;line-height:1.7;background:var(--g50);border-left:3px solid var(--g600);padding:10px 14px;border-radius:0 8px 8px 0}
.chart{width:100%;height:420px;border:1px solid var(--line);border-radius:12px;margin-top:8px}
h3.sec{margin:22px 0 10px;font-size:16px;color:var(--g800);border-left:4px solid var(--g600);padding-left:10px}
footer{background:var(--g800);color:#fff;padding:22px 32px;font-size:12px;text-align:center;opacity:.95}
.loading{padding:40px;text-align:center;color:var(--gray)}
@media(max-width:760px){.nav{padding:0 14px}.nav-links{gap:12px;font-size:13px}.hero{padding:26px 16px}}
</style>
</head>
<body>
<nav class="nav">
  <a class="brand" href="/"><span class="sun">☀</span><span><b>SRM 2026</b><small>Xi'an, China · {{TOOL_CN}}</small></span></a>
  <div class="nav-links">
    <a href="/">Home</a><a href="/agenda">Agenda</a><a href="/speakers">Speakers</a>
    <a class="on" href="{{SELF}}">{{TOOL_CN}}</a><a href="{{OTHER}}">{{OTHER_CN}}</a>
  </div>
</nav>
<header class="hero">
  <span class="tag">☀ Database & Software · 数据库及配套软件</span>
  <h1>{{TITLE}}</h1>
  <p>{{DESC}}</p>
  <div class="en">{{TITLE_EN}}</div>
</header>
<div class="wrap">
  <div class="tabs">
    <button class="on" data-p="p-data">数据库浏览</button>
    <button data-p="p-calc">核算计算器</button>
    <button data-p="p-ts">时序图表</button>
  </div>

  <!-- 数据浏览 -->
  <section class="panel on" id="p-data">
    <div class="bar">
      <select id="tblSel"></select>
      <input id="q" placeholder="搜索关键字…"/>
      <button class="btn ghost" id="btnQ">搜索</button>
      <span id="tblMeta" style="font-size:12px;color:var(--gray)"></span>
    </div>
    <div class="tbl-box"><table class="data" id="dataTable"></table></div>
    <div class="pager">
      <button id="prev">上一页</button><span id="pg"></span><button id="next">下一页</button>
    </div>
  </section>

  <!-- 计算器 -->
  <section class="panel" id="p-calc">
    <h3 class="sec">输入参数</h3>
    <div class="form-grid" id="calcForm"></div>
    <div class="bar" style="margin-top:18px"><button class="btn" id="btnCalc">开始核算 →</button></div>
    <div id="calcOut"><div class="loading">填写参数后点击「开始核算」</div></div>
  </section>

  <!-- 时序图表 -->
  <section class="panel" id="p-ts">
    <div class="bar">
      <select id="tsSel"></select>
      <select id="xSel"></select>
      <select id="ySel" multiple size="6" style="min-width:180px"></select>
      <button class="btn ghost" id="btnPlot">绘制</button>
    </div>
    <div class="chart" id="tsChart"></div>
    <div class="note" id="tsNote"></div>
  </section>
</div>
<footer>© 2026 SRM Conference · Xi'an Thermal Power Research Institute · {{TITLE}}</footer>
<script>
const API='http://'+location.hostname+':8002'+'{{API}}', DB='{{DB}}', API_ROOT='http://'+location.hostname+':8002';
const FIELDS={{FIELDS}};
const DEF={{DEFAULTS}};

/* tabs */
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.tabs button,.panel').forEach(x=>x.classList.remove('on'));
  b.classList.add('on');document.getElementById(b.dataset.p).classList.add('on');
});

/* ---------- 数据浏览 ---------- */
let page=1,total=0;
async function loadTables(sel,cb){
  const r=await(await fetch(`${API_ROOT}/api/${DB}/tables`)).json();
  sel.innerHTML=r.tables.map(t=>`<option value="${t.name}">${t.name}（${t.n}行）</option>`).join('');
  if(cb)cb();
}
const tblSel=document.getElementById('tblSel');
loadTables(tblSel,()=>{ if(tblSel.options[0]) loadTable(); tsInit(); });
tblSel.onchange=()=>{page=1;loadTable()};
document.getElementById('btnQ').onclick=()=>{page=1;loadTable()};
document.getElementById('q').onkeydown=e=>{if(e.key==='Enter'){page=1;loadTable()}};
document.getElementById('prev').onclick=()=>{if(page>1){page--;loadTable()}};
document.getElementById('next').onclick=()=>{if(page<Math.ceil(total/50)){page++;loadTable()}};
async function loadTable(){
  const t=tblSel.value,q=document.getElementById('q').value.trim();
  const box=document.getElementById('dataTable');
  box.innerHTML='<tr><td class="loading">加载中…</td></tr>';
  const r=await(await fetch(`${API_ROOT}/api/${DB}/table/${encodeURIComponent(t)}?page=${page}&q=${encodeURIComponent(q)}`)).json();
  total=r.total;
  document.getElementById('tblMeta').textContent=`共 ${total} 条`;
  document.getElementById('pg').textContent=`第 ${r.page} / ${Math.max(1,Math.ceil(total/r.size))} 页`;
  box.innerHTML='<tr>'+r.columns.map(c=>`<th>${c}</th>`).join('')+'</tr>'+
    r.rows.map(row=>'<tr>'+r.columns.map(c=>{let v=row[c];return `<td title="${String(v??'')}">${v===null?'—':v}</td>`}).join('')+'</tr>').join('');
}

/* ---------- 计算器 ---------- */
const fm=document.getElementById('calcForm');
fm.innerHTML=FIELDS.map(f=>`<div class="field"><label>${f[0]}${f[3]?`（${f[3]}）`:''}</label><input id="in_${f[1]}" value="${DEF[f[1]]}"/></div>`).join('');
document.getElementById('btnCalc').onclick=async()=>{
  const body={};
  FIELDS.forEach(f=>{body[f[1]]=parseFloat(document.getElementById('in_'+f[1]).value)});
  const out=document.getElementById('calcOut');
  out.innerHTML='<div class="loading">计算中…</div>';
  const r=await(await fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).json();
  renderCalc(r);
};

/* ---------- 时序 ---------- */
let chart;
function tsInit(){
  const sel=document.getElementById('tsSel');
  const tsTables=[...tblSel.options].map(o=>o.value).filter(n=>/^t\d/i.test(n));
  sel.innerHTML=tsTables.map(n=>`<option>${n}</option>`).join('');
  sel.onchange=tsCols;tsCols();
}
async function tsCols(){
  const t=document.getElementById('tsSel').value;
  const r=await(await fetch(`${API_ROOT}/api/${DB}/table/${encodeURIComponent(t)}?page=1&size=5`)).json();
  const xs=document.getElementById('xSel'),ys=document.getElementById('ySel');
  const cols=r.columns.filter(c=>c!=='id');
  xs.innerHTML=cols.map(c=>`<option>${c}</option>`).join('');
  ys.innerHTML=cols.map(c=>`<option>${c}</option>`).join('');
  if(cols.length>2){ys.options[1].selected=true;ys.options[2].selected=true;}
  else if(cols.length>1){ys.options[1].selected=true;}
}
document.getElementById('btnPlot').onclick=async()=>{
  const t=document.getElementById('tsSel').value;
  const r=await(await fetch(`${API_ROOT}/api/${DB}/table/${encodeURIComponent(t)}?page=1&size=2000`)).json();
  const lbl=c=>c.replace(/_+$/,'').replace(/_+/g,'_');
  const xc=document.getElementById('xSel').value;
  const ycs=[...document.getElementById('ySel').selectedOptions].map(o=>o.value).filter(c=>c!==xc);
  if(!ycs.length){document.getElementById('tsNote').textContent='请至少选择一个不等于X轴的Y列';return;}
  const rows=r.rows.map(row=>({x:parseFloat(row[xc]),y:ycs.map(c=>parseFloat(row[c]))}))
    .filter(d=>!isNaN(d.x)).sort((a,b)=>a.x-b.x);
  chart=chart||echarts.init(document.getElementById('tsChart'));
  chart.setOption({
    color:['#15803d','#ff6803','#1d5d90','#9ca3af','#16a34a','#cf5300','#216ba5'],
    tooltip:{trigger:'axis'},legend:{top:6},grid:{left:60,right:30,top:44,bottom:40},
    xAxis:{type:'value',name:lbl(xc),scale:true},
    yAxis:{type:'value',scale:true},
    series:ycs.map((c,i)=>({name:lbl(c),type:'line',showSymbol:false,smooth:true,
      data:rows.map(d=>[d.x,d.y[ycs.indexOf(c)]])}))
  },true);
  document.getElementById('tsNote').textContent=`表：${t} · X：${xc} · Y：${ycs.join('、')} · 共 ${rows.length} 点`;
};
window.addEventListener('resize',()=>chart&&chart.resize());
</script>
</body>
</html>
"""

CARBON_FIELDS = [
    ("装机容量", "capacity_kwp", "", "kWp"),
    ("首年等效利用小时", "hours", "", "h"),
    ("性能比 PR", "pr", "", ""),
    ("运行年限", "years", "", "年"),
    ("年衰减率", "deg", "", ""),
    ("单位装机隐含碳", "embodied_kg_per_kw", "", "kgCO₂/kW"),
    ("电网平均因子", "grid_ef", "", "kgCO₂/kWh"),
    ("区域电网 OM", "om_om", "", "tCO₂/MWh"),
    ("区域电网 BM", "om_bm", "", "tCO₂/MWh"),
    ("w_OM", "w_om", "", "CCER权重"),
    ("w_BM", "w_bm", "", "CCER权重"),
    ("站用电率", "self_use_pct", "", "%"),
]
CARBON_DEF = dict(capacity_kwp=1000, hours=1500, pr=0.82, years=25, deg=0.0055,
                  embodied_kg_per_kw=2081, grid_ef=0.5306, om_om=0.9531, om_bm=0.3095,
                  w_om=0.5, w_bm=0.5, self_use_pct=0.5)

REFL_FIELDS = [
    ("覆盖面积", "area_wan_km2", "", "万km²"),
    ("组件反照率", "alpha_pv", "", "传统0.16/HR-PV0.6/镜面0.95"),
    ("地表反照率", "alpha_ground", "", "沙漠0.4/戈壁0.25"),
    ("间隙比 GCR", "gcr", "", ""),
    ("∂αp/∂αs", "sensitivity", "", "全天空0.5"),
    ("OLR 斜率 B", "b_olr", "", "W/m²/K"),
    ("太阳常数", "s0", "", "W/m²"),
    ("组件效率", "efficiency", "", ""),
    ("年辐照量", "irradiation", "", "kWh/m²"),
    ("性能比 PR", "pr", "", ""),
    ("电网因子", "grid_ef", "", "kgCO₂/kWh"),
]
REFL_DEF = dict(area_wan_km2=100, alpha_pv=0.6, alpha_ground=0.25, gcr=0.4, sensitivity=0.5,
                b_olr=2.0, s0=1361, efficiency=0.2, irradiation=1650, pr=0.75, grid_ef=0.5306)


def py_to_js(obj):
    import json
    return json.dumps(obj, ensure_ascii=False)


CARBON_RENDER = r"""
function renderCalc(r){
  const cards=[
    ['全生命周期排放总量',r.E_total_t,'tCO₂'],['单位装机隐含碳 CEI',r.CEI_kg_per_kw,'kgCO₂/kW'],
    ['寿命发电量',r.life_gen_mwh,'MWh'],['度电碳足迹',r.cfp_g_per_kwh,'gCO₂/kWh'],
    ['电网平均口径累计减排',r.er_avg_t,'tCO₂'],['CCER口径累计减排',r.er_ccer_t,'tCO₂'],
    ['CCER组合边际 CM',r.cm_t_per_mwh,'tCO₂/MWh'],['年均减排(平均因子)',r.er_avg_annual_t,'tCO₂/年'],
  ];
  document.getElementById('calcOut').innerHTML=
   '<div class="grid">'+cards.map(c=>`<div class="card"><div class="k">${c[0]}</div><div class="v">${c[1]}<span class="u"> ${c[2]}</span></div></div>`).join('')+'</div>'+
   '<h3 class="sec">六阶段排放结构（NB/T 11905—2025）</h3><div class="chart" id="stChart"></div>'+
   `<div class="note">${r.method}<br/>${r.epbt_note}</div>`;
  echarts.init(document.getElementById('stChart')).setOption({
    color:['#15803d','#16a34a','#4ade80','#ff6803','#cf5300','#9ca3af'],
    tooltip:{trigger:'item',formatter:'{b}: {c} tCO₂ ({d}%)'},
    series:[{type:'pie',radius:['38%','66%'],itemStyle:{borderRadius:6,borderColor:'#fff',borderWidth:2},
      label:{formatter:'{b}\n{d}%'},
      data:Object.entries(r.stages_t).map(([k,v])=>({name:k,value:v}))}]});
}
"""
REFL_RENDER = r"""
function renderCalc(r){
  const cards=[
    ['电站等效反照率 α_eff',r.alpha_eff,''],['反照率变化 Δα',r.d_alpha,''],
    ['全球辐射强迫 ΔF',r.dF_global,'W/m²'],['局地辐射强迫',r.dF_local,'W/m²'],
    ['全球平衡温升 ΔT',r.dT_global_c,'℃'],['局地温升量级',r.dT_local_c,'℃'],
    ['气候反馈因子 λ',r.lambda,'K/(W/m²)'],['弛豫时间 τ',r.tau_years,'年'],
    ['年发电量',r.annual_gen_kwh.toExponential(3),'kWh'],['年碳减排量',r.annual_co2_reduction_t.toExponential(3),'tCO₂/年'],
  ];
  document.getElementById('calcOut').innerHTML=
   '<div class="grid">'+cards.map(c=>`<div class="card"><div class="k">${c[0]}</div><div class="v">${c[1]}<span class="u"> ${c[2]}</span></div></div>`).join('')+'</div>'+
   '<h3 class="sec">覆盖面积扫描（其他参数不变）</h3><div class="chart" id="swChart"></div>'+
   `<div class="note">${r.method}<br/>强迫效率：${r.forcing_efficiency_w_per_m2} W/m² per m²</div>`;
  const base=FIELDS.map(f=>[f[1],parseFloat(document.getElementById('in_'+f[1]).value)]);
  (async()=>{
    const pts=[];
    const a0=base.find(b=>b[0]==='area_wan_km2')[1];
    for(let a=Math.max(a0*0.2,5);a<=a0*3;a+=a0*0.1){
      const body={};base.forEach(([k,v])=>body[k]=v);body.area_wan_km2=Math.round(a);
      const rr=await(await fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).json();
      pts.push([Math.round(a),rr.dT_global_c,rr.annual_co2_reduction_t/1e8]);
    }
    echarts.init(document.getElementById('swChart')).setOption({
      color:['#15803d','#ff6803'],
      tooltip:{trigger:'axis'},legend:{top:6},
      grid:{left:70,right:70,top:44,bottom:46},
      xAxis:{type:'value',name:'覆盖面积(万km²)'},
      yAxis:[{type:'value',name:'ΔT (℃)',scale:true},{type:'value',name:'年减排(亿tCO₂)'}],
      series:[{name:'全球平衡温升ΔT',type:'line',smooth:true,data:pts.map(p=>[p[0],p[1]])},
              {name:'年碳减排量',type:'line',yAxisIndex:1,smooth:true,data:pts.map(p=>[p[0],p[2]])}]
    });
  })();
}
"""

pages = [
    dict(out="carbon/index.html", TOOL_CN="碳排放核算", TITLE="光伏发电碳排放核算基础数据库及配套软件",
         TITLE_EN="PV Carbon Emission Accounting Database & Software",
         DESC="基于 NB/T 11905—2025《光伏发电项目全生命周期碳排放量化方法》与生态环境部因子体系，提供全生命周期碳排放因子、电网排放因子、制造环节清单的查询浏览，六阶段排放核算与 CCER 减排量计算，以及 1990–2025 碳排放/装机/成本时序分析。",
         API="/api/carbon/calc", DB="carbon", SELF="/carbon/", OTHER="/reflection/", OTHER_CN="反射量化",
         FIELDS=CARBON_FIELDS, DEFAULTS=CARBON_DEF, RENDER=CARBON_RENDER),
    dict(out="reflection/index.html", TOOL_CN="反射量化", TITLE="光伏发电反射量化基础数据库及配套软件",
         TITLE_EN="PV Reflection Quantification Database & Software",
         DESC="基于零维能量平衡模型（0D-EBM）与反照率→辐射强迫换算链（Nemet/Bright 框架），提供下垫面与组件反照率、电站实测研究、遥感数据集的查询浏览，反照率改变的辐射强迫与温度效应计算，以及 1880–2025 温度/CO₂/海冰气候时序分析。",
         API="/api/reflection/calc", DB="reflection", SELF="/reflection/", OTHER="/carbon/", OTHER_CN="碳排放核算",
         FIELDS=REFL_FIELDS, DEFAULTS=REFL_DEF, RENDER=REFL_RENDER),
]
for p in pages:
    html = (TPL.replace("{{TITLE}}", p["TITLE"]).replace("{{TITLE_EN}}", p["TITLE_EN"])
               .replace("{{DESC}}", p["DESC"]).replace("{{TOOL_CN}}", p["TOOL_CN"])
               .replace("{{API}}", p["API"]).replace("{{DB}}", p["DB"])
               .replace("{{SELF}}", p["SELF"]).replace("{{OTHER}}", p["OTHER"])
               .replace("{{OTHER_CN}}", p["OTHER_CN"]).replace("{{FIELDS}}", py_to_js(p["FIELDS"]))
               .replace("{{DEFAULTS}}", py_to_js(p["DEFAULTS"]))
               .replace("/* ---- renderCalc ---- */", "")
               .replace("function renderCalc(r){PLACEHOLDER}", ""))
    # 注入各自的 renderCalc：模板中以占位注释方式插入
    html = html.replace("window.addEventListener('resize'", p["RENDER"] + "\nwindow.addEventListener('resize'")
    path = os.path.join(DIST, p["out"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", path, len(html))
