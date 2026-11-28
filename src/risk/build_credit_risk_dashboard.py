
from pathlib import Path
import csv
import json
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "data" / "outputs" / "credit_risk_model"
EDA_DIR = ROOT / "data" / "outputs" / "credit_risk_eda"
OUTPUT_DIR = ROOT / "dashboards" / "html"
OUTPUT_FILE = OUTPUT_DIR / "credit_risk_dashboard.html"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def read_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def load_confusion_matrix():
    path = MODEL_DIR / "confusion_matrix.csv"
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))

    # The source has a blank first-column header.
    if len(rows) < 3 or len(rows[0]) < 3:
        raise ValueError("Unexpected confusion matrix structure.")

    return {
        "tn": int(rows[1][1]),
        "fp": int(rows[1][2]),
        "fn": int(rows[2][1]),
        "tp": int(rows[2][2])
    }

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if OUTPUT_FILE.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing dashboard: {OUTPUT_FILE}"
        )

    metrics = read_json(MODEL_DIR / "model_metrics.json")
    validation = read_json(
        MODEL_DIR / "credit_risk_validation_summary.json"
    )
    risk_summary = read_csv(MODEL_DIR / "risk_category_summary.csv")
    risk_performance = read_csv(
        MODEL_DIR / "risk_category_performance.csv"
    )
    scorecard = read_csv(
        MODEL_DIR / "customer_credit_scorecard.csv"
    )
    coefficients = read_csv(
        MODEL_DIR / "model_coefficients.csv"
    )
    predictions = read_csv(
        MODEL_DIR / "test_predictions.csv"
    )
    eda = read_csv(EDA_DIR / "target_distribution.csv")
    confusion = load_confusion_matrix()

    # Aggregate score distribution.
    score_bins = Counter()
    for row in scorecard:
        score = int(float(row["Credit_Risk_Score"]))
        bucket = (score // 25) * 25
        score_bins[bucket] += 1

    score_distribution = [
        {"range": f"{b}-{b+24}", "count": count}
        for b, count in sorted(score_bins.items())
    ]

    # Prediction probability distribution.
    probability_bins = Counter()
    for row in predictions:
        p = float(row["Default_Probability"])
        bucket = min(9, int(p * 10))
        probability_bins[bucket] += 1

    probability_distribution = [
        {"range": f"{b*10}-{b*10+9}%", "count": probability_bins[b]}
        for b in range(10)
    ]

    # Calculate average absolute feature contributions.
    contribution_path = MODEL_DIR / "scorecard_feature_contributions.csv"
    feature_totals = Counter()
    feature_counts = Counter()

    with contribution_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        for row in csv.DictReader(f):
            for key, value in row.items():
                if key.endswith("_Points") and value:
                    feature = key[:-7]
                    feature_totals[feature] += abs(float(value))
                    feature_counts[feature] += 1

    feature_contributions = [
        {
            "feature": feature,
            "average_absolute_points": round(
                feature_totals[feature] / feature_counts[feature], 3
            )
        }
        for feature in feature_totals
    ]
    feature_contributions.sort(
        key=lambda x: x["average_absolute_points"],
        reverse=True
    )

    data = {
        "metrics": metrics,
        "validation": validation,
        "risk_summary": risk_summary,
        "risk_performance": risk_performance,
        "scorecard": scorecard[:100],
        "score_distribution": score_distribution,
        "probability_distribution": probability_distribution,
        "coefficients": coefficients,
        "feature_contributions": feature_contributions[:10],
        "predictions": predictions[:100],
        "confusion": confusion,
        "eda": eda
    }

    template = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FinCore | Credit Risk Intelligence</title>
<style>
:root{
--bg:#0b1120;--panel:#141e30;--panel2:#19263a;
--border:#29374d;--text:#edf3fc;--muted:#91a1b8;
--blue:#61a5fa;--green:#39c995;--red:#ff7185;
--orange:#f4b65f;--purple:#b18aff
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
font-family:Segoe UI,Arial,sans-serif}
header{padding:25px 4%;border-bottom:1px solid var(--border);
display:flex;justify-content:space-between;gap:15px;flex-wrap:wrap}
.brand{font-size:23px;font-weight:750}
.brand span{color:var(--cyan,#42d6cf)}
.sub,.muted{color:var(--muted);font-size:12px;margin-top:6px}
main{max-width:1450px;margin:auto;padding:25px 4% 45px}
.heading{display:flex;justify-content:space-between;align-items:center;
gap:12px;flex-wrap:wrap;margin:22px 0 14px}
h2{font-size:16px;margin:0}
h3{font-size:14px;margin:0 0 18px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:13px}
.card{background:var(--panel);border:1px solid var(--border);
border-radius:13px;padding:19px;min-width:0}
.klabel{font-size:11px;color:var(--muted)}
.kvalue{font-size:27px;font-weight:750;margin:12px 0 7px}
.note{font-size:11px;color:var(--muted);line-height:1.6}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}
.chart{height:260px;width:100%;overflow:hidden}
.chart svg{width:100%;height:100%}
table{width:100%;border-collapse:collapse;font-size:12px}
th{text-align:left;color:var(--muted);font-weight:600}
td,th{padding:12px 9px;border-bottom:1px solid var(--border)}
.table-wrap{overflow-x:auto}
.good{color:var(--green)}.bad{color:var(--red)}
select{background:var(--panel2);color:var(--text);
border:1px solid var(--border);padding:9px;border-radius:7px}
.legend{font-size:11px;color:var(--muted);display:flex;gap:15px;flex-wrap:wrap}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}
.matrix{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
.cell{padding:22px 10px;text-align:center;border-radius:9px}
.cell strong{font-size:25px;display:block;margin-bottom:5px}
.cell span{font-size:11px}
footer{text-align:center;color:var(--muted);font-size:11px;padding:25px}
@media(max-width:850px){.grid{grid-template-columns:repeat(2,1fr)}
.two{grid-template-columns:1fr}}
@media(max-width:480px){.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
<div>
<div class="brand">Fin<span>Core</span> / Credit Risk Intelligence</div>
<div class="sub">CREDIT SCORING · DEFAULT PREDICTION · MODEL VALIDATION</div>
</div>
<div class="sub">DA-04 FINANCIAL ANALYTICS<br>Logistic Regression Scorecard</div>
</header>
<main>
<div class="heading">
<div><h2>Credit risk overview</h2>
<div class="sub">Out-of-sample model evaluation and customer risk segmentation</div></div>
<div class="note">Test sample: 6,000 records</div>
</div>

<section class="grid">
<div class="card"><div class="klabel">MODEL ACCURACY</div>
<div class="kvalue" id="accuracy"></div><div class="note">Correct classifications</div></div>
<div class="card"><div class="klabel">ROC-AUC</div>
<div class="kvalue" id="auc"></div><div class="note">Discrimination performance</div></div>
<div class="card"><div class="klabel">DEFAULT RECALL</div>
<div class="kvalue" id="recall"></div><div class="note">Actual defaults identified</div></div>
<div class="card"><div class="klabel">DEFAULT PRECISION</div>
<div class="kvalue" id="precision"></div><div class="note">Predicted defaults that were actual defaults</div></div>
</section>

<div class="two">
<div class="card">
<h3>Confusion matrix</h3>
<div class="matrix" id="matrix"></div>
<div class="note" style="margin-top:14px">
Threshold: 0.50 · TN: true negatives · FP: false positives ·
FN: false negatives · TP: true positives
</div>
</div>
<div class="card">
<h3>Customer risk segmentation</h3>
<div class="chart" id="riskChart"></div>
<div class="legend">
<span><i class="dot" style="background:#39c995"></i>Low</span>
<span><i class="dot" style="background:#f4b65f"></i>Medium</span>
<span><i class="dot" style="background:#ff7185"></i>High</span>
</div>
</div>
</div>

<div class="two">
<div class="card">
<h3>Credit score distribution</h3>
<div class="chart" id="scoreChart"></div>
<div class="note">Customer scorecard grouped into 25-point score bands.</div>
</div>
<div class="card">
<h3>Default probability distribution</h3>
<div class="chart" id="probChart"></div>
<div class="note">Predicted probabilities across the test dataset.</div>
</div>
</div>

<div class="two">
<div class="card">
<h3>Logistic Regression coefficients</h3>
<div class="chart" id="coefficientChart"></div>
<div class="note">Coefficient direction indicates association with the model's log odds. It is not a causal explanation.</div>
</div>
<div class="card">
<h3>Average absolute scorecard contributions</h3>
<div class="chart" id="contributionChart"></div>
<div class="note">Average absolute points across customer records. This measures contribution magnitude, not direction.</div>
</div>
</div>

<div class="card" style="margin-top:14px">
<h3>Risk category performance</h3>
<div class="table-wrap"><table>
<thead><tr><th>Category</th><th>Customers</th>
<th>Average score</th><th>Actual defaults</th>
<th>Actual default rate</th><th>Predicted default rate</th>
</tr></thead><tbody id="riskTable"></tbody>
</table></div>
</div>

<div class="card" style="margin-top:14px">
<div class="heading"><h3>Customer scorecard sample</h3>
<select id="riskFilter">
<option value="all">All risk categories</option>
<option value="High">High risk</option>
<option value="Medium">Medium risk</option>
<option value="Low">Low risk</option>
</select></div>
<div class="table-wrap"><table>
<thead><tr><th>Reference</th><th>Score</th><th>Risk category</th>
<th>Default probability</th><th>Prediction</th><th>Top risk factors</th>
</tr></thead><tbody id="customerTable"></tbody></table></div>
<div class="note" style="margin-top:12px">
First 100 records shown. This is a sample from the existing test scorecard.
</div>
</div>

<div class="card" style="margin-top:14px">
<h3>Dataset default distribution</h3>
<div class="table-wrap"><table>
<thead><tr><th>Default status</th><th>Customers</th><th>Percentage</th></tr></thead>
<tbody id="edaTable"></tbody>
</table></div>
</div>

<div class="note" style="margin-top:18px">
Model: Logistic Regression · Training records: 24,000 ·
Testing records: 6,000 · Features: 23 ·
Validation status: <strong id="status"></strong>
</div>
<footer>FinCore · DA-04 Credit Risk Intelligence · Existing validated model outputs</footer>
</main>
<script>
const D=__DATA__;
const $=id=>document.getElementById(id);
const n=v=>Number(v||0);
const pct=v=>(n(v)*100).toFixed(2)+'%';
const money=v=>new Intl.NumberFormat('en-IN').format(Math.round(v));
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({
'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
}[c]));
const colors={Low:'#39c995',Medium:'#f4b65f',High:'#ff7185'};
function start(w=600,h=250){
return `<svg viewBox="0 0 ${w} ${h}">`;
}
function label(x,y,t,anchor='middle'){
return `<text x="${x}" y="${y}" fill="#91a1b8" font-size="10" text-anchor="${anchor}">${esc(t)}</text>`;
}
function bars(items,valueKey,labelKey,color,formatter=v=>money(v)){
if(!items.length)return 'No data';
let s=start(),max=Math.max(1,...items.map(x=>Math.abs(n(x[valueKey]))));
const top=10,row=225/items.length;
items.forEach((d,i)=>{
let y=top+i*row+row*.2;
let width=Math.abs(n(d[valueKey]))/max*340;
s+=label(135,y+row*.4,d[labelKey],'end');
s+=`<rect x="145" y="${y}" width="${Math.max(2,width)}" height="${row*.48}" rx="4" fill="${typeof color==='function'?color(d):color}"/>`;
s+=label(Math.min(590,152+width),y+row*.4,formatter(n(d[valueKey])),'start');
});
return s+'</svg>';
}
function init(){
const m=D.metrics,c=D.confusion;
$('accuracy').textContent=pct(m.accuracy);
$('auc').textContent=n(m.roc_auc).toFixed(3);
$('recall').textContent=pct(m.recall);
$('precision').textContent=pct(m.precision);
$('status').textContent=D.validation.pipeline_status;

$('matrix').innerHTML=[
['True Negative',c.tn,'#173d36'],
['False Positive',c.fp,'#422b32'],
['False Negative',c.fn,'#422b32'],
['True Positive',c.tp,'#173d36']
].map(x=>`<div class="cell" style="background:${x[2]}">
<strong>${money(x[1])}</strong><span>${x[0]}</span></div>`).join('');

$('riskChart').innerHTML=bars(
D.risk_summary,'Customer_Count','Risk_Category',
d=>colors[d.Risk_Category],v=>money(v)
);
$('scoreChart').innerHTML=bars(
D.score_distribution,'count','range','#61a5fa',v=>money(v)
);
$('probChart').innerHTML=bars(
D.probability_distribution,'count','range','#b18aff',v=>money(v)
);
$('coefficientChart').innerHTML=bars(
D.coefficients.slice().sort((a,b)=>Math.abs(n(b.Absolute_Coefficient))-Math.abs(n(a.Absolute_Coefficient))).slice(0,10),
'Absolute_Coefficient','Feature',
d=>n(d.Coefficient)>=0?'#39c995':'#ff7185',
v=>v.toFixed(2)
);
$('contributionChart').innerHTML=bars(
D.feature_contributions,'average_absolute_points','feature','#f4b65f',
v=>v.toFixed(2)
);

$('riskTable').innerHTML=D.risk_performance.map(d=>`<tr>
<td>${esc(d.Risk_Category)}</td><td>${money(d.Customer_Count)}</td>
<td>${n(d.Average_Credit_Score).toFixed(1)}</td>
<td>${money(d.Actual_Defaults)}</td>
<td>${n(d.Actual_Default_Rate).toFixed(2)}%</td>
<td>${n(d.Predicted_Default_Rate).toFixed(2)}%</td></tr>`).join('');

$('edaTable').innerHTML=D.eda.map(d=>`<tr>
<td>${esc(d.Default_Status)==='1'?'Default':'Non-default'}</td>
<td>${money(d.Customer_Count)}</td><td>${n(d.Percentage).toFixed(2)}%</td></tr>`).join('');

function renderCustomers(){
const filter=$('riskFilter').value;
const rows=D.scorecard.filter(d=>filter==='all'||d.Risk_Category===filter);
$('customerTable').innerHTML=rows.map(d=>`<tr>
<td>${esc(d.Customer_Reference)}</td>
<td>${money(d.Credit_Risk_Score)}</td>
<td style="color:${colors[d.Risk_Category]}">${esc(d.Risk_Category)}</td>
<td>${pct(d.Default_Probability)}</td>
<td>${n(d.Predicted_Default)===1?'Default':'Non-default'}</td>
<td>${esc(d.Top_Risk_Factors)}</td></tr>`).join('');
}
$('riskFilter').addEventListener('change',renderCustomers);
renderCustomers();
}
init();
</script>
</body>
</html>'''

    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = template.replace("__DATA__", payload)
    OUTPUT_FILE.write_text(page, encoding="utf-8")

    print("=" * 60)
    print("FINCORE CREDIT RISK INTELLIGENCE DASHBOARD")
    print("=" * 60)
    print(f"Model: {metrics['model']}")
    print(f"Test records: {len(predictions):,}")
    print(f"Scorecard records: {len(scorecard):,}")
    print(f"Features analyzed: {len(feature_contributions)}")
    print(f"Dashboard: {OUTPUT_FILE}")
    print(f"HTML size: {OUTPUT_FILE.stat().st_size:,} bytes")
    print("Status: SUCCESS")


if __name__ == "__main__":
    main()
