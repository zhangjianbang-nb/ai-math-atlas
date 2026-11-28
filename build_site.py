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
    index = {}
    for si, sysd in enumerate(systems, 1):
        for ni, node in enumerate(sysd["nodes"], 1):
            node["id"] = "s%02dn%02d" % (si, ni)
            node["sys"] = si
            index[node["id"]] = node
    return systems, directions, matrix, meta, intuitions, quiz, index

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

def sidebar(systems):
    out = ['<div class="side-block"><div class="side-title">总览</div><a class="side-link" href="#top" data-goto="top">这张地图怎么用</a></div>']
    out.append('<div class="side-block"><div class="side-title">15 个体系</div>')
    for s in systems:
        out.append('<a class="side-link sys-link" href="#%s" data-goto="%s"><span class="sn">%s</span><span class="st">%s</span></a>'
                   % (s["id"], s["id"], s["num"], esc(s["title"])))
    out.append('</div>')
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
.node h3{font-family:var(--serif);font-size:22px;margin:0 0 2px;letter-spacing:.01em}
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

@media (max-width:1180px){
  .nodes{grid-template-columns:minmax(0,1fr)}
  .ml-flow{grid-template-columns:1fr 1fr}
  .ml-card:nth-child(2):after{display:none}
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
  /* 深链：允许 #directions / #matrix / #dir-W / #s01n01 直接打开对应视图 */
  (function(){
    var h = (location.hash || '').replace('#', '');
    if(!h) return;
    var viewsOk = ['atlas','directions','matrix','path','cross','intuitions','quiz','glossary'];
    if(viewsOk.indexOf(h) >= 0){ show(h); window.scrollTo(0,0); return; }
    if(h.indexOf('dir-') === 0){ show('directions'); }
    else if(/^s\d\dn\d\d$/.test(h)){ show('atlas'); }
    var el = document.getElementById(h);
    if(el) setTimeout(function(){ el.scrollIntoView({block:'start'}); }, 80);
  })();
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
    systems, directions, matrix, meta, intuitions, quiz, index = load()
    meta["_index"] = index
    hero = """
<section class="view atlas on" id="top">
<div class="wrap">
  <div class="kicker">Representation → Distribution → Dynamics → Reasoning → Action</div>
  <h1>AI 算法的<span class="thin">数学地图</span></h1>
  <p class="lede">你关注七个方向：世界模型、视频生成、3D 生成、多模态生成、LLM、Coding LLM、强化学习。这份地图回答三个问题：<b>每个方向需要哪些数学</b>、<b>这些数学到底在讲什么</b>、<b>它们怎么变成算法</b>。每个知识点都配一句人话、一个精确定义、一条关键公式、一个算法接口，以及本机书库里的真实书目页码。</p>
  <div class="stats">
    <div class="stat"><b>15</b><span>数学体系</span></div>
    <div class="stat"><b>135</b><span>知识点</span></div>
    <div class="stat"><b>7</b><span>目标方向</span></div>
    <div class="stat"><b>2132</b><span>本机藏书</span></div>
    <div class="stat"><b>65.9 万</b><span>藏书页数</span></div>
  </div>
  <p class="note"><b>先说明一个口径：</b>你给的清单写「14 大体系、60 个细分方向」，但按表格逐行展开实际是 <b>15 个体系、135 个知识点</b>（8 个共同基础 + 7 个方向专属）。本页按 15 个体系组织，表格里的每一行都保留，没有删减。所谓「60」更接近「数学学科数」，而「135」是「知识点条目数」。</p>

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
    closing_html = '<div class="closing"><div class="cl-title">收束：这套数学到底怎么用</div>%s</div>' % "".join(
        "<p>%s</p>" % esc(p) for p in meta.get("closing", []))

    tabs = [("atlas", "知识体系"), ("directions", "七个方向"), ("matrix", "优先级"),
            ("path", "学习路线"), ("cross", "交叉点"), ("intuitions", "直觉"),
            ("quiz", "自测"), ("glossary", "术语")]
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
<main>{{HERO}}{{SYSTEMS}}{{DIRS}}{{MATRIX}}{{PATH}}{{CROSS}}{{INTU}}{{QUIZ}}{{GLOSS}}</main>
<footer><div class="wrap"><b>AI 算法的数学地图</b> · 15 体系 / 135 知识点 / 7 方向 · 书目来自本机 study-books 知识库（2132 本、65.9 万页）· 数学内容以经典教材为准，通俗解释为原创。 · 2026-11-28</div></footer>
<script src="assets/katex/katex.min.js"></script>
<script src="assets/katex/contrib/auto-render.min.js"></script>
<script>{{JS}}</script>
</body>
</html>"""
    for key, val in [("{{CSS}}", CSS), ("{{TABS}}", tabs_html), ("{{SIDEBAR}}", sidebar(systems)),
                     ("{{HERO}}", hero), ("{{CLOSING}}", closing_html), ("{{SYSTEMS}}", systems_html), ("{{DIRS}}", dirs_html),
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
