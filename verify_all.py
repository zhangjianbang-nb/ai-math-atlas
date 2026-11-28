#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify the AI Math Atlas: data integrity, citations, links, and rendered HTML."""
import json, glob, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
KB = "/Users/whu/workspace/ai_workspace/study-books-kb-20261122"
fails = []
checks = []

def check(name, cond, detail=""):
    checks.append((name, bool(cond), detail))
    if not cond:
        fails.append((name, detail))

systems = [json.load(open(os.path.join(ROOT, "data", "s%02d.json" % i), encoding="utf-8")) for i in range(1, 16)]
directions = json.load(open(os.path.join(ROOT, "data", "directions.json"), encoding="utf-8"))
matrix = json.load(open(os.path.join(ROOT, "data", "matrix.json"), encoding="utf-8"))
meta = json.load(open(os.path.join(ROOT, "data", "meta.json"), encoding="utf-8"))
intuitions = json.load(open(os.path.join(ROOT, "data", "intuitions.json"), encoding="utf-8"))
quiz = json.load(open(os.path.join(ROOT, "data", "quiz.json"), encoding="utf-8"))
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

check("15 个体系", len(systems) == 15, "got %d" % len(systems))
check("135 个知识点", len(index) == 135, "got %d" % len(index))
check("知识点 id 无重复", not dup, str(dup))
check("7 个方向", len(directions["directions"]) == 7, "got %d" % len(directions["directions"]))

# node fields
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
check("每个知识点 8 个字段完整", not field_errors, "; ".join(field_errors[:8]))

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
for d in directions["directions"]:
    for b in d["books"]:
        bid = b.get("id", "")
        if bid and bid not in kb_ids:
            book_errors.append("dir-%s:%s" % (d["id"], bid))
check("书目 id 全部存在于本机书库", not book_errors, "; ".join(book_errors[:8]))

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

# matrix
check("矩阵 17 行 × 7 列", len(matrix["rows"]) == 17 and all(len(r["v"]) == 7 for r in matrix["rows"]),
      "rows=%d" % len(matrix["rows"]))
check("矩阵取值 1–5", all(1 <= v <= 5 for r in matrix["rows"] for v in r["v"]), "")

# HTML structure
check("HTML 含全部 135 个 node id", all(('id="%s"' % nid) in html_text for nid in index), "")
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
check("汉字数 ≥ 48,000", len(zh) >= 48000, "got %d" % len(zh))

# no external dependencies except none
check("无外部 CDN 依赖", "https://" not in html_text and "http://" not in html_text, "")

# section counts in HTML
check("HTML 中 node 卡片数 = 135", html_text.count('class="node"') == 135, "got %d" % html_text.count('class="node"'))
check("HTML 中 direction 区块数 = 7", html_text.count('class="direction"') == 7, "got %d" % html_text.count('class="direction"'))
check("HTML 中 system 区块数 = 15", html_text.count('class="system"') == 15, "got %d" % html_text.count('class="system"'))

# rough HTML balance
for tag in ["section", "article", "div", "table"]:
    opens = len(re.findall(r"<%s[\s>]" % tag, html_text))
    closes = html_text.count("</%s>" % tag)
    check("标签 <%s> 开闭平衡" % tag, opens == closes, "%d/%d" % (opens, closes))

# formula rendering sanity: KaTeX errors would show in browser; here check no unescaped $$
check("公式定界符成对（全站）", html_text.count("$$") % 2 == 0, "count=%d" % html_text.count("$$"))

print("\n%-42s %s" % ("CHECK", "RESULT"))
print("-" * 62)
for name, ok, detail in checks:
    print("%-42s %s%s" % (name, "PASS" if ok else "FAIL", ("  [" + detail + "]") if detail and not ok else ""))
print("-" * 62)
print("TOTAL: %d checks, %d PASS, %d FAIL" % (len(checks), len(checks) - len(fails), len(fails)))
print("汉字数：%d；HTML %.1f KB；书目引用 %d 条" % (len(zh), len(html_text.encode())/1024,
      sum(len(n["books"]) for n in index.values()) + sum(len(d["books"]) for d in directions["directions"])))
sys.exit(1 if fails else 0)
