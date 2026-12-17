"""Render the single-page teaching framework. Python Playwright + PyMuPDF + Noto Sans CJK TC."""
from pathlib import Path
import os
import fitz
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
steps = [
    ("教學需求分析", "哪項工作表現需要改善？", "需求分析","Needs Assessment","區分實際觀察、訓練要求與待查假設。"),
    ("教學焦點確立", "這次優先練什麼？哪些不另評量？", "教學焦點","Instructional Focus","區分核心、支持、先備及非本次焦點。"),
    ("學員能力分析", "學員能自己做到哪一步？", "近側發展區","Zone of Proximal Development","比較獨立與受助表現，找出適合練習的工作。"),
    ("設定學習目標", "在什麼條件下，做到什麼程度？", "目標撰寫架構","ABCD","對象、行為、條件、達成程度。"),
    ("選擇教學方法", "需要講授、示範、實作，或互動演練？", "建構性對齊","Constructive Alignment","依預期行為選擇能讓學員練習的方法。"),
    ("規劃教學活動", "決定任務順序、教材與協助時機。", "認知負荷理論","Cognitive Load Theory","保留必要推理，減少無關的資訊切換。"),
    ("教學診斷與觀察重點", "由誰在何時觀察？依什麼判定達標？", "教學鷹架","Scaffolding","記錄所需協助，訂出減少提示的條件。"),
]
ssad = [
    ("S₁","教案規劃","Scenario","教案核心架構 CLT","依目標選學習重點（L），寫出標的反應（T），再設計關鍵事件（C）。"),
    ("S₂","情境帶領","Simulation","認知負荷理論（CLT）與擬真度","安排引導、線索與角色回應，保留學員自行判斷的機會。"),
    ("A","教學診斷","Assessment","近側發展區 ZPD","依標的反應規劃觀察，區分獨立完成、受助完成、未展現與無機會。"),
    ("D","回饋反思","Debriefing","經驗學習循環 ERCP","體驗、反思、歸納、規劃。本圖僅列理論，不展開課後設計。"),
]
style="""
@page{size:1200px 1696px;margin:0}
*{box-sizing:border-box} body{margin:0;width:1200px;background:#fff;font-family:"Noto Sans CJK TC",sans-serif;color:#102e3e;-webkit-print-color-adjust:exact}
main{height:1696px;position:relative}
header{height:209px;padding:32px 63px 25px;background:#103447;color:#fff;position:relative}
h1,h2,p{margin:0} h1{font-size:55px;letter-spacing:.5px;line-height:1.36}
header p{margin-top:13px;font-size:26px;color:#d1ede9}
header:after{content:"";position:absolute;bottom:0;left:0;width:100%;height:8px;background:linear-gradient(90deg,#32b4a2 0 74%,#efae50 74% 100%)}
.flow{padding:0 60px}
.colhead,.row{display:grid;grid-template-columns:78px 472px 1fr;align-items:center}
.colhead{height:70px;color:#456270;letter-spacing:2px;font-size:22px;font-weight:700;border-bottom:2px solid #adc7ca}
.row{position:relative;height:86px;border-bottom:1.5px solid #cadadf}
.row:last-child{border-bottom:0}
.num{z-index:1;height:50px;width:50px;background:#0e716d;border-radius:50%;display:flex;align-items:center;justify-content:center;font:bold 26px Arial;color:#fff;position:relative}
.row:not(:last-child) .num:after{content:"";position:absolute;top:54px;left:24px;width:2px;height:22px;background:#82b8b2}
.row:not(:last-child) .num:before{content:"";position:absolute;left:20px;top:67px;width:8px;height:8px;border-right:2px solid #488f89;border-bottom:2px solid #488f89;transform:rotate(45deg)}
.row h2{font-size:27px;line-height:1.25}
.row p{color:#354f5c;font-size:21px;line-height:1.28;margin-top:3px;letter-spacing:-.35px}
.theory{padding-left:27px;border-left:2px solid #dce8e9}
.theory h2{color:#096966;font-size:26px}
.theory small{margin-left:12px;font:600 18px Arial;letter-spacing:.2px;color:#42736f}
.ssad{margin:10px 60px 0;background:#edf6f3;border-radius:10px;overflow:hidden}
.band{background:#0a645f;color:white;display:flex;align-items:center;justify-content:space-between;height:73px;padding:0 26px}
.band h2{font-size:29px}.band p{font-size:21px;color:#dbf5ef}
.s{display:grid;grid-template-columns:69px 207px 1fr;align-items:center;min-height:104px;margin:0 25px;border-bottom:1.5px solid #b8d6d1}
.s:last-child{border-bottom:none;background:#f1f3f4;margin:0;padding:0 25px;color:#4a606c}
.let{font:bold 33px "Noto Sans CJK TC";color:#0c746e}
.s:last-child .let{color:#6a7c86}
.s b{font-size:25px;line-height:1.28}.s small{display:block;font:20px Arial;color:#406966;margin-top:5px}
.s p{font-size:22px;line-height:1.36;letter-spacing:-.45px;margin-top:3px}
.s .desc{padding:10px 0 10px 20px;border-left:1px solid #bfd8d3}
.s .desc b{font-size:23px}
.review{margin:28px 60px 0;padding-top:22px;border-top:3px solid #123547}
.review .num{background:#123547}.heading{display:flex;align-items:center;gap:25px}
.heading h2{font-size:31px;line-height:1.25}
.heading small{margin-left:auto;font-size:21px;letter-spacing:.5px;color:#385564}
.loop{margin:23px 0 0;display:grid;grid-template-columns:1fr 55px 1fr 55px 1fr 55px 1fr;align-items:center;text-align:center}
.node{background:#eaf0f4;border:1px solid #cbd9e2;color:#103447;padding:11px 0;border-radius:5px;font-size:25px;font-weight:700}
.link{font:36px Arial;color:#0d6f69}
footer{display:flex;gap:29px;margin-top:20px;align-items:center}
footer p{font-size:22px;letter-spacing:-.4px;line-height:1.6}
footer strong{color:#096661;margin-right:12px}
footer .rev strong{color:#9c4c10}
"""
body="""<header><h1>臨床教案撰寫與教學理論</h1><p>從學員需要完成的工作出發，讓學習目標、練習活動與評量證據彼此對應。</p></header>
<div class="flow"><div class="colhead"><span></span><span>教案撰寫步驟</span><span style="padding-left:27px">理論與設計依據</span></div>"""
for i,(name,task,concept,en,point) in enumerate(steps,1):
    body+=f'<div class="row"><div class="num">{i}</div><div><h2>{name}</h2><p>{task}</p></div><div class="theory"><h2>{concept}<small>{en}</small></h2><p>{point}</p></div></div>'
body+='</div><div class="ssad"><div class="band"><h2>選用模擬教學時：SSAD 架構</h2><p>將步驟 5–7 展開為具體的教學安排</p></div>'
for letter,name,en,concept,note in ssad:
    body+=f'<div class="s"><div class="let">{letter}</div><div><b>{name}</b><small>{en}</small></div><div class="desc"><b>{concept}</b><p>{note}</p></div></div>'
body+='''</div><div class="review"><div class="heading"><div class="num">8</div><h2>定稿前的雙向一致性檢核</h2><small>正確性　聚焦性　一致性　可執行性</small></div>
<div class="loop"><div class="node">教學問題</div><div class="link">⇄</div><div class="node">學習目標</div><div class="link">⇄</div><div class="node">練習機會</div><div class="link">⇄</div><div class="node">觀察證據</div></div>
<footer><p><strong>正向檢查</strong>每個目標都有練習與觀察機會嗎？</p><p class="rev"><strong>反向檢查</strong>每個評量項目都能回到原目標嗎？</p></footer><div style="font-size:21px;margin-top:13px;color:#456270">若教學焦點或目標改變，重新核對相關活動、資訊提供時機、觀察機會與達成標準。</div></div>'''
html='<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>臨床教案撰寫與教學理論</title><style>'+style+'</style><main>'+body+'</main></html>'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None,headless=True)
    page=browser.new_page(viewport={'width':1200,'height':1696},device_scale_factor=2)
    page.set_content(html)
    page.evaluate('document.fonts.ready')
    result=page.evaluate("""()=>[document.querySelector('footer').getBoundingClientRect().bottom, document.documentElement.scrollWidth, [...document.querySelectorAll('.row p,.desc p, footer p')].map(p=>[p.innerText.slice(0,5),p.offsetHeight])]""")
    print(result)
    assert result[0]<1670 and result[1]<=1200, "layout overflow"
    page.screenshot(path=str(root/'framework.png'))
    raw = page.pdf(prefer_css_page_size=True,print_background=True)
    browser.close()
with fitz.open(stream=raw,filetype="pdf") as src, fitz.open() as doc:
    assert len(src)==1
    sheet=doc.new_page(width=595.28,height=841.89)
    sheet.show_pdf_page(sheet.rect,src,0)
    doc.set_metadata({"title":"臨床教案撰寫與教學理論"})
    doc.save(str(root/"framework.pdf"),garbage=4,deflate=True)
