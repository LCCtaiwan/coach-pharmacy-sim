"""Offline documentation checks only. Does not execute AI or assess clinical validity."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re

root = Path(__file__).resolve().parents[1]
errors = []
links = 0
for name in ("README.md", "SKILL.md", "agents/openai.yaml", "assets/icon.svg",
             "references/stage-review.md", "references/guide.md", "templates/plan.md",
             "templates/facilitator.md", "tests/scenarios.md", "tools/handout.py",
             "docs/sources.md"):
    if not (root/name).is_file():
        errors.append(f"Missing: {name}")
for name in ("examples", "archive"):
    if (root/name).exists():
        errors.append(f"Non-public workshop material: {name}")
for path in root.rglob("*.md"):
    body = path.read_text(encoding="utf-8")
    if re.search(r"(docs|drive)\.google\.com|LCCtaiwan/ai-config|/workspace/scratch/", body, re.I):
        errors.append(f"Private link/path: {path.name}")
    for link in re.findall(r"\]\(([^)]+)\)", body):
        uri = urlsplit(link)
        if uri.scheme in ("https", "http") or not uri.path:
            continue
        target = (path.parent/unquote(uri.path)).resolve()
        links += 1
        if root not in target.parents or not target.is_file():
            errors.append(f"{path.name}: broken or external path {link}")
if not (root/"SKILL.md").read_text(encoding="utf-8").startswith("---\nname: coach-pharmacy-sim\n"):
    errors.append("Unexpected skill front matter")
writing = (root/"docs/writing.md").read_text(encoding="utf-8")
steps = ["確認教學需求", "確立學習目標", "安排教學活動", "確認觀察依據"]
for name in ("README.md", "docs/authoring.md", "SKILL.md"):
    body=(root/name).read_text(encoding="utf-8")
    if not all(step in body for step in steps) or "一次只問一題" not in body:
        errors.append(f"Missing teacher-facing steps or question rule: {name}")
for name in ("docs/writing.md", "SKILL.md"):
    body=(root/name).read_text(encoding="utf-8")
    headings = re.findall(r"^(?:## |\| )([一二三四五六七八])、([^|\n]+)", body, re.M)
    if name == "SKILL.md":
        headings = [("一二三四五六七八"[int(i)-1],h) for i,h in re.findall(r"^([1-8])\. \*\*([^*]+)",body.split("## 背景檢核：",1)[-1],re.M)]
    if "".join(i for i,_ in headings) != "一二三四五六七八" or not all(term in h for term,(_,h) in zip(("需求","焦點","能力","目標","方法","活動","診斷","一致性"), headings)):
        errors.append(f"Unexpected preparation stages: {name}")
for name in ("references/learning-design.md", "docs/writing.md"):
    for label in ("核心能力", "支持能力", "先備能力", "非本次焦點"):
        if label not in (root/name).read_text(encoding="utf-8"):
            errors.append(f"Missing focus distinction: {label} in {name}")
for folder in ("templates", "docs"):
    for page in (root/folder).glob("*.md"):
        if re.search(r"^#{1,4} .*?(回饋反思|Debriefing|重練)|怎麼把一句臨床經驗|AI 陪寫示範", page.read_text(encoding="utf-8"), re.M):
            errors.append(f"Out-of-scope activity or outdated heading: {page}")
guide = ["README.md","docs/start.md","docs/writing.md","docs/facilitation.md",
         "docs/workshop.md","templates/plan.md","templates/facilitator.md","docs/quality.md","templates/quality.md","docs/learning-design.md"]
for path in guide:
    body=(root/path).read_text(encoding="utf-8")
    if path == "README.md":
        body = body.split("\n## 安裝與使用\n", 1)[0]
    if re.search(r"第一組|情境|門診|藥師|陪寫|台詞|工作坊|人工智慧|\bAI\b|Debriefing|回饋反思",body):
        errors.append(f"Unexpected material in teacher guide: {path}")
    for target in re.findall(r"\]\(([^)]+)\)",body):
        if path == "docs/learning-design.md" and urlsplit(target).scheme == "https" and urlsplit(target).hostname in {"itali.uq.edu.au","doi.org","pubmed.ncbi.nlm.nih.gov"}:
            continue
        if ((root/path).parent/target).resolve() not in [(root/x).resolve() for x in guide]:
            errors.append(f"Teacher guide links outside published set: {path} => {target}")
if (root/"README.md").read_text(encoding="utf-8").splitlines()[0] != "# 臨床教師備課指引":
    errors.append("Unexpected guide title")
review=(root/"references/quality-review.md").read_text(encoding="utf-8")
handbook=(root/"docs/quality.md").read_text(encoding="utf-8")
for term in ("正確性","聚焦性","一致性","可執行性","正向","反向","通過","建議修訂","待教師確認","必要支持"):
    if term not in review or term not in handbook:
        errors.append(f"Review terminology mismatch: {term}")
if "references/quality-review.md" not in (root/"SKILL.md").read_text(encoding="utf-8"):
    errors.append("Missing reference to review rules")
for name in ("docs/learning-design.md","references/learning-design.md"):
    body=(root/name).read_text(encoding="utf-8")
    for term in ("ZPD","獨立表現","受助表現","內在負荷","外在負荷","認知投入","標的反應","關鍵事件"):
        if term not in body:
            errors.append(f"Missing design concept: {term} in {name}")
ssad=(root/"references/ssad.md").read_text(encoding="utf-8")
for term in ("S₁ → S₂", "S₂ → A", "正向", "反向", "失效", "必要安全"):
    if term not in ssad:
        errors.append(f"Missing simulation review instruction: {term}")
if "references/ssad.md" not in (root/"SKILL.md").read_text(encoding="utf-8"):
    errors.append("Missing simulation review link")
if errors:
    raise SystemExit("\n".join(errors))
print(f"OK: {links} local references; expected files and public package boundary checked.")
