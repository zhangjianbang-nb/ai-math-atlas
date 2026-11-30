#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the AI Math Atlas static site from data/*.json."""
import json, glob, html, os, shutil, re

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")

DIRS = [
    ("W", "世界模型", "World Models"),
    ("V", "视频生成", "Video Generation"),
    ("G", "3D 生成", "3D Generation"),
    ("M", "多模态生成", "Multimodal Generation"),
    ("L", "LLM", "Large Language Models"),
    ("C", "Coding LLM", "Coding LLMs"),
    ("R", "强化学习", "Reinforcement Learning"),
]
DIRNAME = {k: (zh, en) for k, zh, en in DIRS}

def esc(s):
    return html.escape(str(s), quote=False)

def load():
    systems = []
    for i in range(1, 16):
        with open(os.path.join(DATA, "s%02d.json" % i), encoding="utf-8") as f:
            systems.append(json.load(f))
    directions = json.load(open(os.path.join(DATA, "directions.json"), encoding="utf-8"))
    matrix = json.load(open(os.path.join(DATA, "matrix.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(DATA, "meta.json"), encoding="utf-8"))
    intuitions = json.load(open(os.path.join(DATA, "intuitions.json"), encoding="utf-8"))
    quiz = json.load(open(os.path.join(DATA, "quiz.json"), encoding="utf-8"))
    physics = json.load(open(os.path.join(DATA, "physics.json"), encoding="utf-8"))
    levels = json.load(open(os.path.join(DATA, "levels.json"), encoding="utf-8"))
    innovation = json.load(open(os.path.join(DATA, "innovation.json"), encoding="utf-8"))
    papers = json.load(open(os.path.join(DATA, "papers.json"), encoding="utf-8"))
    index = {}
    for si, sysd in enumerate(systems, 1):
        for ni, node in enumerate(sysd["nodes"], 1):
            node["id"] = "s%02dn%02d" % (si, ni)
            node["sys"] = si
            index[node["id"]] = node
    pindex = {}
    for si, sysd in enumerate(physics["systems"], 1):
        for ni, node in enumerate(sysd["nodes"], 1):
            node["id"] = "p%02dn%02d" % (si, ni)
            node["sys"] = si
            pindex[node["id"]] = node
    paper_index = {p["id"]: p for p in papers["papers"]}
    return (systems, directions, matrix, meta, intuitions, quiz, index,
            physics, levels, innovation, papers, pindex, paper_index)

def tags(use):
    out = []
    for k in use:
        zh, en = DIRNAME[k]
        out.append('<span class="tag tag-%s" title="%s">%s</span>' % (k, esc(en), esc(zh)))
    return "".join(out)

def books(bs):
    out = []
    for b in bs:
        pid = b.get("id", "")
        if pid:
            out.append('<span class="book"><span class="bt">%s</span><span class="bp">%s</span><span class="bid">%s</span></span>'
                       % (esc(b["t"]), esc(b["p"]), esc(pid)))
        else:
            out.append('<span class="book nobook"><span class="bt">%s</span><span class="bp">%s</span></span>'
                       % (esc(b["t"]), esc(b["p"])))
    return '<div class="books"><span class="blabel">本机藏书</span>%s</div>' % "".join(out)

def node_card(node):
    text = " ".join([node["name"], node["alias"], node["plain"], node["math"], node["how"],
                     " ".join(node["use"]), " ".join(b["t"] for b in node["books"])]).lower()
    return """
<article class="node" id="%(id)s" data-text="%(text)s">
  <div class="node-top">
    <div><h3>%(name)s</h3><div class="alias">%(alias)s</div></div>
    <div class="tags">%(tags)s</div>
  </div>
  <p class="plain">%(plain)s</p>
  <div class="mathbox">
    <div class="lab">数学上</div>
    <p class="math">%(math)s</p>
    <div class="formula">%(formula)s</div>
  </div>
  <div class="usebox"><span class="lab inline">怎么用</span><p>%(how)s</p></div>
  %(books)s
</article>""" % dict(id=node["id"], text=esc(text), name=esc(node["name"]), alias=esc(node["alias"]),
                      tags=tags(node["use"]), plain=esc(node["plain"]), math=esc(node["math"]),
                      formula=esc(node["formula"]), how=esc(node["how"]), books=books(node["books"]))

LINK_LABEL = {"A": ("A · 可直接用", "link-A"), "B": ("B · 需证明对应", "link-B"), "C": ("C · 仅启发", "link-C")}

def paper_chip(pid, paper_index):
    p = paper_index.get(pid)
    if not p:
        return '<span class="paper-ref missing">%s</span>' % esc(pid)
    title = p["title"]
    short = title if len(title) <= 44 else title[:42] + "…"
    tip = "%s · %s · %s" % (title, p["authors"], p["venue"])
    if p.get("arxiv"):
        return ('<a class="paper-ref" href="https://arxiv.org/abs/%s" target="_blank" rel="noopener" title="%s">'
                '<span class="pt">%s</span><span class="py">%d</span></a>'
                % (esc(p["arxiv"]), esc(tip), esc(short), p["year"]))
    return ('<span class="paper-ref" title="%s"><span class="pt">%s</span><span class="py">%d</span></span>'
            % (esc(tip), esc(short), p["year"]))

def physics_node_card(node, paper_index):
    link_label, link_cls = LINK_LABEL.get(node.get("link", "B"), ("B · 需证明对应", "link-B"))
    text = " ".join([node["name"], node["alias"], node["plain"], node["math"], node["how"],
                     " ".join(node["use"]), " ".join(b["t"] for b in node["books"]),
                     node.get("caveat", "")]).lower()
    papers = "".join(paper_chip(p["id"], paper_index) for p in node.get("papers", []))
    papers_html = ('<div class="papers-row"><span class="plabel">论文证据</span>%s</div>' % papers) if papers else ""
    return """
<article class="node phys-node" id="%(id)s" data-text="%(text)s">
  <div class="node-top">
    <div><h3>%(name)s</h3><div class="alias">%(alias)s</div></div>
    <div class="tags">%(tags)s<span class="link-badge %(link_cls)s" title="%(link_label)s">%(link_label)s</span></div>
  </div>
  <p class="plain">%(plain)s</p>
  <div class="mathbox">
    <div class="lab">数学上</div>
    <p class="math">%(math)s</p>
    <div class="formula">%(formula)s</div>
  </div>
  <div class="usebox"><span class="lab inline">AI 接口</span><p>%(how)s</p></div>
  <div class="caveat"><span class="clabel">迁移边界</span><p>%(caveat)s</p></div>
  %(papers)s
  %(books)s
</article>""" % dict(id=node["id"], text=esc(text), name=esc(node["name"]), alias=esc(node["alias"]),
                      tags=tags(node["use"]), link_cls=link_cls, link_label=esc(link_label),
                      plain=esc(node["plain"]), math=esc(node["math"]), formula=esc(node["formula"]),
                      how=esc(node["how"]), caveat=esc(node.get("caveat", "")),
                      papers=papers_html, books=books(node["books"]))

def physics_section(si, sysd, paper_index):
    nodes = "".join(physics_node_card(n, paper_index) for n in sysd["nodes"])
    return """
<section class="system phys-system" id="%(id)s">
  <div class="sys-head">
    <div class="sys-num">%(num)s</div>
    <div class="sys-title"><h2>%(title)s</h2><p class="sub">%(sub)s</p></div>
    <div class="sys-count">%(count)d 个知识点</div>
  </div>
  <p class="intro">%(intro)s</p>
  <div class="nodes">%(nodes)s</div>
</section>""" % dict(id=sysd["id"], num=sysd["num"], title=esc(sysd["title"]), sub=esc(sysd["subtitle"]),
                      count=len(sysd["nodes"]), intro=esc(sysd["intro"]), nodes=nodes)

def system_section(si, sysd):
    nodes = "".join(node_card(n) for n in sysd["nodes"])
    return """
<section class="system" id="%(id)s">
  <div class="sys-head">
    <div class="sys-num">%(num)s</div>
    <div class="sys-title"><h2>%(title)s</h2><p class="sub">%(sub)s</p></div>
    <div class="sys-count">%(count)d 个知识点</div>
  </div>
  <p class="intro">%(intro)s</p>
  <div class="nodes">%(nodes)s</div>
</section>""" % dict(id=sysd["id"], num=sysd["num"], title=esc(sysd["title"]), sub=esc(sysd["subtitle"]),
                      count=len(sysd["nodes"]), intro=esc(sysd["intro"]), nodes=nodes)

def chips(ids, index):
    out = []
    for nid in ids:
        n = index.get(nid)
        if not n:
            continue
        out.append('<a class="chip" href="#%s" data-goto="%s"><span class="cn">%s</span><span class="cs">%s</span></a>'
                   % (nid, nid, esc(n["name"]), esc(n["alias"].split("、")[0])))
    return "".join(out)

def direction_section(d, index):
    stack = []
    for layer in d["stack"]:
        stack.append('<div class="layer"><div class="ll">%s</div><div class="chips">%s</div></div>'
                     % (esc(layer["layer"]), chips(layer["items"], index)))
    chain = []
    for i, c in enumerate(d["chain"], 1):
        chain.append('<div class="chain-item"><div class="cnum">%02d</div><div class="cbody"><div class="cformula">%s</div><p>%s</p></div></div>'
                     % (i, esc(c["f"]), esc(c["c"])))
    algos = []
    for a in d["algorithms"]:
        algos.append('<div class="algo"><div class="an">%s</div><div class="am">%s</div></div>'
                     % (esc(a["name"]), esc(a["math"])))
    reading = "".join("<li>%s</li>" % esc(r) for r in d["reading"])
    return """
<section class="direction" id="dir-%(id)s">
  <div class="dir-head">
    <div class="dir-letter">%(id)s</div>
    <div><div class="dir-en">%(en)s</div><h2>%(name)s</h2><p class="tagline">%(tagline)s</p></div>
  </div>
  <p class="essence">%(essence)s</p>
  <div class="block-title">数学栈 · 三层</div>
  <div class="stack">%(stack)s</div>
  <div class="block-title">公式链 · 从定义到算法</div>
  <div class="chain">%(chain)s</div>
  <div class="two-col">
    <div><div class="block-title">典型算法 ↔ 数学</div><div class="algos">%(algos)s</div></div>
    <div><div class="block-title">阅读顺序</div><ol class="reading">%(reading)s</ol>%(books)s</div>
  </div>
  <div class="caution"><span class="clabel">最容易踩的坑</span><p>%(caution)s</p></div>
</section>""" % dict(id=d["id"], en=esc(d["en"]), name=esc(d["name"]), tagline=esc(d["tagline"]),
                      essence=esc(d["essence"]), stack="".join(stack), chain="".join(chain),
                      algos="".join(algos), reading=reading, books=books(d["books"]), caution=esc(d["caution"]))

def matrix_section(m):
    head = "".join('<th class="mh mh-%s">%s</th>' % (c["id"], esc(c["name"])) for c in m["columns"])
    rows = []
    for r in m["rows"]:
        cells = []
        for i, v in enumerate(r["v"]):
            cid = m["columns"][i]["id"]
            cells.append('<td class="mcell m%d" data-dir="%s"><span class="stars">%s</span><span class="num">%d</span></td>'
                         % (v, cid, "★" * v + "☆" * (5 - v), v))
        rows.append('<tr><th class="rowh">%s</th>%s</tr>' % (esc(r["name"]), "".join(cells)))
    return """
<section class="panel" id="matrix">
  <div class="panel-head"><div class="kicker">Priority Matrix</div><h2>17 个数学方向 × 7 个方向</h2>
  <p class="panel-sub">这张表衡量的是「研究关联度」，不是「必须实现对应算法」。同一门数学在不同方向里的角色不同：概率论是共同语言，PDE 在 LLM 里几乎不用，形式化方法在 Coding 里是核心。</p></div>
  <div class="matrix-wrap"><table class="matrix"><thead><tr><th class="corner">数学方向</th>%s</tr></thead><tbody>%s</tbody></table></div>
  <div class="legend"><span class="lg m5">★★★★★ 极高</span><span class="lg m4">★★★★ 高</span><span class="lg m3">★★★ 专项需要</span><span class="lg m2">★★ 了解</span><span class="lg m1">★ 按需</span></div>
  <p class="matrix-note">%s</p>
</section>""" % (head, "".join(rows), esc(m["note"]))

def path_section(meta):
    cards = []
    for i, st in enumerate(meta["stages"], 1):
        cards.append("""
<div class="stage"><div class="stage-no">阶段 %d</div><h3>%s</h3><p class="goal">%s</p>
<div class="row-lab">课程</div><div class="courses">%s</div><div class="row-lab">对应知识点</div><div class="chips">%s</div></div>""" % (
            i, esc(st["name"]), esc(st["goal"]),
            "".join('<span class="course">%s</span>' % esc(c) for c in st["courses"]),
            chips(st["nodes"], meta["_index"])))
    final = "".join('<li><span class="fno">%02d</span><span class="fname">%s</span><span class="fwhy">%s</span></li>'
                    % (x["n"], esc(x["name"]), esc(x["why"])) for x in meta["final15"])
    extras = "".join('<li><span class="fname">%s</span><span class="fwhy">%s</span></li>' % (esc(x["name"]), esc(x["why"])) for x in meta["extras"])
    return """
<section class="panel" id="path">
  <div class="panel-head"><div class="kicker">Learning Path</div><h2>四层学习顺序</h2>
  <p class="panel-sub">不要按学科罗列去学。先打地基，再进连续生成，再进几何信息，最后进智能决策。每一层都带着「要能做什么」的目标，而不是「要看完哪本书」。</p></div>
  <div class="stages">%s</div>
  <div class="final"><h3>如果只选 15 个最值得深入的数学方向</h3><ol class="final-list">%s</ol>
  <h4>再补五个专项</h4><ul class="extras">%s</ul></div>
</section>""" % ("".join(cards), final, extras)

def cross_section(meta):
    cards = []
    for x in meta["intersections"]:
        tags_html = "".join('<span class="tag tag-%s">%s</span>' % (k, esc(DIRNAME[k][0])) for k in x["directions"])
        cards.append("""
<div class="cross-card"><div class="cross-id">方向 %s</div><h3>%s</h3><div class="cross-formula">%s</div>
<p>%s</p><div class="tags">%s</div><div class="chips">%s</div></div>""" % (
            x["id"], esc(x["name"]), esc(x["formula"]), esc(x["plain"]), tags_html, chips(x["nodes"], meta["_index"])))
    return """
<section class="panel" id="cross">
  <div class="panel-head"><div class="kicker">Five Intersections</div><h2>最值得长期投入的五个交叉点</h2>
  <p class="panel-sub">不要只学数学，要关注数学之间的交叉。五个交叉点分别对应生成、世界模型、时空几何、多模态、智能体。</p></div>
  <div class="cross-grid">%s</div>
</section>""" % "".join(cards)

def glossary_section(meta):
    items = "".join('<div class="gloss"><dt>%s</dt><dd>%s</dd></div>' % (esc(g["t"]), esc(g["d"])) for g in meta["glossary"])
    gaps = "".join('<li><span class="gname">%s</span><span class="gnote">%s</span></li>' % (esc(g["topic"]), esc(g["note"])) for g in meta["gaps"])
    misc = "".join('<div class="misc"><div class="misc-w">✗ %s</div><div class="misc-r">%s</div></div>' % (esc(m["wrong"]), esc(m["right"])) for m in meta["misconceptions"])
    return """
<section class="panel" id="glossary">
  <div class="panel-head"><div class="kicker">Glossary &amp; Gaps</div><h2>术语小抄 · 常见误解 · 诚实的缺口</h2>
  <p class="panel-sub">每个术语一句人话。下面的「常见误解」比定义更值得看：很多错误不是算错，而是把两个不同的数学对象当成同一个。最后列出的缺口不是「没写」，而是本机书库里确实没有对应专书，需要外部经典补。</p></div>
  <dl class="gloss-grid">%s</dl>
  <div class="misc-block"><h3>十二个常见误解</h3><div class="misc-grid">%s</div></div>
  <div class="gaps"><h3>本机书库的缺口（诚实披露）</h3><ul>%s</ul></div>
</section>""" % (items, misc, gaps)

def intuitions_section(intuitions):
    items = []
    for it in intuitions["items"]:
        items.append("""
<div class="intu"><div class="intu-t">%s</div><p class="intu-a">%s</p><div class="intu-m">%s</div></div>""" % (
            esc(it["t"]), esc(it["a"]), esc(it["m"])))
    return """
<section class="panel" id="intuitions">
  <div class="panel-head"><div class="kicker">Intuition Sheet</div><h2>十四条数学直觉</h2>
  <p class="panel-sub">每个概念先给一个生活比喻，再给公式。比喻不能代替定义，但能让你在忘记公式时想起它在干什么。</p></div>
  <div class="intu-grid">%s</div>
</section>""" % "".join(items)

def quiz_section(quiz):
    groups = []
    for g in quiz["groups"]:
        items = []
        for i, it in enumerate(g["items"], 1):
            items.append("""
<div class="quiz-item"><div class="quiz-q"><span class="qno">Q%d</span>%s</div>
<details><summary>看答案</summary><p class="quiz-a">%s</p></details></div>""" % (i, esc(it["q"]), esc(it["a"])))
        groups.append("""
<div class="quiz-group"><div class="quiz-head"><span class="tag tag-%s">%s</span><h3>%s · 5 问</h3></div>%s</div>""" % (
            g["dir"], esc(DIRNAME[g["dir"]][0]), esc(g["name"]), "".join(items)))
    return """
<section class="panel" id="quiz">
  <div class="panel-head"><div class="kicker">Self Check</div><h2>35 道自测题</h2>
  <p class="panel-sub">不是考试，是检查「能不能用自己的话讲清」。先自己回答，再展开答案对照。每个方向 5 题，刚好对应它的数学栈。</p></div>
  <div class="quiz-grid">%s</div>
</section>""" % "".join(groups)

def levels_section(levels, systems):
    sys_title = {s["id"]: s["title"] for s in systems}
    def sys_chip(sid):
        return ('<a class="chip" href="#%s" data-goto="%s"><span class="cn">%s</span></a>'
                % (sid, sid, esc(sys_title.get(sid, sid))))
    lvl_cards = []
    for L in levels["levels"]:
        tools = "".join('<span class="course">%s</span>' % esc(t) for t in L["tools"])
        can = "".join("<li>%s</li>" % esc(x) for x in L["can"])
        cannot = "".join("<li>%s</li>" % esc(x) for x in L["cannot"])
        lvl_cards.append("""
<article class="level-card">
  <div class="level-top">
    <div class="level-id">%(id)s</div>
    <div class="level-name"><h3>%(name)s</h3><div class="level-en">%(en)s · %(years)s</div></div>
  </div>
  <div class="level-grid">
    <div class="lg-item"><div class="lg-lab">工作内容</div><p>%(work)s</p></div>
    <div class="lg-item"><div class="lg-lab">数学要求</div><p>%(math)s</p></div>
    <div class="lg-item"><div class="lg-lab">能独立完成</div><ul class="lg-list">%(can)s</ul></div>
    <div class="lg-item"><div class="lg-lab">还不能完成</div><ul class="lg-list lg-no">%(cannot)s</ul></div>
  </div>
  <div class="lg-tools">%(tools)s</div>
  <div class="misconception"><b>常见误区</b> %(mis)s</div>
  <div class="level-path"><b>学习路径</b> %(path)s</div>
</article>""" % dict(id=L["id"], name=esc(L["name"]), en=esc(L["en"]), years=esc(L["years"]),
                      work=esc(L["work"]), math=esc(L["math"]), can=can, cannot=cannot,
                      tools=tools, mis=esc(L["misconception"]), path=esc(L["path"])))
    six_cards = []
    for S in levels["six"]:
        atlas = "".join(sys_chip(x) for x in S["atlas"])
        six_cards.append("""
<article class="six-card">
  <div class="six-en">%(en)s</div>
  <h3>%(name)s</h3>
  <p class="six-core"><b>核心内容</b> %(core)s</p>
  <p class="six-ai"><b>AI 接口</b> %(ai)s</p>
  <p class="six-phys"><b>物理接口</b> %(phys)s</p>
  <div class="chips">%(atlas)s</div>
</article>""" % dict(en=esc(S["en"]), name=esc(S["name"]), core=esc(S["core"]),
                      ai=esc(S["ai"]), phys=esc(S["physics"]), atlas=atlas))
    dmap_rows = []
    for D in levels["direction_map"]:
        zh, en = DIRNAME.get(D["dir"], ("神经算子", "Neural Operators"))
        atlas = "".join(sys_chip(x) for x in D["atlas"])
        dmap_rows.append("""
<tr><td class="dm-dir" data-label="研究方向"><span class="dm-key dm-%(key)s">%(key)s</span><b>%(name)s</b><span class="dm-en">%(en)s</span></td>
<td data-label="最重要的数学">%(math)s</td><td data-label="值得研究的物理">%(phys)s</td><td class="dm-note" data-label="一句话判断">%(note)s</td><td data-label="地图入口"><div class="chips">%(atlas)s</div></td></tr>""" % dict(
            key=D["dir"], name=esc(D["name"]), en=esc(en), math=esc(D["math"]),
            phys=esc(D["physics"]), note=esc(D["note"]), atlas=atlas))
    route_cards = []
    for R in levels["routes"]:
        opts = []
        for o in R["options"]:
            opts.append('<div class="route-opt"><div class="ro-k">%s</div><p>%s</p></div>' % (esc(o["k"]), esc(o["v"])))
        route_cards.append("""
<article class="route-q"><h3>%(q)s</h3>%(opts)s</article>""" % dict(q=esc(R["q"]), opts="".join(opts)))
    honest = "".join("<li>%s</li>" % esc(x) for x in levels["honest"])
    return """
<section class="view levels" id="levelsView"><div class="wrap">
  <div class="panel-head">
    <div class="kicker">Capability Ladder · L1 → L5</div>
    <h2>不同层次，到底需要什么数学</h2>
    <p class="panel-sub">这一卷回答的是「谁需要多少数学」，而不是「数学越多越好」。L1/L2 靠基础数学与工程能力就能胜任；L3 起需要能推导目标函数；L4/L5 才需要研究生数学与物理工具。分层按「能独立完成什么」定义，不按学历定义。</p>
  </div>
  <div class="ladder">%s</div>

  <div class="block-title">六大数学体系：它们分别在 AI 里管什么</div>
  <div class="six-grid">%s</div>

  <div class="block-title">数学 / 物理 ↔ 研究方向：一张对照表</div>
  <div class="dmap-wrap"><table class="dmap">
    <thead><tr><th>研究方向</th><th>最重要的数学</th><th>值得研究的物理</th><th>一句话判断</th><th>地图入口</th></tr></thead>
    <tbody>%s</tbody>
  </table></div>

  <div class="block-title">路线自检：三个会改变研究路线的问题</div>
  <div class="route-q-grid">%s</div>

  <div class="honest"><h3>四条诚实的说明</h3><ul>%s</ul></div>
</div></section>""" % ("".join(lvl_cards), "".join(six_cards), "".join(dmap_rows),
                        "".join(route_cards), honest)

def innovation_section(inv, paper_index):
    lvl_cards = []
    for L in inv["levels"]:
        ex = "".join('<div class="ex"><span class="ex-name">%s</span><span class="ex-year">%s</span><p>%s</p></div>'
                     % (esc(e["name"]), esc(str(e["year"])), esc(e["why"])) for e in L["examples"])
        lvl_cards.append("""
<article class="inv-level">
  <div class="inv-level-head"><span class="inv-id">%(id)s</span><div><h3>%(name)s</h3><div class="inv-en">%(en)s</div></div></div>
  <p class="inv-what">%(what)s</p>
  <div class="ex-list">%(ex)s</div>
  <div class="inv-meta"><span><b>数学深度</b> %(depth)s</span><span><b>价值</b> %(value)s</span><span><b>风险</b> %(risk)s</span></div>
  <div class="inv-test"><b>怎么验证</b> %(test)s</div>
</article>""" % dict(id=L["id"], name=esc(L["name"]), en=esc(L["en"]), what=esc(L["what"]),
                      ex=ex, depth=esc(L["depth"]), value=esc(L["value"]), risk=esc(L["risk"]), test=esc(L["test"])))
    source_cards = []
    for S in inv["sources"]:
        source_cards.append("""
<article class="source-card">
  <div class="source-id">%(id)s</div>
  <h3>%(name)s</h3>
  <p class="src-ask">%(ask)s</p>
  <p class="src-method"><b>做法</b> %(method)s</p>
  <p class="src-example"><b>例子</b> %(example)s</p>
  <p class="src-trap"><b>陷阱</b> %(trap)s</p>
</article>""" % dict(id=S["id"], name=esc(S["name"]), ask=esc(S["ask"]), method=esc(S["method"]),
                      example=esc(S["example"]), trap=esc(S["trap"])))
    loop_steps = []
    for x in inv["loop"]:
        loop_steps.append("""
<div class="loop-step"><div class="loop-n">%(n)02d</div><h4>%(name)s</h4>
<div class="loop-row"><span>输入</span><p>%(in)s</p></div>
<div class="loop-row"><span>产出</span><p>%(out)s</p></div>
<div class="loop-kill"><b>止损</b> %(kill)s</div></div>""" % dict(n=x["n"], name=esc(x["name"]), **{
            "in": esc(x["in"]), "out": esc(x["out"]), "kill": esc(x["kill"])}))
    case_steps = []
    for s in inv["case"]["steps"]:
        formula = ('<div class="case-formula">%s</div>' % esc(s["formula"])) if s.get("formula") else ""
        case_steps.append("""
<div class="case-step"><div class="case-num">%(n)02d</div><div class="case-body">
<h4>%(name)s</h4><p>%(body)s</p>%(formula)s<div class="case-out"><b>产出</b> %(out)s</div></div></div>""" % dict(
            n=s["n"], name=esc(s["name"]), body=esc(s["body"]), formula=formula, out=esc(s["output"])))
    case_honest = "".join("<li>%s</li>" % esc(x) for x in inv["case"]["honest"])
    case_where = "".join("<li>%s</li>" % esc(x) for x in inv["case"]["where"])
    audit_rows = "".join('<tr><td data-label="审查问题">%s</td><td data-label="合格标准">%s</td><td class="audit-fail" data-label="不合格信号">%s</td></tr>' % (
        esc(a["q"]), esc(a["pass"]), esc(a["fail"])) for a in inv["audit"])
    trap_cards = "".join("""
<article class="trap-card"><h3>%(name)s</h3><p class="trap-claim">%(claim)s</p>
<p><b>自检</b> %(test)s</p><p class="trap-fix"><b>修正</b> %(fix)s</p></article>""" % dict(
        name=esc(t["name"]), claim=esc(t["claim"]), test=esc(t["test"]), fix=esc(t["fix"])) for t in inv["traps"])
    dir_cards = []
    for D in inv["directions"]:
        sota = "".join('<span class="course">%s</span>' % esc(x) for x in D["sota"])
        maths = "".join('<span class="course">%s</span>' % esc(x) for x in D["math"])
        papers = "".join(paper_chip(p, paper_index) for p in D["papers"])
        metrics = "".join('<span class="course">%s</span>' % esc(x) for x in D["metrics"])
        dir_cards.append("""
<article class="dir-deep" id="%(id)s">
  <div class="dir-deep-head">
    <div class="dd-id">%(id)s</div>
    <div><div class="dd-priority %(pcls)s">%(priority)s</div><h3>%(name)s</h3></div>
    <div class="dd-ready">成熟度：%(readiness)s</div>
  </div>
  <p class="dd-problem"><b>核心问题</b> %(problem)s</p>
  <p class="dd-why"><b>为什么值得做</b> %(why)s</p>
  <div class="dd-block"><div class="dd-lab">当前代表工作</div><div class="courses">%(sota)s</div></div>
  <div class="dd-block"><div class="dd-lab">数学工具</div><div class="courses">%(maths)s</div></div>
  <div class="dd-block"><div class="dd-lab">论文入口</div><div class="papers-row">%(papers)s</div></div>
  <div class="dd-block"><div class="dd-lab">可攻击的机制</div><p>%(attack)s</p></div>
  <div class="dd-block"><div class="dd-lab">第一个最小实验</div><p>%(first)s</p></div>
  <div class="dd-block"><div class="dd-lab">评测</div><div class="courses">%(metrics)s</div></div>
  <div class="dd-falsify"><b>可证伪预测</b> %(falsify)s</div>
  <div class="dd-risk"><b>主要风险</b> %(risk)s</div>
</article>""" % dict(id=D["id"], priority=esc(D["priority"]),
                      pcls="prio-1" if "优先" in D["priority"] else "prio-2",
                      name=esc(D["name"]), readiness=esc(D["readiness"]), problem=esc(D["problem"]),
                      why=esc(D["why"]), sota=sota, maths=maths, papers=papers, attack=esc(D["attack"]),
                      first=esc(D["first_exp"]), metrics=metrics, falsify=esc(D["falsify"]), risk=esc(D["risk"])))
    workflow_cards = "".join("""
<article class="wf-card"><h3>%(name)s</h3><p class="wf-task">%(task)s</p>
<p><b>产出</b> %(output)s</p><p class="wf-cadence">%(cadence)s</p></article>""" % dict(
        name=esc(w["name"]), task=esc(w["task"]), output=esc(w["output"]), cadence=esc(w["cadence"]))
        for w in inv["workflows"])
    cycle_items = "".join("""
<div class="cycle-item"><div class="cy-days">%(days)s</div><div class="cy-body"><h4>%(name)s</h4>
<p>%(task)s</p><p class="cy-out"><b>产出</b> %(output)s</p><p class="cy-kill"><b>止损</b> %(kill)s</p></div></div>""" % dict(
        days=esc(c["days"]), name=esc(c["name"]), task=esc(c["task"]), output=esc(c["output"]), kill=esc(c["kill"]))
        for c in inv["cycle"])
    mindset_rows = "".join('<tr><td data-label="学习型工程师">%s</td><td data-label="问题驱动型研究者">%s</td></tr>' % (esc(m["learning"]), esc(m["researching"]))
                           for m in inv["mindset"])
    counter_cards = "".join("""
<article class="counter-card"><p class="counter-claim">%(claim)s</p>
<p><b>为什么站不住</b> %(why)s</p><p class="counter-valid"><b>怎样才算成立</b> %(valid)s</p></article>""" % dict(
        claim=esc(c["claim"]), why=esc(c["why"]), valid=esc(c["valid"])) for c in inv["counterexamples"])
    openq = "".join("<li>%s</li>" % esc(q) for q in inv["open_questions"])
    closing = "".join("<p>%s</p>" % esc(p) for p in inv["closing"])
    return """
<section class="view innovation" id="innovationView"><div class="wrap">
  <div class="inv-thesis">
    <div class="kicker">How Innovation Actually Happens</div>
    <h2>创新不是学更多数学，而是用数学发现现有算法没有解决的问题</h2>
    <p>%s</p>
    <p class="inv-def">%s</p>
  </div>

  <div class="block-title">一、创新的五个层次（不是价值排序）</div>
  <div class="inv-levels">%s</div>

  <div class="block-title">二、问题从哪里来：五个入口</div>
  <div class="sources-grid">%s</div>

  <div class="block-title">三、创新闭环：七步，每一步都有止损条件</div>
  <div class="loop-flow">%s</div>

  <div class="block-title">四、案例推演：从视频漂移到稳定性机制</div>
  <div class="case-head"><h3>%s</h3><p>%s</p></div>
  <div class="case-timeline">%s</div>
  <div class="case-honest"><h3>这个案例的诚实边界</h3><ul>%s</ul></div>
  <div class="case-where"><h3>走到第 4 步还不叫新算法：还要回答五个问题</h3><ol>%s</ol></div>

  <div class="block-title">五、创新性审查：七个问题，答不上来就不要做</div>
  <div class="audit-wrap"><table class="audit"><thead><tr><th>审查问题</th><th>合格标准</th><th>不合格信号</th></tr></thead><tbody>%s</tbody></table></div>
  <div class="block-title">六、三个（加一个）最常见的陷阱</div>
  <div class="traps-grid">%s</div>

  <div class="block-title">七、五个值得探索的研究方向（问题，不是成果声明）</div>
  <div class="dir-deep-list">%s</div>

  <div class="block-title">八、研究体系：四条并行工作流 + 30 天周期</div>
  <div class="wf-grid">%s</div>
  <div class="cycle">%s</div>

  <div class="block-title">九、从学习型工程师到问题驱动型研究者</div>
  <div class="mindset-wrap"><table class="mindset"><thead><tr><th>学习型工程师</th><th>问题驱动型研究者</th></tr></thead><tbody>%s</tbody></table></div>

  <div class="block-title">十、反例：这些说法听起来很高级，但站不住</div>
  <div class="counter-grid">%s</div>

  <div class="block-title">十一、开放问题库：给 L4/L5 的十个起点</div>
  <ol class="openq">%s</ol>

  <div class="closing inv-closing"><div class="cl-title">收束：创新的复利</div>%s</div>
</div></section>""" % (esc(inv["thesis"]), esc(inv["definition"]), "".join(lvl_cards), "".join(source_cards),
                        "".join(loop_steps), esc(inv["case"]["title"]), esc(inv["case"]["subtitle"]),
                        "".join(case_steps), case_honest, case_where, audit_rows, trap_cards,
                        "".join(dir_cards), workflow_cards, cycle_items, mindset_rows,
                        counter_cards, openq, closing)

def papers_section(papers):
    rows = []
    areas = []
    for p in papers["papers"]:
        if p["area"] not in areas:
            areas.append(p["area"])
    for area in areas:
        ps = [p for p in papers["papers"] if p["area"] == area]
        body = []
        for p in ps:
            title = esc(p["title"])
            if p.get("arxiv"):
                title = '<a class="paper-title" href="https://arxiv.org/abs/%s" target="_blank" rel="noopener">%s</a>' % (esc(p["arxiv"]), title)
            else:
                title = '<span class="paper-title">%s</span>' % title
            body.append("""
<tr class="paper-row"><td class="p-year" data-label="年">%(year)d</td>
<td class="p-main" data-label="论文">%(title)s<div class="p-meta">%(authors)s · %(venue)s</div></td>
<td class="p-claim" data-label="一句话贡献">%(claim)s</td><td class="p-use" data-label="方向">%(tags)s</td><td class="p-status" data-label="核验">%(status)s</td></tr>""" % dict(
                year=p["year"], title=title, authors=esc(p["authors"]), venue=esc(p["venue"]),
                claim=esc(p["claim"]), tags=tags(p["use"]), status=esc(p["status"])))
        rows.append("""
<div class="papers-area"><h3>%s <span class="pa-count">%d 条</span></h3>
<div class="papers-wrap"><table class="papers-table"><thead><tr><th>年</th><th>论文</th><th>一句话贡献</th><th>方向</th><th>核验</th></tr></thead>
<tbody>%s</tbody></table></div></div>""" % (esc(area), len(ps), "".join(body)))
    return """
<section class="view papers" id="papersView"><div class="wrap">
  <div class="panel-head">
    <div class="kicker">Evidence Library · %d Papers</div>
    <h2>论文证据库：每个论断都尽量落到一篇可查的文献</h2>
    <p class="panel-sub">%s 这不是完整综述，而是一张「概念 → 论文」的索引：物理卷的每个知识点、创新卷的每个研究方向，都能在这里找到最近邻的文献入口。经典文献没有 arXiv 号，只给书目信息。</p>
  </div>
  %s
</div></section>""" % (len(papers["papers"]), esc(papers["note"]), "".join(rows))

def sidebar(systems, physics):
    out = ['<div class="side-block"><div class="side-title">总览</div><a class="side-link" href="#top" data-goto="top">这张地图怎么用</a></div>']
    out.append('<div class="side-block"><div class="side-title">15 个体系</div>')
    for s in systems:
        out.append('<a class="side-link sys-link" href="#%s" data-goto="%s"><span class="sn">%s</span><span class="st">%s</span></a>'
                   % (s["id"], s["id"], s["num"], esc(s["title"])))
    out.append('</div>')
    out.append('<div class="side-block"><div class="side-title">物理卷 · 5 体系</div>')
    for s in physics["systems"]:
        out.append('<a class="side-link phys-link" href="#%s" data-phys="%s"><span class="sn">%s</span><span class="st">%s</span></a>'
                   % (s["id"], s["id"], s["num"], esc(s["title"])))
    out.append('</div>')
    out.append('<div class="side-block"><div class="side-title">方法与证据</div>'
               '<a class="side-link" data-view="levels" href="#levelsView">能力分层 L1–L5</a>'
               '<a class="side-link" data-view="innovation" href="#innovationView">创新方法论</a>'
               '<a class="side-link" data-view="papers" href="#papersView">论文证据库</a></div>')
    out.append('<div class="side-block"><div class="side-title">七个方向</div>')
    for k, zh, en in DIRS:
        out.append('<a class="side-link dir-link" href="#dir-%s" data-dir="%s"><span class="dl">%s</span><span class="st">%s</span></a>'
                   % (k, k, k, esc(zh)))
    out.append('</div>')
    out.append('<div class="side-block"><div class="side-title">工具页</div>'
               '<a class="side-link" data-view="matrix" href="#matrix">优先级矩阵</a>'
               '<a class="side-link" data-view="path" href="#path">学习路线</a>'
               '<a class="side-link" data-view="cross" href="#cross">五个交叉点</a>'
               '<a class="side-link" data-view="intuitions" href="#intuitions">十四条直觉</a>'
               '<a class="side-link" data-view="quiz" href="#quiz">35 道自测</a>'
               '<a class="side-link" data-view="glossary" href="#glossary">术语与缺口</a></div>')
    return "".join(out)

CSS = r"""
:root{
  --paper:#f7f3ea; --paper2:#efe8d9; --card:#fdfbf6; --ink:#17201c; --muted:#5d6b63;
  --line:#d8cfbc; --accent:#b8452f; --teal:#1d6b62; --gold:#a8843c;
  --serif:"Songti SC","STSong","Noto Serif SC","Source Han Serif SC",serif;
  --sans:"PingFang SC","Hiragino Sans GB","Noto Sans SC",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  --mono:"SFMono-Regular","JetBrains Mono",Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);font-size:16px;line-height:1.85;-webkit-font-smoothing:antialiased}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;opacity:.5;
  background-image:linear-gradient(rgba(23,32,28,.028) 1px,transparent 1px),linear-gradient(90deg,rgba(23,32,28,.028) 1px,transparent 1px);
  background-size:30px 30px}
a{color:inherit;text-decoration:none}
::selection{background:#e7c9a8;color:#17201c}
.skip{position:absolute;left:-9999px}
.skip:focus{left:12px;top:12px;z-index:99;background:#fff;padding:8px 12px;border:1px solid var(--line)}

/* top bar */
.topbar{position:fixed;top:0;left:0;right:0;height:62px;z-index:40;display:flex;align-items:center;gap:24px;
  padding:0 22px;background:rgba(247,243,234,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.brand{font-family:var(--serif);font-weight:700;font-size:19px;letter-spacing:.02em;white-space:nowrap}
.brand em{font-style:normal;color:var(--accent)}
.tabs{display:flex;gap:2px;overflow-x:auto;scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tab{border:0;background:transparent;color:var(--muted);font-family:var(--sans);font-size:14px;
  padding:8px 12px;cursor:pointer;border-radius:4px;white-space:nowrap}
.tab:hover{background:var(--paper2);color:var(--ink)}
.tab.on{color:var(--accent);font-weight:600;box-shadow:inset 0 -2px 0 var(--accent)}
.searchbox{margin-left:auto;display:flex;align-items:center;gap:8px}
.searchbox input{width:220px;border:1px solid var(--line);background:var(--card);border-radius:4px;
  padding:7px 10px;font-family:var(--sans);font-size:13px;color:var(--ink);outline:none}
.searchbox input:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(184,69,47,.08)}
.progress{position:fixed;top:0;left:0;height:2px;background:var(--accent);z-index:50;width:0}

/* sidebar */
.sidebar{position:fixed;top:62px;bottom:0;left:0;width:272px;overflow-y:auto;padding:18px 14px 40px;
  border-right:1px solid var(--line);background:rgba(247,243,234,.72);z-index:30}
.side-block{margin-bottom:22px}
.side-title{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);
  margin:0 8px 8px;font-weight:600}
.side-link{display:flex;align-items:baseline;gap:8px;padding:6px 8px;border-radius:4px;font-size:13px;color:#39463f}
.side-link:hover{background:var(--paper2);color:var(--ink)}
.side-link.cur{background:#eaddc8;color:var(--accent);font-weight:600}
.sn{font-family:var(--mono);font-size:10.5px;color:var(--gold);width:20px;flex:none}
.dl{font-family:var(--serif);font-size:15px;color:var(--accent);width:18px;flex:none;font-weight:700}
.side-link .st{line-height:1.35}
.dir-link .st{font-size:13px}

/* main */
main{margin-left:272px;padding:62px 0 0;position:relative;z-index:1}
.wrap{max-width:1080px;margin:0 auto;padding:0 30px}
.view{display:none;scroll-margin-top:62px}
.view.on{display:block}
.hero{padding:58px 0 30px}
.kicker{font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--accent);font-weight:600}
.hero h1{font-family:var(--serif);font-size:clamp(38px,5.6vw,62px);line-height:1.12;letter-spacing:-.02em;margin:10px 0 16px;font-weight:700}
.hero h1 .thin{font-weight:400;color:#3d4a43}
.lede{font-size:17.5px;line-height:1.9;color:#3b4740;max-width:780px;margin:0 0 22px}
.stats{display:flex;flex-wrap:wrap;gap:0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:26px 0 8px}
.stat{padding:14px 26px 14px 0;margin-right:26px;border-right:1px solid var(--line)}
.stat:last-child{border-right:0}
.stat b{display:block;font-family:var(--serif);font-size:28px;line-height:1.1;color:var(--accent)}
.stat span{font-size:12px;color:var(--muted);letter-spacing:.04em}
.note{font-size:13.5px;color:var(--muted);border-left:3px solid var(--gold);padding:8px 0 8px 14px;margin:18px 0 0;max-width:860px}
.note b{color:var(--ink)}

/* mainline */
.mainline{margin:34px 0 10px}
.ml-title{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin-bottom:12px}
.ml-flow{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
.ml-card{position:relative;background:var(--card);border:1px solid var(--line);padding:16px 14px;border-radius:5px}
.ml-card:after{content:"→";position:absolute;right:-13px;top:50%;transform:translateY(-50%);color:var(--gold);font-size:16px}
.ml-card:last-child:after{display:none}
.ml-en{font-family:var(--mono);font-size:10.5px;letter-spacing:.08em;color:var(--accent)}
.ml-zh{font-family:var(--serif);font-size:22px;margin:2px 0 6px}
.ml-card p{font-size:12.5px;line-height:1.7;color:#4a564f;margin:0 0 6px}
.ml-math{font-size:11px;color:var(--muted);border-top:1px dotted var(--line);padding-top:6px}
.routes{margin:26px 0 8px}
.route-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.route{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:14px}
.route-name{font-family:var(--serif);font-size:19px;color:var(--accent)}
.route-goal{font-size:10.5px;color:var(--muted);letter-spacing:.04em;margin-bottom:4px}
.route p{font-size:12px;line-height:1.75;color:#46524b;margin:0}

/* closing */
.closing{margin:40px 0 10px;padding:24px 26px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:5px;max-width:900px}
.closing .cl-title{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--accent);margin-bottom:12px}
.closing p{font-size:13.5px;line-height:1.95;color:#3d4a43;margin:0 0 12px}
.closing p:last-child{margin-bottom:0}
.closing p b{color:var(--ink)}

/* systems */
.system{padding:44px 0 26px;border-top:1px solid var(--line);scroll-margin-top:76px}
.sys-head{display:flex;align-items:flex-start;gap:18px;margin-bottom:14px}
.sys-num{font-family:var(--serif);font-size:46px;line-height:1;color:var(--accent);opacity:.9;min-width:66px;font-weight:700}
.sys-title h2{font-family:var(--serif);font-size:30px;margin:0;letter-spacing:.01em}
.sys-title .sub{font-size:13px;color:var(--muted);margin:4px 0 0}
.sys-count{margin-left:auto;font-size:11px;color:var(--muted);border:1px solid var(--line);border-radius:20px;padding:3px 10px;white-space:nowrap}
.intro{font-size:15px;line-height:1.95;color:#3f4b44;max-width:900px;margin:0 0 22px;border-left:2px solid var(--paper2);padding-left:14px}
.nodes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.node{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:18px 18px 14px;position:relative;scroll-margin-top:84px;min-width:0;overflow-wrap:anywhere}
.node:before{content:"";position:absolute;left:0;top:0;width:3px;height:34px;background:var(--accent)}
.node-top{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}
.node h3{font-family:var(--serif);font-size:22px;margin:0 0 2px;letter-spacing:.01em;text-wrap:balance}
.alias{font-size:11.5px;color:var(--muted);line-height:1.5}
.tags{display:flex;flex-wrap:wrap;gap:4px;justify-content:flex-end;max-width:180px}
.tag{font-size:10px;letter-spacing:.02em;padding:2px 6px;border-radius:3px;border:1px solid var(--line);color:#44514a;background:#f2ecdf;white-space:nowrap}
.tag-W{border-color:#b8452f55;background:#f6e3da;color:#8f3625}
.tag-V{border-color:#1d6b6255;background:#dcece9;color:#15544c}
.tag-G{border-color:#a8843c55;background:#f2e8cd;color:#7c5f27}
.tag-M{border-color:#6b5b8f55;background:#e8e2f0;color:#514472}
.tag-L{border-color:#2f5f8f55;background:#dfe9f3;color:#244c73}
.tag-C{border-color:#6b6b4555;background:#ecebd9;color:#54543a}
.tag-R{border-color:#8f4a6b55;background:#f0e0e8;color:#733c58}
.plain{font-size:14.5px;line-height:1.9;margin:10px 0 12px;color:#26332c}
.mathbox{background:#f4efe2;border-radius:4px;padding:12px 14px 10px;margin:10px 0}
.lab{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);font-weight:600;margin-bottom:4px}
.lab.inline{display:inline-block;margin:0 8px 0 0;vertical-align:1px}
.math{font-size:13px;line-height:1.8;color:#3f4a43;margin:0 0 6px}
.formula{font-size:13px;overflow-x:auto;overflow-y:hidden;padding:4px 0 2px;color:#17201c;scrollbar-width:thin;scrollbar-color:#d8cbb4 transparent}
.formula::-webkit-scrollbar{height:4px}
.formula::-webkit-scrollbar-thumb{background:#d8cbb4;border-radius:2px}
.formula::-webkit-scrollbar-track{background:transparent}
.formula .katex{font-size:1.02em}
.usebox{font-size:13.5px;line-height:1.85;color:#34413a;margin:8px 0 10px}
.usebox p{display:inline;margin:0}
.books{border-top:1px dotted var(--line);padding-top:8px;font-size:11px;color:var(--muted);line-height:1.7}
.blabel{font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold);margin-right:6px}
.book{display:inline-flex;gap:5px;align-items:baseline;margin-right:10px;flex-wrap:wrap}
.bt{color:#3f4a43}
.bp{color:var(--accent)}
.bid{font-family:var(--mono);font-size:9.5px;color:#9a9484;border:1px solid var(--line);border-radius:2px;padding:0 3px}
.nobook .bt{color:#8a8272}

/* directions */
.direction{padding:40px 0 30px;border-top:1px solid var(--line);scroll-margin-top:76px}
.dir-head{display:flex;gap:18px;align-items:flex-start;margin-bottom:14px}
.dir-letter{font-family:var(--serif);font-size:52px;line-height:1;color:var(--accent);font-weight:700;width:58px}
.dir-en{font-family:var(--mono);font-size:11px;letter-spacing:.1em;color:var(--muted)}
.dir-head h2{font-family:var(--serif);font-size:32px;margin:2px 0 4px}
.tagline{font-size:14px;color:var(--accent);margin:0}
.essence{font-size:15px;line-height:1.95;max-width:900px;color:#35423b;margin:0 0 20px}
.block-title{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);font-weight:600;margin:22px 0 10px;border-bottom:1px solid var(--line);padding-bottom:5px}
.stack{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.layer{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:12px}
.ll{font-family:var(--serif);font-size:18px;color:var(--accent);margin-bottom:6px}
.chips{display:flex;flex-wrap:wrap;gap:5px}
.chip{display:inline-flex;flex-direction:column;gap:0;border:1px solid var(--line);background:#f6f1e5;border-radius:3px;padding:3px 7px;line-height:1.35}
.chip:hover{border-color:var(--accent);background:#f4e4d8}
.cn{font-size:11.5px;color:#2c3a32}
.cs{font-size:9px;color:#8a8272}
.chain{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.chain-item:last-child:nth-child(odd){grid-column:1/-1}
.chain-item{display:flex;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:5px;padding:12px}
.cnum{font-family:var(--mono);font-size:10px;color:var(--gold);padding-top:2px}
.cformula{font-size:12.5px;overflow-x:auto;margin-bottom:4px}
.cbody p{font-size:12px;color:var(--muted);margin:0;line-height:1.6}
.two-col{display:grid;grid-template-columns:1.15fr .85fr;gap:24px}
.algo{display:flex;gap:10px;border-bottom:1px dotted var(--line);padding:7px 0;font-size:12.5px}
.an{font-weight:600;color:#2c3a32;min-width:150px}
.am{color:var(--muted)}
.reading{margin:0 0 14px;padding-left:20px;font-size:12.5px;line-height:1.9;color:#3b4740}
.caution{margin-top:20px;background:#f7e6dd;border-left:3px solid var(--accent);padding:12px 16px;border-radius:3px}
.clabel{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:600}
.caution p{font-size:13.5px;margin:4px 0 0;line-height:1.85}

/* panels */
.panel{padding:40px 0 50px;border-top:1px solid var(--line);scroll-margin-top:76px}
.panel-head{margin-bottom:22px}
.panel-head h2{font-family:var(--serif);font-size:34px;margin:4px 0 8px}
.panel-sub{font-size:14.5px;color:#46524b;max-width:860px;line-height:1.9}
.matrix-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:5px;background:var(--card)}
.matrix{border-collapse:collapse;width:100%;font-size:12px}
.matrix th,.matrix td{border-bottom:1px solid #e4dccb;border-right:1px solid #e4dccb;padding:0}
.matrix thead th{position:sticky;top:0;background:#efe7d6;z-index:2;padding:9px 6px;font-weight:600;font-size:11px;white-space:nowrap;min-width:66px}
.mh-W{color:#8f3625}.mh-V{color:#15544c}.mh-G{color:#7c5f27}.mh-M{color:#514472}.mh-L{color:#244c73}.mh-C{color:#54543a}.mh-R{color:#733c58}
.corner{position:sticky;left:0;background:#efe7d6;z-index:3;text-align:left;padding-left:12px!important;min-width:120px;font-size:11px}
.rowh{position:sticky;left:0;background:#faf6ec;z-index:1;text-align:left;padding-left:12px!important;font-weight:500;font-size:12px;white-space:nowrap;min-width:120px}
.mcell{text-align:center;height:34px;position:relative;cursor:default;transition:filter .15s}
.mcell:hover{filter:brightness(.94)}
.mcell .stars{display:block;font-size:9px;letter-spacing:1px;line-height:1}
.mcell .num{display:none}
.m5{background:#b8452f;color:#fff}
.m4{background:#d98565;color:#3a1b12}
.m3{background:#e8c98a;color:#4a3a1c}
.m2{background:#e2dbc9;color:#5b5443}
.m1{background:#efebe0;color:#8d8675}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.lg{font-size:10.5px;padding:3px 8px;border-radius:3px}
.matrix-note{font-size:12px;color:var(--muted);max-width:820px;line-height:1.8}

.stages{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.stage{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:18px}
.stage-no{font-family:var(--mono);font-size:10px;letter-spacing:.12em;color:var(--gold)}
.stage h3{font-family:var(--serif);font-size:24px;margin:4px 0 6px}
.goal{font-size:13px;color:#46524b;line-height:1.8;margin:0 0 10px}
.courses{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:10px}
.row-lab{font-size:10px;letter-spacing:.14em;color:var(--muted);margin:12px 0 6px}
.course{font-size:10.5px;border:1px solid var(--line);border-radius:3px;padding:2px 7px;background:#f2ecdf;color:#44514a}
.final{margin-top:30px;border-top:1px solid var(--line);padding-top:18px}
.final h3,.gaps h3{font-family:var(--serif);font-size:24px;margin:0 0 12px}
.final-list{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:6px 24px}
.final-list li{display:flex;gap:10px;align-items:baseline;border-bottom:1px dotted var(--line);padding:6px 0;font-size:12.5px}
.fno{font-family:var(--mono);font-size:10px;color:var(--accent);width:22px;flex:none}
.fname{font-weight:600;min-width:150px}
.fwhy{color:var(--muted)}
.extras{margin:8px 0 0;padding-left:18px;font-size:12.5px;color:#46524b;line-height:1.9}
.extras .fname{margin-right:8px}

.cross-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.cross-card{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:18px}
.cross-id{font-family:var(--mono);font-size:10px;letter-spacing:.12em;color:var(--gold)}
.cross-card h3{font-family:var(--serif);font-size:22px;margin:3px 0 6px}
.cross-formula{font-size:12px;color:var(--accent);border-left:2px solid var(--accent);padding-left:8px;margin:0 0 8px;font-family:var(--mono)}
.cross-card p{font-size:12.5px;line-height:1.8;color:#46524b;margin:0 0 10px}

.gloss-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:0 22px;margin:0}
.gloss{border-bottom:1px dotted var(--line);padding:8px 0}
.gloss dt{font-family:var(--serif);font-size:17px;color:var(--accent)}
.gloss dd{font-size:12px;color:#46524b;margin:0;line-height:1.75}
.misc-block{margin-top:28px;border-top:1px solid var(--line);padding-top:16px}
.misc-block h3{font-family:var(--serif);font-size:24px;margin:0 0 12px}
.misc-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.misc{background:#f7efe6;border-left:3px solid var(--accent);border-radius:3px;padding:10px 12px}
.misc-w{font-size:12px;color:var(--accent);font-weight:600;margin-bottom:3px}
.misc-r{font-size:12px;color:#46524b;line-height:1.75}
.gaps{margin-top:28px;border-top:1px solid var(--line);padding-top:16px}
.gaps ul{list-style:none;padding:0;margin:0}
.gaps li{display:flex;gap:12px;font-size:12.5px;padding:5px 0;border-bottom:1px dotted var(--line)}
.gname{font-weight:600;min-width:170px}
.gnote{color:var(--muted)}

.intu-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.intu{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:16px}
.intu-t{font-family:var(--serif);font-size:22px;color:var(--accent);margin-bottom:4px}
.intu-a{font-size:13.5px;line-height:1.85;color:#3b4740;margin:0 0 8px}
.intu-m{font-size:12px;overflow-x:auto;border-top:1px dotted var(--line);padding-top:6px;color:#4a564f}
.quiz-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.quiz-group{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:16px}
.quiz-head{display:flex;align-items:center;gap:8px;margin-bottom:10px}
.quiz-head h3{font-family:var(--serif);font-size:20px;margin:0}
.quiz-item{border-bottom:1px dotted var(--line);padding:8px 0}
.quiz-q{font-size:13px;line-height:1.8;color:#2c3a32}
.qno{font-family:var(--mono);font-size:10px;color:var(--gold);margin-right:7px}
.quiz-item details{margin-top:4px}
.quiz-item summary{font-size:11px;color:var(--accent);cursor:pointer;letter-spacing:.04em}
.quiz-a{font-size:12.5px;color:#46524b;line-height:1.8;margin:5px 0 0;padding-left:10px;border-left:2px solid var(--paper2)}

footer{border-top:1px solid var(--line);margin-left:272px;padding:30px;font-size:11.5px;color:var(--muted)}
footer .wrap{padding:0 30px}
footer b{color:#3f4a43}

#searchStatus{font-size:12px;color:var(--accent);margin:0 0 10px;min-height:18px}

/* v2 edition badge */
.edition{display:inline-block;font-family:var(--sans);font-size:11px;letter-spacing:.08em;color:var(--accent);
  border:1px solid var(--accent);border-radius:20px;padding:3px 10px;vertical-align:middle;margin-left:12px;font-weight:500}

/* physics */
.phys-system .sys-num{color:var(--teal)}
.phys-node:before{background:var(--teal)}
.link-badge{font-size:9.5px;padding:2px 6px;border-radius:3px;border:1px solid var(--line);white-space:nowrap}
.link-A{background:#dcece9;color:#15544c;border-color:#1d6b6255}
.link-B{background:#f2e8cd;color:#7c5f27;border-color:#a8843c55}
.link-C{background:#f0e4dc;color:#7a4a36;border-color:#b8452f33}
.caveat{margin:8px 0;background:#f7efe6;border-left:3px solid var(--gold);padding:9px 12px;border-radius:3px}
.caveat .clabel{color:var(--gold)}
.caveat p{font-size:12.5px;line-height:1.8;color:#46524b;margin:3px 0 0}
.papers-row{display:flex;flex-wrap:wrap;gap:5px;align-items:baseline;margin:8px 0 6px}
.plabel{font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--teal);margin-right:4px}
.paper-ref{display:inline-flex;gap:5px;align-items:baseline;border:1px solid #cddfd9;background:#eef5f2;
  border-radius:3px;padding:2px 6px;line-height:1.4}
.paper-ref:hover{border-color:var(--teal);background:#e2efea}
.pt{font-size:10.5px;color:#2f4a43;max-width:280px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.py{font-family:var(--mono);font-size:9px;color:var(--teal)}
.paper-ref.missing{border-color:#e0b4a5;background:#f7e6dd;color:#8f3625;font-size:10px}

/* levels */
.ladder{display:grid;grid-template-columns:1fr;gap:14px}
.level-card{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:18px 20px;position:relative}
.level-card:before{content:"";position:absolute;left:0;top:0;width:4px;height:100%;
  background:linear-gradient(var(--accent),var(--gold));border-radius:5px 0 0 5px;opacity:.65}
.level-top{display:flex;align-items:center;gap:14px;margin-bottom:12px}
.level-id{font-family:var(--serif);font-size:44px;line-height:1;color:var(--accent);font-weight:700;min-width:64px}
.level-name h3{font-family:var(--serif);font-size:26px;margin:0}
.level-en{font-size:10.5px;color:var(--muted);letter-spacing:.05em}
.level-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px 20px}
.lg-item{border-top:1px dotted var(--line);padding-top:8px}
.lg-lab{font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);font-weight:600;margin-bottom:4px}
.lg-item p{font-size:12.5px;line-height:1.8;color:#3b4740;margin:0}
.lg-list{margin:0;padding-left:16px;font-size:12px;line-height:1.8;color:#3b4740}
.lg-no li{color:#7a5a4a}
.lg-tools{display:flex;flex-wrap:wrap;gap:5px;margin:10px 0}
.misconception{font-size:12px;line-height:1.75;color:#6b4a3a;background:#f7e6dd;border-left:3px solid var(--accent);
  padding:7px 10px;border-radius:3px;margin-top:8px}
.misconception b{color:var(--accent)}
.level-path{font-size:12px;line-height:1.75;color:#46524b;margin-top:8px}
.level-path b{color:var(--teal)}
.six-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.six-card{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:16px}
.six-card h3{font-family:var(--serif);font-size:22px;margin:2px 0 8px}
.six-en{font-family:var(--mono);font-size:9.5px;letter-spacing:.08em;color:var(--teal)}
.six-core,.six-ai,.six-phys{font-size:12px;line-height:1.75;color:#46524b;margin:0 0 6px}
.six-core b,.six-ai b,.six-phys b{color:#2c3a32}
.dmap-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:5px;background:var(--card)}
.dmap{border-collapse:collapse;width:100%;font-size:12px;min-width:880px}
.dmap th,.dmap td{border-bottom:1px solid #e4dccb;border-right:1px solid #e4dccb;padding:9px 10px;vertical-align:top}
.dmap thead th{background:#efe7d6;font-size:10.5px;letter-spacing:.04em;text-align:left}
.dm-dir{min-width:120px}
.dm-key{display:inline-block;font-family:var(--mono);font-size:10px;color:#fff;background:var(--accent);border-radius:2px;padding:1px 4px;margin-right:5px}
.dm-en{display:block;font-size:9.5px;color:var(--muted)}
.dm-note{color:var(--muted);max-width:240px}
.route-q-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;align-items:start}
.route-q{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:16px}
.route-q h3{font-family:var(--serif);font-size:19px;margin:0 0 10px;line-height:1.4}
.route-opt{border-top:1px dotted var(--line);padding:7px 0}
.ro-k{font-size:12px;font-weight:600;color:var(--accent)}
.route-opt p{font-size:11.5px;line-height:1.7;color:#46524b;margin:2px 0 0}
.honest{margin-top:26px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--gold);border-radius:4px;padding:16px 18px}
.honest h3{font-family:var(--serif);font-size:22px;margin:0 0 8px}
.honest ul{margin:0;padding-left:18px;font-size:12.5px;line-height:1.85;color:#46524b}

/* innovation */
.inv-thesis{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:5px;padding:24px 26px;margin-bottom:26px}
.inv-thesis h2{font-family:var(--serif);font-size:30px;line-height:1.3;margin:6px 0 12px;max-width:900px}
.inv-thesis p{font-size:14px;line-height:1.95;color:#3b4740;margin:0 0 8px;max-width:900px}
.inv-def{font-size:13px;color:var(--muted);border-top:1px dotted var(--line);padding-top:10px}
.inv-levels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.inv-level{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:16px}
.inv-level-head{display:flex;gap:10px;align-items:center;margin-bottom:8px}
.inv-id{font-family:var(--mono);font-size:11px;color:#fff;background:var(--teal);border-radius:3px;padding:3px 6px}
.inv-level h3{font-family:var(--serif);font-size:22px;margin:0}
.inv-en{font-size:9.5px;color:var(--muted);letter-spacing:.06em}
.inv-what{font-size:12.5px;line-height:1.8;color:#3b4740;margin:0 0 8px}
.ex-list{border-top:1px dotted var(--line)}
.ex{padding:6px 0;border-bottom:1px dotted var(--line)}
.ex-name{font-size:11.5px;font-weight:600;color:#2c3a32;margin-right:6px}
.ex-year{font-family:var(--mono);font-size:9px;color:var(--gold)}
.ex p{font-size:11px;line-height:1.7;color:var(--muted);margin:2px 0 0}
.inv-meta{display:flex;flex-direction:column;gap:3px;margin:8px 0;font-size:11px;color:#46524b}
.inv-meta b{color:var(--accent)}
.inv-test{font-size:11.5px;line-height:1.7;color:#46524b;background:#f4efe2;padding:6px 9px;border-radius:3px}
.inv-test b{color:var(--gold)}
.sources-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.source-card{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:16px}
.source-id{font-family:var(--mono);font-size:10px;color:var(--accent);letter-spacing:.1em}
.source-card h3{font-family:var(--serif);font-size:21px;margin:3px 0 6px}
.src-ask{font-size:13px;line-height:1.8;color:#2c3a32;margin:0 0 6px}
.src-method,.src-example,.src-trap{font-size:11.5px;line-height:1.75;color:#46524b;margin:0 0 5px}
.src-method b,.src-example b,.src-trap b{color:var(--gold)}
.loop-flow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.loop-step{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:13px}
.loop-n{font-family:var(--mono);font-size:10px;color:var(--accent);letter-spacing:.1em}
.loop-step h4{font-family:var(--serif);font-size:18px;margin:2px 0 8px}
.loop-row{display:flex;gap:6px;font-size:11px;line-height:1.7;margin-bottom:4px}
.loop-row span{color:var(--gold);font-size:9.5px;letter-spacing:.08em;flex:none;padding-top:2px}
.loop-row p{margin:0;color:#46524b}
.loop-kill{font-size:10.5px;line-height:1.65;color:#7a5a4a;border-top:1px dotted var(--line);padding-top:5px;margin-top:4px}
.loop-kill b{color:var(--accent)}
.case-head h3{font-family:var(--serif);font-size:24px;margin:0 0 4px}
.case-head p{font-size:12.5px;color:var(--muted);margin:0 0 14px}
.case-timeline{border-left:2px solid var(--paper2);padding-left:18px}
.case-step{display:flex;gap:12px;margin-bottom:16px;position:relative}
.case-num{font-family:var(--mono);font-size:10px;color:var(--gold);flex:none;padding-top:3px;width:22px}
.case-body h4{font-family:var(--serif);font-size:20px;margin:0 0 4px}
.case-body p{font-size:12.5px;line-height:1.8;color:#3b4740;margin:0 0 6px}
.case-formula{font-size:12px;overflow-x:auto;background:#f4efe2;border-radius:3px;padding:6px 9px;margin:4px 0}
.case-out{font-size:11px;line-height:1.7;color:var(--muted)}
.case-out b{color:var(--teal)}
.case-honest{margin:18px 0;background:#f7e6dd;border-left:3px solid var(--accent);border-radius:4px;padding:14px 16px}
.case-honest h3{font-family:var(--serif);font-size:20px;margin:0 0 8px}
.case-honest ul{margin:0;padding-left:18px;font-size:11.5px;line-height:1.8;color:#6b4a3a}
.case-where{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:14px 16px}
.case-where h3{font-family:var(--serif);font-size:20px;margin:0 0 8px}
.case-where ol{margin:0;padding-left:20px;font-size:12px;line-height:1.9;color:#46524b}
.audit-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:5px;background:var(--card)}
.audit{border-collapse:collapse;width:100%;font-size:12px;min-width:640px}
.audit th,.audit td{border-bottom:1px solid #e4dccb;padding:9px 12px;vertical-align:top;text-align:left}
.audit thead th{background:#efe7d6;font-size:10.5px}
.audit td:first-child{font-weight:600;color:#2c3a32;width:200px}
.audit-fail{color:#8f3625}
.traps-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.trap-card{background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:4px;padding:14px 16px}
.trap-card h3{font-family:var(--serif);font-size:20px;margin:0 0 4px}
.trap-claim{font-size:12.5px;line-height:1.8;color:#3b4740;margin:0 0 6px}
.trap-card p{font-size:11.5px;line-height:1.75;color:#46524b;margin:0 0 5px}
.trap-fix b{color:var(--teal)}
.dir-deep-list{display:grid;grid-template-columns:1fr;gap:14px}
.dir-deep{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:18px 20px;scroll-margin-top:84px}
.dir-deep-head{display:flex;gap:12px;align-items:flex-start;margin-bottom:10px}
.dd-id{font-family:var(--mono);font-size:11px;color:#fff;background:var(--accent);border-radius:3px;padding:3px 6px}
.dd-priority{font-size:9.5px;letter-spacing:.08em;border-radius:3px;padding:1px 6px;display:inline-block;margin-bottom:3px}
.prio-1{background:#dcece9;color:#15544c}
.prio-2{background:#f2e8cd;color:#7c5f27}
.dir-deep h3{font-family:var(--serif);font-size:24px;margin:0}
.dd-ready{margin-left:auto;font-size:10px;color:var(--muted);border:1px solid var(--line);border-radius:20px;padding:2px 9px;white-space:nowrap}
.dd-problem,.dd-why{font-size:13px;line-height:1.85;color:#3b4740;margin:0 0 6px}
.dd-problem b,.dd-why b{color:var(--accent)}
.dd-block{margin:7px 0}
.dd-lab{font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold);font-weight:600;margin-bottom:3px}
.dd-block p{font-size:12px;line-height:1.75;color:#46524b;margin:0}
.dd-falsify,.dd-risk{font-size:11.5px;line-height:1.75;margin-top:6px;padding:6px 9px;border-radius:3px}
.dd-falsify{background:#eef5f2;color:#2f4a43;border-left:3px solid var(--teal)}
.dd-risk{background:#f7efe6;color:#6b4a3a;border-left:3px solid var(--gold)}
.dd-falsify b{color:var(--teal)}
.dd-risk b{color:var(--gold)}
.wf-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.wf-card{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:14px}
.wf-card h3{font-family:var(--serif);font-size:19px;margin:0 0 4px}
.wf-task{font-size:11.5px;color:#3b4740;margin:0 0 6px}
.wf-card p{font-size:11px;line-height:1.7;color:#46524b;margin:0 0 4px}
.wf-card b{color:var(--teal)}
.wf-cadence{color:var(--gold)!important;font-size:10.5px!important}
.cycle{border-left:2px solid var(--paper2);padding-left:16px;margin-top:12px}
.cycle-item{display:flex;gap:12px;margin-bottom:12px}
.cy-days{font-family:var(--mono);font-size:10px;color:var(--accent);flex:none;width:78px;padding-top:2px}
.cy-body h4{font-family:var(--serif);font-size:18px;margin:0 0 2px}
.cy-body p{font-size:11.5px;line-height:1.75;color:#46524b;margin:0 0 3px}
.cy-out b{color:var(--teal)}
.cy-kill b{color:var(--accent)}
.mindset-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:5px;background:var(--card)}
.mindset{border-collapse:collapse;width:100%;font-size:12px;min-width:520px}
.mindset th,.mindset td{border-bottom:1px solid #e4dccb;padding:9px 12px;text-align:left}
.mindset thead th{background:#efe7d6;font-size:10.5px}
.mindset td:last-child{color:var(--teal)}
.counter-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.counter-card{background:#f7efe6;border-left:3px solid var(--accent);border-radius:4px;padding:14px 16px}
.counter-card:last-child:nth-child(odd){grid-column:1 / -1}
.counter-claim{font-size:13px;font-weight:600;color:#8f3625;margin:0 0 6px}
.counter-card p{font-size:11.5px;line-height:1.75;color:#46524b;margin:0 0 5px}
.counter-valid b{color:var(--teal)}
.openq{margin:0;padding-left:20px;font-size:12.5px;line-height:2;color:#3b4740}
.inv-closing{margin-top:24px}

/* papers */
.papers-area{margin-bottom:22px}
.papers-area h3{font-family:var(--serif);font-size:23px;margin:0 0 8px}
.pa-count{font-size:10px;color:var(--muted);font-family:var(--sans);letter-spacing:.04em}
.papers-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:5px;background:var(--card)}
.papers-table{border-collapse:collapse;width:100%;font-size:11.5px;min-width:820px}
.papers-table th,.papers-table td{border-bottom:1px solid #e4dccb;padding:8px 10px;vertical-align:top;text-align:left}
.papers-table thead th{background:#efe7d6;font-size:10px;letter-spacing:.04em;position:sticky;top:0}
.p-year{font-family:var(--mono);color:var(--gold);white-space:nowrap;width:46px}
.p-main{width:36%}
.paper-title{font-weight:600;color:#2c3a32;line-height:1.5}
a.paper-title:hover{color:var(--accent);text-decoration:underline}
.p-meta{font-size:9.5px;color:var(--muted);margin-top:2px;line-height:1.5}
.p-claim{color:#46524b;line-height:1.65}
.p-use{white-space:nowrap}
.p-status{font-size:9.5px;color:var(--muted);white-space:nowrap}

@media (max-width:1180px){
  .nodes{grid-template-columns:minmax(0,1fr)}
  .ml-flow{grid-template-columns:1fr 1fr}
  .ml-card:nth-child(2):after{display:none}
  .loop-flow,.wf-grid{grid-template-columns:1fr 1fr}
  .six-grid,.inv-levels,.sources-grid,.traps-grid,.counter-grid{grid-template-columns:1fr}
  .route-q-grid{grid-template-columns:1fr}
}
@media (max-width:900px){
  .sidebar{display:none}
  main,footer{margin-left:0}
  .topbar{height:auto;flex-wrap:wrap;gap:6px 12px;padding:8px 12px}
  .brand{font-size:16px}
  .searchbox input{width:118px}
  .tabs{order:3;flex:0 0 100%;width:100%}
  main{padding-top:96px}
  .wrap{padding:0 18px}
  .stack,.stages,.cross-grid,.two-col,.chain{grid-template-columns:1fr}
  .view{scroll-margin-top:96px}
  .final-list{grid-template-columns:1fr}
  .gloss-grid{grid-template-columns:1fr 1fr}
  .intu-grid,.quiz-grid{grid-template-columns:1fr}
  .sys-num{font-size:34px;min-width:46px}
  .sys-title h2{font-size:24px}
  .panel-head h2{font-size:27px}
  .level-grid{grid-template-columns:1fr}
  .loop-flow,.wf-grid{grid-template-columns:1fr}
  .level-id{font-size:34px;min-width:48px}
  .level-name h3{font-size:22px}
  .inv-thesis h2{font-size:24px}
  .dmap,.audit,.mindset,.papers-table{min-width:640px}
  .dir-deep-head{flex-wrap:wrap}
  .dd-ready{margin-left:0}
  .edition{display:block;margin:8px 0 0;width:max-content}
}

@media (max-width:700px){
  .dmap-wrap,.audit-wrap,.mindset-wrap,.papers-wrap{overflow:visible;border:0;background:none;border-radius:0}
  .dmap,.audit,.mindset,.papers-table{display:block;width:100%;min-width:0;font-size:12px}
  .dmap thead,.audit thead,.mindset thead,.papers-table thead{display:none}
  .dmap tbody,.audit tbody,.mindset tbody,.papers-table tbody{display:block}
  .dmap tr,.audit tr,.mindset tr,.paper-row{display:block;border:1px solid var(--line);border-radius:5px;background:var(--card);margin:0 0 10px;padding:9px 12px}
  .dmap td,.audit td,.mindset td,.papers-table td{display:block;border:0;padding:3px 0;width:auto;white-space:normal}
  .dmap td::before,.audit td::before,.mindset td::before,.papers-table td::before{content:attr(data-label);display:block;font-size:9.5px;color:var(--muted);letter-spacing:.05em;margin-bottom:1px}
  .dmap td.dm-dir{padding-bottom:5px}
  .p-use,.p-status{white-space:normal}
  .node-top{display:block}
  .node-top .tags{margin-top:6px}
  .papers-table .p-year::before,.papers-table .p-main::before{display:none}
}
@media print{
  .topbar,.sidebar,.progress,.searchbox{display:none}
  main,footer{margin-left:0}
  .view{display:block!important}
  .node,.stage,.direction,.system{break-inside:avoid}
}
"""

JS = r"""
(function(){
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
  var views = Array.prototype.slice.call(document.querySelectorAll('.view'));
  function show(v){
    views.forEach(function(el){ el.classList.toggle('on', el.classList.contains(v)); });
    tabs.forEach(function(t){ t.classList.toggle('on', t.dataset.view === v); });
    var st = document.getElementById('searchStatus'); if(st) st.textContent='';
  }
  tabs.forEach(function(t){ t.addEventListener('click', function(){ show(t.dataset.view); window.scrollTo({top:0,behavior:'smooth'}); }); });
  document.querySelectorAll('[data-view]').forEach(function(a){
    if(a.classList.contains('tab')) return;
    a.addEventListener('click', function(e){ e.preventDefault(); show(a.dataset.view); window.scrollTo({top:0,behavior:'smooth'}); });
  });
  document.querySelectorAll('[data-goto]').forEach(function(a){
    a.addEventListener('click', function(e){
      e.preventDefault();
      show('atlas');
      var el = document.getElementById(a.dataset.goto);
      if(el) setTimeout(function(){ el.scrollIntoView({behavior:'smooth',block:'start'}); }, 40);
    });
  });
  document.querySelectorAll('[data-dir]').forEach(function(a){
    a.addEventListener('click', function(e){
      e.preventDefault();
      show('directions');
      var el = document.getElementById('dir-' + a.dataset.dir);
      if(el) setTimeout(function(){ el.scrollIntoView({behavior:'smooth',block:'start'}); }, 40);
    });
  });
  document.querySelectorAll('[data-phys]').forEach(function(a){
    a.addEventListener('click', function(e){
      e.preventDefault();
      show('physics');
      var el = document.getElementById(a.dataset.phys);
      if(el) setTimeout(function(){ el.scrollIntoView({behavior:'smooth',block:'start'}); }, 40);
    });
  });
  /* 深链：允许 #directions / #matrix / #dir-W / #s01n01 直接打开对应视图 */
  function jump(el){
    var root = document.documentElement;
    var old = root.style.scrollBehavior;
    root.style.scrollBehavior = 'auto';
    el.scrollIntoView({block:'start'});
    root.style.scrollBehavior = old;
  }
  function route(){
    var h = (location.hash || '').replace('#', '');
    if(!h){ show('atlas'); return; }
    var viewsOk = ['atlas','directions','matrix','path','cross','intuitions','quiz','glossary','physics','levels','innovation','papers'];
    var viewAlias = {physicsView:'physics', levelsView:'levels', innovationView:'innovation', papersView:'papers',
      directionsView:'directions', matrixView:'matrix', pathView:'path', crossView:'cross',
      intuitionsView:'intuitions', quizView:'quiz', glossaryView:'glossary', systems:'atlas', top:'atlas'};
    if(viewAlias[h]){ show(viewAlias[h]); window.scrollTo(0,0); return; }
    if(viewsOk.indexOf(h) >= 0){ show(h); window.scrollTo(0,0); return; }
    if(h.indexOf('dir-') === 0){ show('directions'); }
    else if(/^s\d\dn\d\d$/.test(h)){ show('atlas'); }
    else if(/^p\d\d$/.test(h) || /^p\d\dn\d\d$/.test(h)){ show('physics'); }
    var el = document.getElementById(h);
    if(el) setTimeout(function(){ jump(el); }, 60);
  }
  route();
  window.addEventListener('hashchange', route);
  var q = document.getElementById('q');
  var status = document.getElementById('searchStatus');
  function ph(){ if(q) q.placeholder = window.innerWidth < 900 ? '搜知识点' : '搜：扩散 / 李群 / 世界模型'; }
  ph(); window.addEventListener('resize', ph);
  if(q){
    q.addEventListener('input', function(){
      var v = q.value.trim().toLowerCase();
      show('atlas');
      var n = 0;
      document.querySelectorAll('.node').forEach(function(el){
        var hit = !v || (el.dataset.text || '').indexOf(v) >= 0;
        el.style.display = hit ? '' : 'none';
        if(hit) n++;
      });
      document.querySelectorAll('.system').forEach(function(sec){
        var any = Array.prototype.some.call(sec.querySelectorAll('.node'), function(el){ return el.style.display !== 'none'; });
        sec.style.display = any ? '' : 'none';
      });
      if(status) status.textContent = v ? ('找到 ' + n + ' 个知识点') : '';
    });
  }
  var bar = document.getElementById('progress');
  window.addEventListener('scroll', function(){
    var h = document.documentElement.scrollHeight - window.innerHeight;
    if(bar) bar.style.width = (h > 0 ? (window.scrollY / h * 100) : 0) + '%';
  }, {passive:true});
  if(window.renderMathInElement){
    renderMathInElement(document.body, {
      delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],
      throwOnError:false, ignoredTags:['script','noscript','style','textarea','pre','code']
    });
  }
  /* 公式渲染会改变文档高度：渲染完、字体就绪后按深链再定位一次 */
  function settle(){
    var h = (location.hash || '').replace('#', '');
    if(!h || ['atlas','directions','matrix','path','cross','intuitions','quiz','glossary','physics','levels','innovation','papers'].indexOf(h) >= 0) return;
    var el = document.getElementById(h);
    if(el) jump(el);
  }
  setTimeout(settle, 0);
  if(document.fonts && document.fonts.ready){
    document.fonts.ready.then(function(){ setTimeout(settle, 60); });
  }
  var obs = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if(en.isIntersecting){
        var id = en.target.id;
        document.querySelectorAll('.sys-link').forEach(function(a){ a.classList.toggle('cur', a.dataset.goto === id); });
      }
    });
  }, {rootMargin:'-80px 0px -70% 0px'});
  document.querySelectorAll('.system').forEach(function(s){ obs.observe(s); });
})();
"""

def build():
    (systems, directions, matrix, meta, intuitions, quiz, index,
     physics, levels, innovation, papers, pindex, paper_index) = load()
    meta["_index"] = index
    hero = """
<section class="view atlas on" id="top">
<div class="wrap">
  <div class="kicker">Representation → Distribution → Dynamics → Reasoning → Action</div>
  <h1>AI 算法的<span class="thin">数学地图</span><span class="edition">v2 · 数学 × 物理 × 创新</span></h1>
  <p class="lede">你关注七个方向：世界模型、视频生成、3D 生成、多模态生成、LLM、Coding LLM、强化学习。这份地图回答四个问题：<b>每个方向需要哪些数学</b>、<b>哪些物理真的能迁移</b>、<b>不同层次需要多深的数学</b>、<b>数学怎么变成经过验证的新算法</b>。每个知识点都配一句人话、一个精确定义、一条关键公式、一个算法接口，以及本机书库里的真实书目。</p>
  <div class="stats">
    <div class="stat"><b>20</b><span>体系（数学 15 + 物理 5）</span></div>
    <div class="stat"><b>174</b><span>知识点（135 + 39）</span></div>
    <div class="stat"><b>7</b><span>目标方向</span></div>
    <div class="stat"><b>95</b><span>论文证据</span></div>
    <div class="stat"><b>2132</b><span>本机藏书</span></div>
  </div>
  <p class="note"><b>v2 新增四卷：</b>① 物理卷（统计物理 / 量子 / 流体 / 经典力学 / 非平衡与 RG，每个概念标注 A/B/C 迁移强度）；② 分层卷（L1–L5 的能力与数学要求）；③ 创新卷（五层创新、七步闭环、五个研究方向、30 天周期）；④ 论文库（95 条，arXiv 元数据已批量核验）。原有 15 个数学体系与 135 个知识点保持不变。</p>

  <div class="mainline">
    <div class="ml-title">一条主线：所有方向都可以挂在这五个词上</div>
    <div class="ml-flow">
      %s
    </div>
  </div>

  <div class="routes"><div class="ml-title">三条阅读路线：按你的方向选一条</div><div class="route-grid">%s</div></div>

  <p class="note"><b>怎么用：</b>① 想系统补课 → 看「学习路线」；② 想知道某个方向缺什么 → 看「七个方向」的数学栈；③ 想查一个概念 → 用右上角搜索，或按左侧 15 个体系翻。每张卡片右下角的「本机藏书」是 study-books 知识库里的真实书与页码，不是编的。</p>
  {{CLOSING}}
</div>
</section>
""" % ("".join("""
      <div class="ml-card"><div class="ml-en">%s</div><div class="ml-zh">%s</div><p>%s</p><div class="ml-math">%s</div></div>""" % (
        esc(m["en"]), esc(m["zh"]), esc(m["plain"]), esc(m["math"])) for m in meta["mainline"]),
       "".join('<div class="route"><div class="route-name">%s</div><div class="route-goal">%s</div><p>%s</p></div>' % (
           esc(r["name"]), esc(r["goal"]), esc(r["path"])) for r in meta["routes"]))

    systems_html = '<section class="view atlas" id="systems"><div class="wrap"><div id="searchStatus"></div>%s</div></section>' % "".join(        system_section(i, s) for i, s in enumerate(systems, 1))
    dirs_html = '<section class="view directions" id="directions"><div class="wrap">%s</div></section>' % "".join(
        direction_section(d, index) for d in directions["directions"])
    matrix_html = '<section class="view matrix" id="matrixView"><div class="wrap">%s</div></section>' % matrix_section(matrix)
    path_html = '<section class="view path" id="pathView"><div class="wrap">%s</div></section>' % path_section(meta)
    cross_html = '<section class="view cross" id="crossView"><div class="wrap">%s</div></section>' % cross_section(meta)
    gloss_html = '<section class="view glossary" id="glossaryView"><div class="wrap">%s</div></section>' % glossary_section(meta)
    intu_html = '<section class="view intuitions" id="intuitionsView"><div class="wrap">%s</div></section>' % intuitions_section(intuitions)
    quiz_html = '<section class="view quiz" id="quizView"><div class="wrap">%s</div></section>' % quiz_section(quiz)
    physics_html = '<section class="view physics" id="physicsView"><div class="wrap">%s</div></section>' % "".join(
        physics_section(i, s, paper_index) for i, s in enumerate(physics["systems"], 1))
    levels_html = levels_section(levels, systems)
    innovation_html = innovation_section(innovation, paper_index)
    papers_html = papers_section(papers)
    closing_html = '<div class="closing"><div class="cl-title">收束：这套数学到底怎么用</div>%s</div>' % "".join(
        "<p>%s</p>" % esc(p) for p in meta.get("closing", []))

    tabs = [("atlas", "知识体系"), ("physics", "物理卷"), ("levels", "分层"),
            ("innovation", "创新"), ("papers", "论文库"), ("directions", "七个方向"),
            ("matrix", "优先级"), ("path", "学习路线"), ("cross", "交叉点"),
            ("intuitions", "直觉"), ("quiz", "自测"), ("glossary", "术语")]
    tabs_html = "".join('<button class="tab%s" data-view="%s">%s</button>' % (" on" if k == "atlas" else "", k, esc(t)) for k, t in tabs)

    page = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI 算法的数学地图 · 七个方向需要什么数学</title>
<meta name="description" content="面向世界模型、视频生成、3D 生成、多模态生成、LLM、Coding LLM、强化学习的数学知识体系：15 大体系、135 个知识点、人话解释、关键公式、算法接口与本机书目。">
<meta name="author" content="张建邦">
<meta property="og:title" content="AI 算法的数学地图">
<meta property="og:description" content="15 大体系、135 个知识点，讲清七个 AI 方向需要什么数学。">
<meta property="og:type" content="website">
<link rel="stylesheet" href="assets/katex/katex.min.css">
<style>{{CSS}}</style>
</head>
<body>
<a class="skip" href="#systems">跳到正文</a>
<div class="progress" id="progress"></div>
<header class="topbar">
  <a class="brand" href="#top">AI 算法的<em>数学地图</em></a>
  <nav class="tabs" aria-label="视图切换">{{TABS}}</nav>
  <div class="searchbox"><input id="q" type="search" placeholder="搜：扩散 / 李群 / 世界模型" aria-label="搜索知识点"></div>
</header>
<aside class="sidebar">{{SIDEBAR}}</aside>
<main>{{HERO}}{{SYSTEMS}}{{PHYSICS}}{{LEVELS}}{{INNOV}}{{PAPERS}}{{DIRS}}{{MATRIX}}{{PATH}}{{CROSS}}{{INTU}}{{QUIZ}}{{GLOSS}}</main>
<footer><div class="wrap"><b>AI 算法的数学地图 v2</b> · 20 体系 / 174 知识点 / 7 方向 / 95 论文 · 书目来自本机 study-books 知识库（2132 本、65.9 万页）· 数学与物理内容以经典教材为准，通俗解释与创新方法论为原创。 · 2026-11-30</div></footer>
<script src="assets/katex/katex.min.js"></script>
<script src="assets/katex/contrib/auto-render.min.js"></script>
<script>{{JS}}</script>
</body>
</html>"""
    for key, val in [("{{CSS}}", CSS), ("{{TABS}}", tabs_html), ("{{SIDEBAR}}", sidebar(systems, physics)),
                     ("{{HERO}}", hero), ("{{CLOSING}}", closing_html), ("{{SYSTEMS}}", systems_html),
                     ("{{PHYSICS}}", physics_html), ("{{LEVELS}}", levels_html),
                     ("{{INNOV}}", innovation_html), ("{{PAPERS}}", papers_html), ("{{DIRS}}", dirs_html),
                     ("{{MATRIX}}", matrix_html), ("{{PATH}}", path_html), ("{{CROSS}}", cross_html),
                     ("{{INTU}}", intu_html), ("{{QUIZ}}", quiz_html),
                     ("{{GLOSS}}", gloss_html), ("{{JS}}", JS)]:
        page = page.replace(key, val)

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    return systems, directions, matrix, meta

if __name__ == "__main__":
    systems, directions, matrix, meta = build()
    n_nodes = sum(len(s["nodes"]) for s in systems)
    size = os.path.getsize(os.path.join(ROOT, "index.html"))
    print("built index.html: %.1f KB, %d systems, %d nodes, %d directions" % (size/1024, len(systems), n_nodes, len(directions["directions"])))
