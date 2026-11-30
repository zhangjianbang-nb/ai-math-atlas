#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify the AI Math Atlas v2: math + physics + levels + innovation + papers."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
KB = "/Users/whu/workspace/ai_workspace/study-books-kb-20261122"
fails = []
checks = []

def check(name, cond, detail=""):
    checks.append((name, bool(cond), detail))
    if not cond:
        fails.append((name, detail))

def load(name):
    return json.load(open(os.path.join(ROOT, "data", name), encoding="utf-8"))

systems = [load("s%02d.json" % i) for i in range(1, 16)]
directions = load("directions.json")
matrix = load("matrix.json")
meta = load("meta.json")
intuitions = load("intuitions.json")
quiz = load("quiz.json")
physics = load("physics.json")
levels = load("levels.json")
innovation = load("innovation.json")
papers = load("papers.json")
html_text = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

# ids
index = {}
dup = []
for si, s in enumerate(systems, 1):
    for ni, n in enumerate(s["nodes"], 1):
        nid = "s%02dn%02d" % (si, ni)
        n["id"] = nid
        if nid in index:
            dup.append(nid)
        index[nid] = n

pindex = {}
pdup = []
for si, s in enumerate(physics["systems"], 1):
    for ni, n in enumerate(s["nodes"], 1):
        nid = "p%02dn%02d" % (si, ni)
        n["id"] = nid
        if nid in pindex:
            pdup.append(nid)
        pindex[nid] = n

paper_index = {p["id"]: p for p in papers["papers"]}

check("15 个数学体系", len(systems) == 15, "got %d" % len(systems))
check("135 个数学知识点", len(index) == 135, "got %d" % len(index))
check("数学知识点 id 无重复", not dup, str(dup))
check("7 个方向", len(directions["directions"]) == 7, "got %d" % len(directions["directions"]))
check("5 个物理体系", len(physics["systems"]) == 5, "got %d" % len(physics["systems"]))
check("39 个物理知识点", len(pindex) == 39, "got %d" % len(pindex))
check("物理知识点 id 无重复", not pdup, str(pdup))
check("L1–L5 五个层次", [x["id"] for x in levels["levels"]] == ["L1", "L2", "L3", "L4", "L5"], "")
check("六大数学体系", len(levels["six"]) == 6, "got %d" % len(levels["six"]))
check("方向映射 8 行", len(levels["direction_map"]) == 8, "got %d" % len(levels["direction_map"]))
check("创新 5 层", len(innovation["levels"]) == 5, "got %d" % len(innovation["levels"]))
check("问题来源 5 个", len(innovation["sources"]) == 5, "got %d" % len(innovation["sources"]))
check("创新闭环 7 步", len(innovation["loop"]) == 7, "got %d" % len(innovation["loop"]))
check("研究方向 5 个", len(innovation["directions"]) == 5, "got %d" % len(innovation["directions"]))
check("论文库 95 条", len(papers["papers"]) == 95, "got %d" % len(papers["papers"]))
check("论文 id 无重复", len(paper_index) == len(papers["papers"]), "")

# math node fields
field_errors = []
for n in index.values():
    for f in ["name", "alias", "plain", "math", "formula", "how", "use", "books"]:
        if f not in n or (isinstance(n[f], str) and not n[f].strip()) or (isinstance(n[f], list) and not n[f]):
            field_errors.append("%s.%s" % (n["id"], f))
    if n["formula"].count("$$") < 2:
        field_errors.append("%s.formula-no-delim" % n["id"])
    if n["formula"].count("$") % 2 != 0:
        field_errors.append("%s.formula-odd-dollar" % n["id"])
    if not set(n["use"]).issubset({"W", "V", "G", "M", "L", "C", "R"}):
        field_errors.append("%s.use-bad" % n["id"])
    for b in n["books"]:
        if not b.get("t") or not b.get("p"):
            field_errors.append("%s.book-empty" % n["id"])
check("数学知识点 8 个字段完整", not field_errors, "; ".join(field_errors[:8]))

# physics node fields
pfield_errors = []
for n in pindex.values():
    for f in ["name", "alias", "plain", "math", "formula", "how", "use", "books", "caveat", "link"]:
        if f not in n or (isinstance(n[f], str) and not n[f].strip()) or (isinstance(n[f], list) and not n[f]):
            pfield_errors.append("%s.%s" % (n["id"], f))
    if n["formula"].count("$$") < 2:
        pfield_errors.append("%s.formula-no-delim" % n["id"])
    if n["formula"].count("$") % 2 != 0:
        pfield_errors.append("%s.formula-odd-dollar" % n["id"])
    if not set(n["use"]).issubset({"W", "V", "G", "M", "L", "C", "R"}):
        pfield_errors.append("%s.use-bad" % n["id"])
    if n["link"] not in {"A", "B", "C"}:
        pfield_errors.append("%s.link-bad" % n["id"])
check("物理知识点 10 个字段完整", not pfield_errors, "; ".join(pfield_errors[:8]))

# physics paper refs
ppaper_errors = []
for n in pindex.values():
    for p in n.get("papers", []):
        if p["id"] not in paper_index:
            ppaper_errors.append("%s:%s" % (n["id"], p["id"]))
for d in innovation["directions"]:
    for pid in d["papers"]:
        if pid not in paper_index:
            ppaper_errors.append("dir-%s:%s" % (d["id"], pid))
check("物理/创新引用的论文全部存在", not ppaper_errors, "; ".join(ppaper_errors[:8]))

# book ids exist in KB
kb_ids = set()
titles = {}
if os.path.exists(os.path.join(KB, "books.jsonl")):
    for line in open(os.path.join(KB, "books.jsonl"), encoding="utf-8"):
        d = json.loads(line)
        kb_ids.add(d.get("id"))
        titles[d.get("id")] = d.get("title", "")
book_errors = []
for n in index.values():
    for b in n["books"]:
        bid = b.get("id", "")
        if bid and bid not in kb_ids:
            book_errors.append("%s:%s" % (n["id"], bid))
for n in pindex.values():
    for b in n["books"]:
        bid = b.get("id", "")
        if bid and bid not in kb_ids:
            book_errors.append("%s:%s" % (n["id"], bid))
for d in directions["directions"]:
    for b in d["books"]:
        bid = b.get("id", "")
        if bid and bid not in kb_ids:
            book_errors.append("dir-%s:%s" % (d["id"], bid))
if kb_ids:
    check("书目 id 全部存在于本机书库", not book_errors, "; ".join(book_errors[:8]))
else:
    check("书目 id 校验（本机无书库，已跳过）", True, "")

# direction refs
ref_errors = []
for d in directions["directions"]:
    for layer in d["stack"]:
        for nid in layer["items"]:
            if nid not in index:
                ref_errors.append("%s:%s" % (d["id"], nid))
    for k in ["essence", "tagline", "chain", "algorithms", "reading", "books", "caution"]:
        if k not in d or not d[k]:
            ref_errors.append("%s.missing-%s" % (d["id"], k))
    if len(d["stack"]) != 3:
        ref_errors.append("%s.stack-not-3" % d["id"])
check("方向引用的知识点全部存在", not ref_errors, "; ".join(ref_errors[:8]))

# meta refs
meta_ref_errors = []
for st in meta["stages"]:
    for nid in st["nodes"]:
        if nid not in index:
            meta_ref_errors.append("stage:%s" % nid)
for x in meta["intersections"]:
    for nid in x["nodes"]:
        if nid not in index:
            meta_ref_errors.append("cross:%s" % nid)
check("路线/交叉点引用的知识点全部存在", not meta_ref_errors, "; ".join(meta_ref_errors[:8]))

# levels refs
level_ref_errors = []
sys_ids = {s["id"] for s in systems}
for S in levels["six"]:
    for sid in S["atlas"]:
        if sid not in sys_ids:
            level_ref_errors.append("six:%s" % sid)
for D in levels["direction_map"]:
    for sid in D["atlas"]:
        if sid not in sys_ids:
            level_ref_errors.append("dmap:%s" % sid)
check("分层卷引用的数学体系全部存在", not level_ref_errors, "; ".join(level_ref_errors[:8]))

# matrix
check("矩阵 17 行 × 7 列", len(matrix["rows"]) == 17 and all(len(r["v"]) == 7 for r in matrix["rows"]),
      "rows=%d" % len(matrix["rows"]))
check("矩阵取值 1–5", all(1 <= v <= 5 for r in matrix["rows"] for v in r["v"]), "")

# HTML structure
check("HTML 含全部 135 个数学 node id", all(('id="%s"' % nid) in html_text for nid in index), "")
check("HTML 含全部 39 个物理 node id", all(('id="%s"' % nid) in html_text for nid in pindex), "")
check("HTML 含 5 个物理体系 id", all(('id="%s"' % s["id"]) in html_text for s in physics["systems"]), "")
check("HTML 含 4 个新视图 id", all(('id="%s"' % x) in html_text for x in
      ["physicsView", "levelsView", "innovationView", "papersView"]), "")
check("HTML 含 7 个 direction id", all(('id="dir-%s"' % d["id"]) in html_text for d in directions["directions"]), "")
check("无残留模板占位符", not re.search(r"\{\{[A-Z]+\}\}", html_text), "")
check("14 条直觉全部渲染", len(intuitions["items"]) == 14 and all(it["t"] in html_text for it in intuitions["items"]), "")
check("35 道自测题全部渲染", sum(len(g["items"]) for g in quiz["groups"]) == 35 and all(g["name"] in html_text for g in quiz["groups"]), "")
check("16 个常见误解全部渲染", len(meta["misconceptions"]) == 16 and all(m["wrong"] in html_text for m in meta["misconceptions"]), "")
check("3 条阅读路线全部渲染", len(meta["routes"]) == 3 and all(r["name"] in html_text for r in meta["routes"]), "")
check("KaTeX 本地资源存在", all(os.path.exists(os.path.join(ROOT, p)) for p in
      ["assets/katex/katex.min.css", "assets/katex/katex.min.js", "assets/katex/contrib/auto-render.min.js"]), "")

# internal links
ids = set(re.findall(r'id="([^"]+)"', html_text))
hrefs = set(re.findall(r'href="#([^"]+)"', html_text))
broken = sorted(h for h in hrefs if h not in ids)
check("内部锚点无断链", not broken, str(broken[:10]))

# Chinese char count
zh = re.findall(r'[\u4e00-\u9fff]', html_text)
check("汉字数 ≥ 70,000", len(zh) >= 70000, "got %d" % len(zh))

# no external dependencies (hyperlinks to papers are allowed)
ext_assets = re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="https?://', html_text)
check("无外部 CDN/脚本/图片依赖", not ext_assets, str(ext_assets[:3]))

# section counts in HTML
check("HTML 中 node 卡片数 = 174", len(re.findall(r'class="node(?:\s|")', html_text)) == 174,
      "got %d" % len(re.findall(r'class="node(?:\s|")', html_text)))
check("HTML 中 direction 区块数 = 7", html_text.count('class="direction"') == 7, "got %d" % html_text.count('class="direction"'))
check("HTML 中 system 区块数 = 20", len(re.findall(r'class="system(?:\s|")', html_text)) == 20,
      "got %d" % len(re.findall(r'class="system(?:\s|")', html_text)))
check("HTML 中 paper 行数 = 95", html_text.count('class="paper-row"') == 95, "got %d" % html_text.count('class="paper-row"'))
check("HTML 中创新方向卡片 = 5", html_text.count('class="dir-deep"') == 5, "got %d" % html_text.count('class="dir-deep"'))
check("HTML 中能力层卡片 = 5", html_text.count('class="level-card"') == 5, "got %d" % html_text.count('class="level-card"'))
check("导航含 12 个视图", len(re.findall(r'class="tab(?: on)?" data-view=', html_text)) == 12,
      "got %d" % len(re.findall(r'class="tab(?: on)?" data-view=', html_text)))

# rough HTML balance
for tag in ["section", "article", "div", "table"]:
    opens = len(re.findall(r"<%s[\s>]" % tag, html_text))
    closes = html_text.count("</%s>" % tag)
    check("标签 <%s> 开闭平衡" % tag, opens == closes, "%d/%d" % (opens, closes))

# formula rendering sanity
check("公式定界符成对（全站）", html_text.count("$$") % 2 == 0, "count=%d" % html_text.count("$$"))

print("\n%-42s %s" % ("CHECK", "RESULT"))
print("-" * 62)
for name, ok, detail in checks:
    print("%-42s %s%s" % (name, "PASS" if ok else "FAIL", ("  [" + detail + "]") if detail and not ok else ""))
print("-" * 62)
print("TOTAL: %d checks, %d PASS, %d FAIL" % (len(checks), len(checks) - len(fails), len(fails)))
books_n = sum(len(n["books"]) for n in index.values()) + sum(len(n["books"]) for n in pindex.values()) + sum(len(d["books"]) for d in directions["directions"])
print("汉字数：%d；HTML %.1f KB；书目引用 %d 条；论文 %d 条" % (len(zh), len(html_text.encode())/1024,
      books_n, len(papers["papers"])))
sys.exit(1 if fails else 0)
