from pathlib import Path
import csv,json,re,sys
from html import escape
import markdown

root=Path(__file__).resolve().parents[2]/'outputs/Thermite-WallLab'
names={'README.md':'start','Verified.md':'verified','Radar.md':'one-side','Research.md':'evidence'}
results=[[float(r['peak']),int(r['occupied'])] for r in csv.DictReader((root/'replay_results.csv').open()) if r['split']=='test']
parts=[]
for name,anchor in names.items():
    src=(root/name).read_text(encoding='utf8')
    x=markdown.markdown(src,extensions=['fenced_code','tables','toc','sane_lists'])
    x=x.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
    for k,sec in names.items():
        x=x.replace('href="'+k+'#','href="#').replace('href="'+k+'"','href="#'+sec+'"')
    parts.append('<article id="'+anchor+'">'+x+'</article>')
html='''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Thermite | Through-wall experiments</title>
<style>
:root{color-scheme:light;--ink:#122f38;--teal:#00675f;--line:#ccd9d8;--paper:#fafbf8}
*{box-sizing:border-box}body{font:17px/1.6 "Segoe UI",system-ui,sans-serif;margin:0;background:var(--paper);color:var(--ink)}
main,nav{width:min(940px,92%);margin:auto}nav{display:flex;align-items:center;gap:24px;flex-wrap:wrap;padding:16px 0}
nav a{text-decoration:none;color:var(--ink);font-weight:600}nav b{letter-spacing:.1em;margin-right:auto;font:700 14px Consolas,monospace}
header{position:sticky;top:0;z-index:1;background:#fafbf8f7;box-shadow:0 1px 0 var(--line);font-size:15px}
article{padding:40px 0 60px;border-bottom:2px solid var(--ink)}
article::before{font:600 14px Consolas,monospace;letter-spacing:.15em;color:var(--teal)}
#start::before{content:"01   /   BENCH GUIDE"}#one-side::before{content:"02   /   RAW RADAR"}#evidence::before{content:"03   /   EVIDENCE"}
h1,h2,h3{line-height:1.16;letter-spacing:-.028em;text-wrap:balance}h1{font-size:clamp(32px,5.1vw,58px);margin:12px 0 20px}
h2{font-size:clamp(24px,3.6vw,33px);margin:46px 0 14px}h3{margin:28px 0 10px}
a{color:var(--teal);text-underline-offset:3px}a:hover{color:#ab4a16}p,li{max-width:82ch}p{margin:0 0 18px}
li{padding:5px 0 5px 6px}li::marker{color:var(--teal);font-weight:bold}ol,ul{padding-left:22px}
code{font: .91em/1.5 Consolas,monospace;background:#e8efeb;border-radius:4px;padding:2px 4px;overflow-wrap:anywhere}
pre{background:var(--ink);color:#effcf4;border-radius:9px;overflow-x:auto;padding:16px 20px;font-size:15px}
pre code{padding:0;background:none}.scroll{overflow:auto;margin:22px 0}table{width:100%;font-size:16px;border-collapse:collapse}
th,td{text-align:left;padding:12px 14px;vertical-align:top;border-bottom:1px solid var(--line)}
th{background:#dcebe6}td{background:white}tbody tr:nth-child(even) td{background:#f0f4f0}td:first-child{min-width:140px;font-weight:600}td:last-child{min-width:135px}
[id]{scroll-margin-top:85px}.instrument{padding:22px 26px;background:#12333e;border-radius:12px;color:white;margin:22px 0 28px}
.instrument p{font-size:15px;margin:8px 0;color:#d3e6e7}.instrument b{color:#a6eada;font:600 14px Consolas,monospace;letter-spacing:.09em}
.metrics{display:flex;gap:12px 42px;flex-wrap:wrap;margin:13px 0}.metrics span{display:block;font-size:14px;color:#d3e6e7}
output{font-size:clamp(24px,4vw,36px);font-weight:600;font-variant-numeric:tabular-nums}input{width:100%;accent-color:#ffbd74;cursor:pointer}
button{cursor:pointer;background:transparent;color:#ffca90;border:1px solid #729094;padding:6px 12px;border-radius:6px;font-size:14px}
@media(max-width:660px){body{font-size:16px}table{font-size:14px}td,th{padding:10px}td:first-child{min-width:90px}nav{gap:12px;font-size:13px;padding:11px 0}nav b{display:none}.instrument{padding:16px}article{padding:28px 0}}
@media print{body{font:10pt/1.4 sans-serif}header,button,input{display:none}main{width:100%}article{break-before:page;border:none}article:first-child{break-before:avoid}table,pre{font-size:9pt}pre{white-space:pre-wrap;color:#123}h1{font-size:24pt}h2{font-size:16pt;break-after:avoid}tr,.instrument{break-inside:avoid}.instrument,.instrument *{color:#123!important}}
</style></head><body><header><nav><b>THERMITE &nbsp; / &nbsp; V4</b><a href="#start">Start here</a><a href="#one-side">One-sided radar</a><a href="#evidence">Research</a><a href="#physical-trials">Trial plan</a></nav></header><main>''' + ''.join(parts)
loss='''<section class="instrument"><b>PLANNING MODEL &nbsp; / &nbsp; SAME TARGET</b>
<div class="metrics"><div><span>One-way loss</span><output id="db"></output></div><div><span>Echo power remaining</span><output id="power"></output></div><div><span>Relative range</span><output id="range"></output></div></div>
<input id="loss" type="range" aria-label="One-way wall loss, dB" min="0" max="20" step=".1" value="6">
<p>Change one-way loss from 0 to 20 dB. Reflection from the wall itself and receiver overload are outside this estimate.</p></section>'''
peak='''<section class="instrument"><b>UWB REPLAY &nbsp; / &nbsp; 61 HELD-OUT RECORDINGS</b>
<div class="metrics"><div><span>Peak threshold</span><output id="threshold"></output></div><div><span>Occupied flagged</span><output id="hits"></output></div><div><span>Empty alerted</span><output id="alerts"></output></div></div>
<input type="range" aria-label="Exploratory peak threshold" id="peak" min="0" max="1000" step="any" value="182.893812">
<p>Explore sensitivity to the threshold. These are X4M200 recordings. Changing this slider does not update a model or alter the results below.</p>
<button id="reset">Restore development threshold</button></section>'''
html=html.replace('<p>The multipliers are',loss+'<p>The multipliers are').replace('<p><a href="replay_results.csv">',peak+'<p><a href="replay_results.csv">')
assert peak in html and loss in html
html+='''</main><script>
const data='''+json.dumps(results)+''';
const el=id=>document.getElementById(id);
function update(){
 let d=+el('loss').value, t=+el('peak').value;
 el('db').textContent=d.toFixed(1)+' dB';
 el('power').textContent=(100*10**(-d/5)).toFixed(2)+'%';
 el('range').textContent=(100*10**(-d/20)).toFixed(1)+'%';
 el('threshold').textContent=t.toFixed(1);
 el('hits').textContent=data.filter(([v,y])=>y && v>t).length+' / 49';
 el('alerts').textContent=data.filter(([v,y])=>!y && v>t).length+' / 12';
}
el('loss').oninput=el('peak').oninput=update;
el('reset').onclick=()=>{el('peak').value='182.893812';update()};update();
</script></body></html>'''
(root/'Guide.html').write_text(html,encoding='utf-8')
print(len(html),len(results))

