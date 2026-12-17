"""Render the facilitator edition locally. Requires pandoc, Playwright, Chromium and Noto CJK."""
from pathlib import Path
from html import escape
import re, os, subprocess
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
def sections(path,a=0,b=None):
    s=(ROOT/path).read_text(encoding="utf-8")
    s=re.sub(r"^# [^\n]+\n","",s)
    s=re.sub(r"^\[回[^\n]*","",s,flags=re.M)
    s=re.sub(r"\[([^\]]+)\]\((?!https?:)[^)]+\)",r"\1",s)
    return "".join(re.split(r"(?=^## )",s,flags=re.M)[a:b]).strip()

w="docs/writing.md"
pages=[
("備課方式","臨床教師備課指引","從一項工作、一則去識別案例或現有教案開始。已經確認的內容不必重填。",sections("README.md",1,4)),
("教學需求分析","界定工作的教學需求","備課前先確認學員需要完成的臨床工作、目前能做到的程度，以及本次教學可以改善的部分。",sections("docs/start.md",1)),
("教案撰寫","教學焦點與學員能力","同一項工作有多種教學價值。先確認要觀察的行為，再判斷學員需要的協助。",sections(w,2,4)),
("學習設計","學員起點、教學焦點與認知負荷","先界定學員必須親自完成的判斷，再調整資料呈現、任務難度及教學支持。",sections("docs/learning-design.md",1)),
("教案撰寫","學習目標與教學方法","先界定預期表現及達成標準，再選擇能讓學員展現該項能力的教學方法。",sections(w,4,6)),
("教案撰寫","教學活動與觀察重點","每項學習目標都應有相應的練習機會，以及教師可以直接觀察或查核的證據。",sections(w,6,8)),
("授課準備","課前引導與教學分工","依學員的訓練階段，確認工作範圍、協助方式及安全責任。",sections("docs/facilitation.md",1)),
("授課準備","課前檢核與共同備課","教師可依下表逐項核對教案，再依授課現場的條件確認分工與教材版本。",sections(w,8)+"\n\n"+sections("docs/workshop.md",1)),
("品質檢核","教案品質檢核","審查基準是教師核定的問題與目標。逐階段檢查內容，定稿前再檢視整份教案。",sections("docs/quality.md",1)),
("備課表單","教案設計表","課程名稱：＿＿＿＿＿＿＿＿＿＿＿＿　主責教師：＿＿＿＿＿＿　日期與版本：＿＿＿＿",sections("templates/plan.md",1)),
("備課表單","教師授課準備表","課程名稱：＿＿＿＿＿＿＿＿＿＿＿＿　授課教師：＿＿＿＿＿＿　日期與版本：＿＿＿＿",sections("templates/facilitator.md",1)),
("備課表單","教案品質檢核表","課程名稱：＿＿＿＿＿＿＿＿＿＿＿＿　審查教師：＿＿＿＿＿＿　日期與版本：＿＿＿＿",sections("templates/quality.md",1))
]
style="""
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;color:#142f3a;font:15px/1.63 'Noto Sans CJK TC','PingFang TC',sans-serif;-webkit-print-color-adjust:exact}
section{position:relative;width:210mm;height:296.7mm;padding:14mm 16mm 14mm;break-after:page}
section:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;color:#006059;font-weight:600;letter-spacing:.065em;font-size:12px}
header{padding-bottom:10px;border-bottom:2px solid #096157}footer{position:absolute;bottom:10mm;left:16mm;right:16mm;border-top:1px solid #9ab8ba;padding-top:8px;font-size:11px}
h1{font-size:29px;margin:16px 0 7px;line-height:1.38;letter-spacing:.015em}
.lead{color:#395b65;margin-bottom:18px;font-size:15px}
h2{font-size:1.19em;color:#055b55;margin:1em 0 .48em;line-height:1.5}
h3{font-size:1.06em;color:#70440d;margin:1em 0 .35em}
ul,ol{margin:.5em 0;padding-left:1.55em}li{margin:.26em 0}p{margin:.62em 0}
table{border-collapse:collapse;font-size:.95em;width:100%;table-layout:auto}
tr{border-bottom:1px solid #bcd1d0}th{background:#164b51;color:white;text-align:left}
tr:nth-child(even) td{background:#edf5f3}td,th{padding:.5em .62em;vertical-align:top}td:first-child{min-width:6.9em;color:#064e4a;font-weight:600}
section:first-child td:first-child{white-space:nowrap}strong{color:#824814}a{color:#075f69;text-underline-offset:3px}
.worksheet p,.worksheet li{line-height:1.8;margin:.3em 0}.worksheet td,.worksheet th{padding:.36em;overflow-wrap:anywhere}.worksheet li{display:block;margin:.48em 0}.worksheet ul{padding-left:0}.worksheet td{padding:.69em .5em}.worksheet tr:last-child td{padding-bottom:1em}.worksheet input{margin-right:6px}.worksheet td{height:3.6em}.worksheet td:not(:first-child){color:transparent}.worksheet table{table-layout:fixed}.worksheet td:first-child{min-width:0;color:transparent}.worksheet td{border-right:1px solid #bed1d0}.worksheet th:first-child{width:18%}.worksheet li{line-height:1.85} .worksheet table:first-of-type:nth-of-type(1) th:first-child{width:17%}
"""
pages[1] = (*pages[1][:3], "## 一、教學需求分析\n\n" + pages[1][3].replace("## 界定教學需求\n\n",""))
blocks=[]
for i,(label,title,lead,md) in enumerate(pages,1):
    if not md.strip(): raise ValueError("Empty section: "+title)
    if re.search(r"情境|第一組|陪寫|\bAI\b|門診|台詞|角色扮演|Debriefing|工作坊|藥師", title+label+lead+md):
        raise ValueError("Non-guide content: "+title)
    h=subprocess.run(["pandoc","-f","gfm","-t","html5","--wrap=none"],input=md,text=True,capture_output=True,check=True).stdout
    cls="worksheet" if "表單" in label else ""
    blocks.append(f'<section class="{cls}"><header><span>臨床教育</span><span>{escape(label)}</span></header><h1>{escape(title)}</h1><div class="lead">{escape(lead)}</div><article>{h}</article><footer><span>臨床教師備課指引</span><span>{i:02}　/　{len(pages)}</span></footer></section>')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None,headless=True)
    tab=b.new_page()
    tab.emulate_media(media="print")
    tab.set_content('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>臨床教師備課指引</title><style>'+style+'</style><body>'+''.join(blocks)+'</body></html>')
    tab.evaluate('document.fonts.ready')
    sizes=tab.evaluate("""()=>Array.from(document.querySelectorAll("section"),s=>{
    let el=s.querySelector('article'),f=s.querySelector('footer'),sz=18;
    do {el.style.fontSize=sz+'px'; if(el.getBoundingClientRect().bottom < f.getBoundingClientRect().top-17)break;sz-=.2}while(sz>=13);
    if(sz<13||el.scrollWidth>el.clientWidth+1)throw Error('Layout overflow: '+s.querySelector('h1').innerText);
    return [sz.toFixed(1),Math.round(f.getBoundingClientRect().top-el.getBoundingClientRect().bottom)]})""")
    print(sizes)
    tab.pdf(path=str(ROOT/'teacher-guide.pdf'),format="A4",print_background=True,prefer_css_page_size=True)
    b.close()
