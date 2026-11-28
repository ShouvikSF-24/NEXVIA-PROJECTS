
from pathlib import Path
import csv
import json
import html

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "outputs" / "financial_dashboard"
OUTPUT_DIR = ROOT / "dashboards" / "html"
OUTPUT_FILE = OUTPUT_DIR / "financial_analytics_dashboard.html"

FILES = {
    "pl": "profit_loss.csv",
    "summary": "profit_loss_summary.csv",
    "balance": "balance_sheet.csv",
    "budget": "budget_vs_actual.csv",
    "departments": "department_variance.csv",
    "trial": "trial_balance.csv",
}


def read_csv(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing source file: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_data():
    data = {}

    for key, filename in FILES.items():
        data[key] = read_csv(filename)
        if not data[key]:
            raise ValueError(f"No records found in {filename}")

    if len(data["summary"]) != 1:
        raise ValueError("Expected exactly one P&L summary record.")

    return data


HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FinCore | Financial Analytics</title>
<style>
:root {
  --bg:#0b1120; --panel:#141e30; --panel2:#19263a;
  --border:#29374d; --text:#edf3fc; --muted:#91a1b8;
  --blue:#61a5fa; --cyan:#42d6cf; --green:#39c995;
  --red:#ff7185; --orange:#f4b65f;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
font-family:Segoe UI,Arial,sans-serif}
header{padding:26px 4%;border-bottom:1px solid var(--border);
display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
.brand{font-size:22px;font-weight:750;letter-spacing:.4px}
.brand span{color:var(--cyan)}
.sub{color:var(--muted);font-size:12px;margin-top:5px}
.header-right{color:var(--muted);font-size:12px;text-align:right}
main{max-width:1500px;margin:auto;padding:25px 4% 45px}
.section-head{display:flex;justify-content:space-between;align-items:center;
gap:12px;flex-wrap:wrap;margin:28px 0 14px}
h2{font-size:16px;margin:0}
h3{font-size:14px;margin:0 0 18px}
select{background:var(--panel2);color:var(--text);border:1px solid var(--border);
padding:10px 13px;border-radius:8px;min-width:190px}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--border);
border-radius:13px;padding:19px;min-width:0}
.kpi-label{color:var(--muted);font-size:12px}
.kpi-value{font-size:clamp(20px,2.4vw,29px);font-weight:750;margin:12px 0 7px;
letter-spacing:-.5px;overflow-wrap:anywhere}
.kpi-note{font-size:11px;color:var(--muted)}
.negative{color:var(--red)} .positive{color:var(--green)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.chart{width:100%;height:285px;overflow:hidden}
.chart svg{width:100%;height:100%;display:block}
.legend{display:flex;gap:16px;flex-wrap:wrap;color:var(--muted);
font-size:11px;margin-top:8px}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}
.table-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:12px;white-space:nowrap}
th{text-align:left;color:var(--muted);font-weight:600;padding:12px 10px;
border-bottom:1px solid var(--border)}
td{padding:12px 10px;border-bottom:1px solid #233148}
tr:last-child td{border-bottom:0}
.status{padding:5px 8px;border-radius:20px;font-size:10px;
background:#422b32;color:#ff9aaa}
.status.under{background:#173d36;color:#6ee0b5}
.footer{color:var(--muted);font-size:11px;text-align:center;padding:28px 0 0}
.note{color:var(--muted);font-size:11px;margin-top:12px;line-height:1.6}
@media(max-width:850px){.grid{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}}
@media(max-width:480px){.grid{grid-template-columns:1fr}header{padding:20px}}
</style>
</head>
<body>
<header>
 <div>
  <div class="brand">Fin<span>Core</span> <span style="color:#edf3fc">/ Financial Analytics</span></div>
  <div class="sub">FINANCIAL PERFORMANCE · BUDGET CONTROL · ACCOUNTING INSIGHTS</div>
 </div>
 <div class="header-right">DA-04 FINANCIAL ANALYTICS<br>Reporting period: April 2025 – March 2026</div>
</header>
<main>
 <div class="section-head">
  <div><h2>Financial performance overview</h2>
  <div class="sub">Executive view of organizational financial health</div></div>
  <select id="departmentFilter" aria-label="Filter department">
   <option value="all">All departments</option>
  </select>
 </div>

 <section class="grid">
  <div class="card"><div class="kpi-label">TOTAL REVENUE</div>
   <div class="kpi-value" id="revenue">—</div><div class="kpi-note">Reported revenue</div></div>
  <div class="card"><div class="kpi-label">TOTAL EXPENSES</div>
   <div class="kpi-value" id="expenses">—</div><div class="kpi-note">Reported expenses</div></div>
  <div class="card"><div class="kpi-label">NET PROFIT / LOSS</div>
   <div class="kpi-value" id="profit">—</div><div class="kpi-note">Revenue less expenses</div></div>
  <div class="card"><div class="kpi-label">NET PROFIT MARGIN</div>
   <div class="kpi-value" id="margin">—</div><div class="kpi-note">Reported net margin</div></div>
 </section>

 <section class="two">
  <div class="card"><h3>Profit and loss breakdown</h3>
   <div class="chart" id="plChart"></div>
   <div class="note">Account-level amounts from the PostgreSQL profit and loss view.</div>
  </div>
  <div class="card"><h3>Department budget variance</h3>
   <div class="chart" id="departmentChart"></div>
   <div class="legend"><span><i class="dot" style="background:#ff7185"></i>Over budget</span>
   <span><i class="dot" style="background:#39c995"></i>Under budget</span></div>
  </div>
 </section>

 <section class="two">
  <div class="card"><h3>Monthly budget vs actual expenses</h3>
   <div class="chart" id="monthlyChart"></div>
   <div class="legend"><span><i class="dot" style="background:#61a5fa"></i>Budget</span>
   <span><i class="dot" style="background:#f4b65f"></i>Actual</span></div>
  </div>
  <div class="card"><h3>Balance sheet composition</h3>
   <div class="chart" id="balanceChart"></div>
   <div class="note">Closing balances grouped by account type.</div>
  </div>
 </section>

 <section class="card" style="margin-top:14px">
  <h3>Department performance details</h3>
  <div class="table-wrap"><table><thead><tr>
   <th>Department</th><th>Budget</th><th>Actual</th><th>Variance</th>
   <th>Variance %</th><th>Over-budget months</th><th>Status</th>
  </tr></thead><tbody id="departmentTable"></tbody></table></div>
 </section>

 <section class="card" style="margin-top:14px">
  <h3>Trial balance validation</h3>
  <div class="table-wrap"><table><thead><tr>
   <th>Account code</th><th>Account name</th><th>Type</th>
   <th>Total debit</th><th>Total credit</th><th>Closing balance</th>
  </tr></thead><tbody id="trialTable"></tbody></table></div>
  <div class="note" id="trialNote"></div>
 </section>

 <div class="footer">FinCore · DA-04 Financial Analytics and Risk Reporting System · Data sourced from verified PostgreSQL reporting views</div>
</main>

<script>
const DATA = __DATA__;

const num = v => Number(v || 0);
const money = v => new Intl.NumberFormat('en-IN',{
  style:'currency',currency:'INR',maximumFractionDigits:0
}).format(v);
const shortMoney = v => {
  const a=Math.abs(v);
  if(a>=10000000)return '₹'+(v/10000000).toFixed(2)+' Cr';
  if(a>=100000)return '₹'+(v/100000).toFixed(2)+' L';
  if(a>=1000)return '₹'+(v/1000).toFixed(1)+' K';
  return money(v);
};
const esc = s => String(s ?? '').replace(/[&<>"']/g,c=>({
  '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
}[c]));
const NS='http://www.w3.org/2000/svg';
function svgStart(w=600,h=260){
 return `<svg viewBox="0 0 ${w} ${h}" role="img">`;
}
function text(x,y,t,anchor='middle'){
 return `<text x="${x}" y="${y}" fill="#91a1b8" font-size="11" text-anchor="${anchor}">${esc(t)}</text>`;
}
function drawBars(items, valueKey, labelKey, colorFn, formatter=shortMoney){
 const w=600,h=260,left=145,right=35,top=12,bottom=30;
 if(!items.length)return '<div class="note">No data available.</div>';
 const max=Math.max(1,...items.map(d=>Math.abs(num(d[valueKey]))));
 const row=(h-top-bottom)/items.length;
 let s=svgStart(w,h);
 items.forEach((d,i)=>{
  const y=top+i*row+row*.2;
  const value=num(d[valueKey]), width=Math.abs(value)/max*(w-left-right);
  const color=colorFn(d,value);
  s+=text(left-10,y+row*.42,d[labelKey],'end');
  s+=`<rect x="${left}" y="${y}" width="${Math.max(1,width)}" height="${row*.48}" rx="4" fill="${color}"/>`;
  s+=text(Math.min(w-5,left+width+7),y+row*.42,formatter(value),'start');
 });
 return s+'</svg>';
}
function renderPL(){
 const rows=DATA.pl;
 document.getElementById('plChart').innerHTML=drawBars(
  rows,'amount','account_name',
  d=>String(d.account_type).toLowerCase().includes('revenue')?'#39c995':'#61a5fa'
 );
}
function renderDepartments(){
 const filter=document.getElementById('departmentFilter').value;
 const rows=DATA.departments.filter(d=>filter==='all'||d.department_name===filter);
 document.getElementById('departmentChart').innerHTML=drawBars(
  rows,'variance_pct','department_name',
  (d,v)=>v>0?'#ff7185':'#39c995',
  v=>(v>0?'+':'')+v.toFixed(2)+'%'
 );
 const body=document.getElementById('departmentTable');
 body.innerHTML=rows.map(d=>`<tr>
  <td>${esc(d.department_name)}</td><td>${money(num(d.total_budget))}</td>
  <td>${money(num(d.total_actual))}</td>
  <td class="${num(d.total_variance)>0?'negative':'positive'}">${money(num(d.total_variance))}</td>
  <td>${num(d.variance_pct).toFixed(2)}%</td>
  <td>${esc(d.over_budget_months)}</td>
  <td><span class="status ${d.overall_status==='Under Budget'?'under':''}">${esc(d.overall_status)}</span></td>
 </tr>`).join('');
}
function renderMonthly(){
 const filter=document.getElementById('departmentFilter').value;
 const rows=DATA.budget.filter(d=>filter==='all'||d.department_name===filter);
 const grouped={};
 rows.forEach(d=>{
  const key=d.budget_month.slice(0,7);
  if(!grouped[key])grouped[key]={budget:0,actual:0};
  grouped[key].budget+=num(d.budget_amount);
  grouped[key].actual+=num(d.actual_expense);
 });
 const entries=Object.entries(grouped).sort((a,b)=>a[0].localeCompare(b[0]));
 const w=600,h=260,left=48,right=15,top=15,bottom=45;
 const max=Math.max(1,...entries.flatMap(x=>[x[1].budget,x[1].actual]));
 const groupW=(w-left-right)/Math.max(1,entries.length);
 let s=svgStart(w,h);
 entries.forEach(([month,d],i)=>{
  const x=left+i*groupW+groupW*.16,bw=Math.max(5,groupW*.27);
  const bh=d.budget/max*(h-top-bottom),ah=d.actual/max*(h-top-bottom);
  s+=`<rect x="${x}" y="${h-bottom-bh}" width="${bw}" height="${bh}" rx="2" fill="#61a5fa"/>`;
  s+=`<rect x="${x+bw+3}" y="${h-bottom-ah}" width="${bw}" height="${ah}" rx="2" fill="#f4b65f"/>`;
  s+=text(x+bw, h-17,month.slice(5));
 });
 document.getElementById('monthlyChart').innerHTML=s+'</svg>';
}
function renderBalance(){
 const grouped={};
 DATA.balance.forEach(d=>{
  const key=d.account_type||'Other';
  grouped[key]=(grouped[key]||0)+num(d.balance_amount);
 });
 const rows=Object.entries(grouped).map(([name,value])=>({name,value}));
 const colors=['#61a5fa','#39c995','#f4b65f','#b18aff'];
 const total=rows.reduce((a,b)=>a+Math.abs(b.value),0)||1;
 let s=svgStart(600,260),x=30,y=40;
 rows.forEach((d,i)=>{
  const width=Math.abs(d.value)/total*530;
  s+=`<rect x="${x}" y="45" width="${width}" height="32" fill="${colors[i%colors.length]}"/>`;
  x+=width;
 });
 rows.forEach((d,i)=>{
  s+=`<circle cx="45" cy="${115+i*32}" r="5" fill="${colors[i%colors.length]}"/>`;
  s+=text(60,119+i*32,d.name,'start');
  s+=text(565,119+i*32,money(d.value),'end');
 });
 document.getElementById('balanceChart').innerHTML=s+'</svg>';
}
function renderTrial(){
 const rows=DATA.trial;
 document.getElementById('trialTable').innerHTML=rows.map(d=>`<tr>
  <td>${esc(d.account_code)}</td><td>${esc(d.account_name)}</td>
  <td>${esc(d.account_type)}</td><td>${money(num(d.total_debit))}</td>
  <td>${money(num(d.total_credit))}</td><td>${money(num(d.closing_balance))}</td>
 </tr>`).join('');
 const debit=rows.reduce((s,d)=>s+num(d.total_debit),0);
 const credit=rows.reduce((s,d)=>s+num(d.total_credit),0);
 document.getElementById('trialNote').textContent=
  `Displayed view totals — Debit: ${money(debit)} | Credit: ${money(credit)} | Difference: ${money(debit-credit)}.`;
}
function init(){
 const summary=DATA.summary[0];
 document.getElementById('revenue').textContent=shortMoney(num(summary.total_revenue));
 document.getElementById('expenses').textContent=shortMoney(num(summary.total_expenses));
 const p=document.getElementById('profit');
 p.textContent=shortMoney(num(summary.net_profit_loss));
 p.className='kpi-value '+(num(summary.net_profit_loss)<0?'negative':'positive');
 const m=document.getElementById('margin');
 m.textContent=num(summary.net_profit_margin_pct).toFixed(2)+'%';
 m.className='kpi-value '+(num(summary.net_profit_margin_pct)<0?'negative':'positive');

 const select=document.getElementById('departmentFilter');
 [...new Set(DATA.departments.map(d=>d.department_name))].sort().forEach(name=>{
  const option=document.createElement('option');
  option.value=name;option.textContent=name;select.appendChild(option);
 });
 select.addEventListener('change',()=>{renderDepartments();renderMonthly();});
 renderPL();renderDepartments();renderMonthly();renderBalance();renderTrial();
}
init();
</script>
</body>
</html>'''


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if OUTPUT_FILE.exists():
        raise FileExistsError(
            f"Dashboard already exists; refusing to overwrite: {OUTPUT_FILE}"
        )

    data = load_data()
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    page = HTML_TEMPLATE.replace("__DATA__", payload)
    OUTPUT_FILE.write_text(page, encoding="utf-8")

    print("=" * 60)
    print("FINCORE FINANCIAL ANALYTICS DASHBOARD")
    print("=" * 60)
    print(f"Dashboard created: {OUTPUT_FILE}")
    print(f"Source datasets: {len(FILES)}")
    print(f"Total source records: {sum(len(v) for v in data.values())}")
    print(f"HTML size: {OUTPUT_FILE.stat().st_size:,} bytes")
    print("Status: SUCCESS")


if __name__ == "__main__":
    main()
