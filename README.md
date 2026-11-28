# AI 算法的数学地图

面向 **世界模型 / 视频生成 / 3D 生成 / 多模态生成 / LLM / Coding LLM / 强化学习** 的数学知识体系。它不按学科目录罗列，而是回答三个问题：

1. 每个方向需要哪些数学？
2. 这些数学到底在讲什么？
3. 它们怎么变成算法？

主线是一句话：**Representation → Distribution → Dynamics → Reasoning → Action**。

> 在线浏览：<https://zhangjianbang-nb.github.io/ai-math-atlas/>
> 仓库地址：<https://github.com/zhangjianbang-nb/ai-math-atlas>

![首页](screenshots/hero.png)

## 内容规模

| 项目 | 数量 |
|---|---:|
| 数学体系 | 15 |
| 知识点 | 135 |
| 目标方向 | 7 |
| 优先级矩阵 | 17 × 7 |
| 学习阶段 | 4 |
| 长期交叉点 | 5 |
| 生活化直觉 | 14 |
| 自测题 | 35 |
| 常见误解 | 16 |
| 术语小抄 | 40 |
| 诚实的书库缺口 | 6 |
| 本机书目引用 | 207 条 |
| 正文汉字 | 48,000+ |

口径说明：原始清单写「14 大体系、60 个细分方向」，但按表格逐行展开实际是 **15 个体系、135 个知识点**（8 个共同基础 + 7 个方向专属）。站点保留表格里的每一行，没有删减。「60」更接近数学学科数，「135」是知识点条目数。

## 七个方向

| 方向 | 核心问题 | 数学重心 |
|---|---|---|
| 世界模型 | 状态怎么估、动作怎么改变未来、长程怎么不漂 | 动力系统、贝叶斯滤波、POMDP、系统辨识、因果 |
| 视频生成 | 时空怎么一起建模、运动怎么保持一致 | SDE/PDE、连续性方程、最优传输、信号处理 |
| 3D 生成 | 几何/拓扑怎么正确、旋转怎么合法 | 微分几何、李群、拓扑、多视图几何、BA |
| 多模态生成 | 联合分布怎么建模、语义怎么对齐 | 联合概率、互信息、最优传输、Copula、张量 |
| LLM | 下一词概率、表示、 scaling、对齐 | 自回归分解、交叉熵、SVD/谱、随机矩阵、Fisher |
| Coding LLM | 程序怎么解析、怎么验证、怎么修复 | 形式语言、自动机、逻辑、程序语义、图论、组合优化 |
| 强化学习 | 序贯决策、探索、约束、多智能体 | MDP、Bellman、HJB、对偶、占用测度、平均场 |

## 每个知识点长什么样

每张卡片固定包含 8 个字段：

- `plain`：一句人话，先建立直觉
- `math`：精确定义与数学对象
- `formula`：一条关键公式（KaTeX 本地渲染）
- `how`：它对应哪个算法接口
- `use`：它服务哪几个方向
- `books`：本机书库里的真实书目与命中页码
- `name` / `alias`：名称与别名

![知识点卡片](screenshots/knowledge-card.png)

## 站点功能

- **8 个视图**：知识体系、七个方向、优先级、学习路线、交叉点、直觉、自测、术语
- **全文搜索**：按知识点文本过滤，输入即筛
- **深链**：`#directions`、`#matrix`、`#dir-W`、`#s01n01` 可直接打开对应视图或卡片
- **完全离线**：KaTeX 0.16 与字体全部本地化，无 CDN、无外部请求，`file://` 可直接打开
- **响应式**：桌面双栏卡片 / 手机单栏 + 两行导航，表格可横向滚动
- **打印样式**：打印时展开全部视图，卡片不跨页

![优先级矩阵](screenshots/matrix.png)

![方向页](screenshots/direction.png)

## 目录结构

```text
ai-math-atlas/
├── index.html            # 构建产物（单页，含全部视图）
├── build_site.py         # 纯 Python 3 静态生成器（无第三方依赖）
├── verify_all.py         # 29 项数据/结构/渲染断言
├── data/
│   ├── s01.json … s15.json   # 15 个体系，135 个知识点
│   ├── directions.json       # 7 个方向的数学栈、公式链、算法、书目
│   ├── matrix.json           # 17 × 7 优先级矩阵
│   ├── meta.json             # 主线、阶段、交叉点、术语、误解、缺口
│   ├── intuitions.json       # 14 条生活化直觉
│   └── quiz.json             # 35 道自测题
├── assets/katex/         # 本地 KaTeX（CSS/JS/字体）
├── screenshots/          # 视觉验收截图
└── shots/                # 过程截图（不进入仓库）
```

## 本地运行

```bash
python3 build_site.py     # 生成 index.html
open index.html           # 直接打开，无需服务器
python3 verify_all.py     # 29 项断言
```

`verify_all.py` 会校验：体系/知识点/方向数量、字段完整性、公式定界符、书目 id 是否存在于本机 `study-books-kb-20261122/books.jsonl`、方向与路线引用、矩阵取值、HTML 锚点、模板占位符、标签平衡、汉字数等。

## 书目来源

书目与页码来自本机 **study-books 知识库**（2,132 本、65.9 万页、532 本可全文检索）。页码是 `kb.sqlite` 全文检索命中页，不是编造的书名。站点只引用书名、页码与书籍 id，不复制原文。

书库确实缺一些专题（Copula、因果推断专书、程序验证、Scaling Law、最优传输、平均场/随机矩阵），站点在「术语与缺口」里逐条说明，并给出最小定义与经典公式，方便外部补书。

![五个交叉点](screenshots/intersections.png)

## 视觉验收

2026-11-28 用 Chrome headless + CDP 逐张截图检查，覆盖桌面与手机：

- 首页与收束段：`screenshots/hero.png`
- 知识点卡片：`screenshots/knowledge-card.png`
- 方向页：`screenshots/direction.png`
- 优先级矩阵：`screenshots/matrix.png`
- 五个交叉点：`screenshots/intersections.png`
- 手机方向页：`screenshots/mobile.png`
- 手机知识点卡片：`screenshots/knowledge-card-mobile.png`
- 手机自测：`screenshots/mobile-quiz.png`

检查项：构图、栏宽、卡片对齐、公式渲染、标签换行、手机横向溢出、表格可滚动、导航可达性、深链落点。已修复的问题包括：三层数学栈错位、第五个交叉点落单、公式滚动条过粗、手机端搜索框截断、手机端知识点卡片横向溢出、手机端自测两栏过窄、公式渲染后深链落点漂移（改为渲染完与字体就绪后二次定位，并支持 `hashchange` 即时跳转）。

## 许可与致谢

讲解文字为原创；公式与定义以经典教材为准；书目信息来自本机书库。引用仅用于学习与索引，不包含受版权保护的正文。
