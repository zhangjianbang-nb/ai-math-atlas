#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/papers.json from the arXiv-verified metadata + curated annotations."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = json.load(open(os.path.join(ROOT, "tools", "arxiv_verified.json"), encoding="utf-8"))["found"]
VER = {re.sub(r"v\d+$", "", k): v for k, v in VER.items()}

# id -> (venue, area, claim, use)
META = {
    # 统计物理、学习与泛化
    "1410.3831": ("arXiv 2014", "统计物理与学习", "把变分重整化群与受限玻尔兹曼机的逐层粗粒化写成同一个数学映射。", ["L", "V", "W"]),
    "1608.08225": ("arXiv 2016", "统计物理与学习", "从多项式层次结构与局部性论证深层网络为什么能用少量参数逼近复杂函数。", ["L", "V"]),
    "1511.02476": ("Advances in Physics 2016", "统计物理与学习", "用统计物理的相变与阈值视角统一刻画推断问题的可解性与算法极限。", ["L", "R", "W"]),
    "1605.01735": ("Nature Physics 2017", "统计物理与学习", "用监督学习识别物相的序参量，展示机器学习与相变分类的接口。", ["L", "W"]),
    "2102.06701": ("arXiv 2021", "统计物理与学习", "用数据流形维度与分辨率尺度解释神经 scaling law 的幂律指数。", ["L", "V", "M"]),
    "2201.02177": ("arXiv 2022", "统计物理与学习", "在小算法数据集上发现 grokking：训练早已插值，泛化却延迟很久才出现。", ["L", "C"]),
    "2301.05217": ("arXiv 2023", "统计物理与学习", "用机制可解释性拆出 grokking 的三个阶段，把它解释成表示与电路的相变。", ["L", "C"]),
    "2206.07682": ("TMLR 2022", "统计物理与学习", "系统整理大模型随规模出现的“涌现能力”，并给出评测曲线。", ["L", "C", "M"]),
    "2304.15004": ("arXiv 2023", "统计物理与学习", "指出许多“涌现”是评测指标不连续造成的假象，换连续指标后曲线平滑。", ["L", "C"]),
    "1503.02406": ("arXiv 2015", "信息论与泛化", "把深度网络训练解释为信息瓶颈：压缩输入、保留预测标签的信息。", ["L", "M"]),
    "1612.00410": ("ICLR 2017", "信息论与泛化", "把信息瓶颈做成可训练的变分目标，给出深度 VIB 的实用形式。", ["L", "M", "W"]),
    "1705.07809": ("IEEE Trans. IT 2017", "信息论与泛化", "用输入与输出之间的互信息给出泛化误差上界，开启信息论泛化分析。", ["L", "R"]),
    "1703.11008": ("arXiv 2017", "信息论与泛化", "用 PAC-Bayes 在过参数化网络上算出非空泛化界，挑战参数量决定泛化的直觉。", ["L"]),
    "2001.08361": ("arXiv 2020", "Scaling 与涌现", "给出语言模型 loss 随参数量、数据量、算力变化的幂律拟合。", ["L", "C"]),
    "2203.15556": ("NeurIPS 2022", "Scaling 与涌现", "Chinchilla：在固定算力下参数与数据应按比例扩张，此前大模型训练不足。", ["L", "C", "M"]),

    # 生成模型
    "1503.03585": ("ICML 2015", "扩散与生成", "第一次把扩散过程与热力学可逆过程用于深度无监督学习。", ["V", "G", "M"]),
    "2006.11239": ("NeurIPS 2020", "扩散与生成", "DDPM：把去噪扩散写成变分下界，给出简洁稳定的训练目标。", ["V", "G", "M"]),
    "2011.13456": ("ICLR 2021", "扩散与生成", "Score SDE：把扩散模型统一为随机微分方程的前向/反向时间过程。", ["V", "G", "M"]),
    "2105.05233": ("NeurIPS 2021", "扩散与生成", "系统证明扩散模型在图像生成上可以超过 GAN，并给出架构消融。", ["V", "G"]),
    "2112.10752": ("CVPR 2022", "扩散与生成", "LDM：把扩散搬到潜空间，使高分辨率图像生成变得可负担。", ["V", "G", "M"]),
    "2205.11487": ("NeurIPS 2022", "扩散与生成", "Imagen：用冻结的大语言模型做文本编码器，强调语言理解对文生图的作用。", ["V", "M"]),
    "2204.06125": ("arXiv 2022", "扩散与生成", "unCLIP/DALL·E 2：用 CLIP 潜变量做层次化文本条件图像生成。", ["V", "M"]),
    "2210.02747": ("ICLR 2023", "扩散与生成", "Flow Matching：直接回归概率流的速度场，训练目标简单且路径可设计。", ["V", "G", "M"]),
    "2209.03003": ("ICLR 2023", "扩散与生成", "Rectified Flow：用直线化路径减少采样步数，并给出重流迭代。", ["V", "G"]),
    "2209.15571": ("ICLR 2023", "扩散与生成", "Stochastic Interpolants：用随机插值统一 flow 与 diffusion 的连续时间生成框架。", ["V", "G", "M"]),
    "2302.00482": ("ICLR 2024", "扩散与生成", "OT-CFM：用 minibatch 最优传输耦合改善 flow matching 的路径与泛化。", ["V", "G", "M"]),
    "2303.01469": ("ICML 2023", "扩散与生成", "Consistency Models：学习把任意噪声时刻直接映射到数据，实现一步/少步生成。", ["V", "G"]),
    "2202.00512": ("ICML 2022", "扩散与生成", "Progressive Distillation：把多步采样器逐轮蒸馏成少步采样器。", ["V", "G"]),
    "1312.6114": ("ICLR 2014", "扩散与生成", "VAE：用变分下界与重参数化把隐变量生成模型变得可训练。", ["V", "G", "M"]),
    "1406.2661": ("NeurIPS 2014", "扩散与生成", "GAN：用判别器与生成器的对抗博弈隐式学习数据分布。", ["V", "G", "M"]),
    "1505.05770": ("ICLR 2016", "扩散与生成", "Normalizing Flows：用可逆变换堆叠出精确似然的生成模型。", ["V", "G"]),
    "2206.00364": ("NeurIPS 2022", "扩散与生成", "EDM：把扩散模型的设计空间拆成噪声调度、预处理与采样器三块并系统消融。", ["V", "G"]),
    "1803.00567": ("FnT ML 2019", "最优传输", "计算最优传输的系统教程：Kantorovich、Sinkhorn、Wasserstein 几何。", ["V", "G", "M", "W"]),
    "1807.03748": ("arXiv 2018", "信息论与泛化", "CPC/InfoNCE：用对比预测编码最大化互信息下界，成为对比学习的母体。", ["L", "M", "V"]),

    # 动力系统、控制、世界模型
    "1806.07366": ("NeurIPS 2018", "动力系统与控制", "Neural ODE：把残差网络连续化为常微分方程，用伴随法反向传播。", ["W", "V", "R"]),
    "1906.01563": ("NeurIPS 2019", "动力系统与控制", "Hamiltonian NN：让网络学习哈密顿量而不是直接学状态导数，从而保住相空间结构。", ["W", "R"]),
    "2003.04630": ("NeurIPS 2020", "动力系统与控制", "Lagrangian NN：从拉格朗日量出发学习动力学，自动满足能量守恒结构。", ["W", "R"]),
    "1712.09707": ("Nature Communications 2018", "动力系统与控制", "用自编码器学习 Koopman 不变子空间，把非线性动力学嵌入线性演化。", ["W", "R", "V"]),
    "1912.01603": ("ICLR 2020", "动力系统与控制", "Dreamer：在潜空间里想象 rollout，用模型预测控制式目标训练策略。", ["W", "R"]),
    "2301.04104": ("arXiv 2023", "动力系统与控制", "DreamerV3：用固定超参与 symlog/两hot 表示让世界模型跨域稳定训练。", ["W", "R"]),
    "1803.10122": ("arXiv 2018", "动力系统与控制", "World Models：把视觉编码、RNN 动力学与控制器拆开，在想象中训练策略。", ["W", "R"]),
    "2402.15391": ("ICML 2024", "动力系统与控制", "Genie：从无动作标注的视频里学可交互的生成式世界模型。", ["W", "V"]),
    "2002.09405": ("ICML 2020", "流体与 PDE", "GNS：用图神经网络学习粒子系统的局部交互，泛化到不同规模场景。", ["W", "V", "G"]),
    "1711.10561": ("arXiv 2017", "流体与 PDE", "PINN：把 PDE 残差写进损失，用神经网络同时拟合观测与物理方程。", ["W", "V", "G"]),
    "2010.08895": ("ICLR 2021", "流体与 PDE", "FNO：在傅里叶空间学算子，分辨率无关地求解参数化 PDE。", ["W", "V", "G"]),
    "1910.03193": ("Nature Machine Intelligence 2021", "流体与 PDE", "DeepONet：用分支/主干网络学习无穷维函数到函数的映射。", ["W", "V", "G"]),
    "2111.00396": ("ICLR 2022", "序列与状态空间", "S4：用结构化状态空间矩阵高效建模超长序列。", ["L", "V", "W"]),
    "2312.00752": ("COLM 2024", "序列与状态空间", "Mamba：让状态空间模型的参数随输入变化，实现选择性记忆与线性时间。", ["L", "V", "W"]),

    # 几何、3D、多模态
    "2003.08934": ("ECCV 2020", "几何与 3D", "NeRF：用 MLP 表示连续辐射场，通过体渲染合成新视角。", ["G", "V"]),
    "2308.04079": ("SIGGRAPH 2023", "几何与 3D", "3DGS：用各向异性高斯点云显式表示场景，实现实时可微渲染。", ["G", "V"]),
    "2209.14988": ("NeurIPS 2022", "几何与 3D", "DreamFusion：用 2D 扩散模型的 score 蒸馏出 3D 表示（SDS）。", ["G", "V"]),
    "2303.11328": ("ICCV 2023", "几何与 3D", "Zero-1-to-3：用视角条件扩散从单图生成新视角，服务零样本 3D。", ["G", "V"]),
    "2310.08528": ("CVPR 2024", "几何与 3D", "4DGS：把高斯点云扩展到时间维，做动态场景重建与渲染。", ["G", "V", "W"]),
    "2104.13478": ("arXiv 2021", "几何与 3D", "几何深度学习纲领：用对称群、图、流形与规范场统一几何先验。", ["G", "M", "W"]),
    "2103.00020": ("ICML 2021", "多模态", "CLIP：用对比学习把图像与文本对齐到同一嵌入空间。", ["M", "V", "L"]),
    "2204.03458": ("NeurIPS 2022", "视频生成", "Video Diffusion Models：把图像扩散扩展到时空联合建模。", ["V", "W"]),
    "2311.15127": ("arXiv 2023", "视频生成", "Stable Video Diffusion：大规模视频数据训练潜视频扩散，并系统评估。", ["V", "W"]),

    # 架构与训练
    "1706.03762": ("NeurIPS 2017", "架构与训练", "Transformer：用自注意力替代循环，奠定大模型的可并行序列建模。", ["L", "C", "M", "V"]),
    "1810.04805": ("NAACL 2019", "架构与训练", "BERT：双向掩码预训练，把 Transformer 变成通用语言表示器。", ["L", "C"]),
    "2005.14165": ("NeurIPS 2020", "架构与训练", "GPT-3：用千亿参数自回归模型展示少样本上下文学习。", ["L", "C"]),
    "1701.06538": ("ICLR 2017", "架构与训练", "稀疏门控 MoE：用路由只激活少数专家，扩大容量而不等比增加算力。", ["L", "C"]),
    "2101.03961": ("JMLR 2022", "架构与训练", "Switch Transformer：简化 MoE 路由，把参数推到万亿级。", ["L", "C"]),
    "2106.09685": ("ICLR 2022", "架构与训练", "LoRA：冻结大矩阵，只训练低秩旁路，显著降低微调成本。", ["L", "C", "M"]),
    "2205.14135": ("NeurIPS 2022", "架构与训练", "FlashAttention：按 IO 层级分块计算精确注意力，减少显存读写。", ["L", "V", "M"]),
    "2307.08691": ("ICML 2023", "架构与训练", "FlashAttention-2：改进并行度与工作划分，进一步提高注意力吞吐。", ["L", "V"]),
    "2203.02155": ("NeurIPS 2022", "对齐与 RL", "InstructGPT：用人类反馈的 RLHF 让语言模型遵循指令。", ["L", "C", "R"]),
    "2305.18290": ("NeurIPS 2023", "对齐与 RL", "DPO：把 RLHF 的偏好优化改写成一个闭式分类损失，绕过显式奖励模型。", ["L", "R"]),

    # Coding / RL
    "2107.03374": ("arXiv 2021", "Coding LLM", "Codex：在 GitHub 代码上微调 GPT，展示从文档生成程序的能力。", ["C"]),
    "2203.07814": ("Science 2022", "Coding LLM", "AlphaCode：大规模采样 + 过滤 + 聚类，在竞赛编程上达到人类中游水平。", ["C", "R"]),
    "2308.12950": ("arXiv 2023", "Coding LLM", "Code Llama：面向代码的开源基础模型与长上下文填充训练。", ["C"]),
    "2305.06161": ("arXiv 2023", "Coding LLM", "StarCoder：用 GitHub 许可数据训练的大代码模型与工具链。", ["C"]),
    "2402.03300": ("arXiv 2024", "对齐与 RL", "DeepSeekMath/GRPO：用组相对策略优化替代价值网络，降低 RL 成本。", ["L", "R", "C"]),
    "2501.12948": ("arXiv 2025", "对齐与 RL", "DeepSeek-R1：用可验证奖励的 RL 激发长链推理，并给出蒸馏路线。", ["L", "R", "C"]),

    # 量子、张量
    "1611.09347": ("Nature 2017", "量子与张量", "量子机器学习综述：把量子态、线路与经典学习任务对接。", ["L", "M"]),
    "2012.09265": ("Nature Reviews Physics 2021", "量子与张量", "变分量子算法：用参数化量子线路与经典优化器协同求解任务。", ["L", "M"]),
    "1609.00893": ("arXiv 2016", "量子与张量", "低秩张量网络用于降维与大规模优化，是张量化机器学习的工具书式综述。", ["L", "M"]),
}

CLASSICS = [
    ("Hopfield 1982", "Hopfield, J. J.", 1982, "PNAS", "统计物理与学习", "把联想记忆写成自旋系统的能量极小值，开启神经网络与统计物理的交叉。", ["L", "W"]),
    ("Amit-Gutfreund-Sompolinsky 1985", "Amit, D. J.; Gutfreund, H.; Sompolinsky, H.", 1985, "Physical Review Letters", "统计物理与学习", "用自旋玻璃理论算出 Hopfield 网络的存储容量约为 0.138N。", ["L", "W"]),
    ("Gardner 1988", "Gardner, E.", 1988, "Journal of Physics A", "统计物理与学习", "用复本方法计算感知机的存储容量与学习相图。", ["L"]),
    ("Jaynes 1957", "Jaynes, E. T.", 1957, "Physical Review", "统计物理与学习", "最大熵原理：在约束下选择熵最大的分布，导出指数族。", ["L", "R"]),
    ("Jarzynski 1997", "Jarzynski, C.", 1997, "Physical Review Letters", "非平衡与 RG", "非平衡过程的自由能差可以用功的指数平均精确表示。", ["V", "W"]),
    ("Crooks 1999", "Crooks, G. E.", 1999, "Physical Review E", "非平衡与 RG", "涨落定理：正向与反向过程的功分布满足细致平衡式的关系。", ["V", "W"]),
    ("Wilson 1971", "Wilson, K. G.", 1971, "Physical Review B", "非平衡与 RG", "重整化群：通过尺度变换研究临界现象与普适类。", ["V", "W"]),
    ("Kadanoff 1966", "Kadanoff, L. P.", 1966, "Physics", "非平衡与 RG", "块自旋粗粒化：把微观自由度分组，解释临界指数与尺度不变性。", ["V", "W"]),
    ("Koopman 1931", "Koopman, B. O.", 1931, "PNAS", "动力系统与控制", "把非线性动力系统的作用写成作用在可观测量上的线性算子。", ["W", "R"]),
    ("Mezic 2005", "Mezić, I.", 2005, "Nonlinear Dynamics", "动力系统与控制", "Koopman 谱分解与模型降维的系统表述。", ["W", "R"]),
    ("JKO 1998", "Jordan, R.; Kinderlehrer, D.; Otto, F.", 1998, "SIAM J. Math. Anal.", "最优传输", "把 Fokker–Planck 方程写成 Wasserstein 空间上的梯度流。", ["V", "W"]),
    ("Benamou-Brenier 2000", "Benamou, J.-D.; Brenier, Y.", 2000, "Numerische Mathematik", "最优传输", "Wasserstein 距离的动态流体形式，是 flow matching 的数学母体。", ["V", "G"]),
    ("Sklar 1959", "Sklar, A.", 1959, "Publ. Inst. Stat. Univ. Paris", "多模态", "Copula 定理：联合分布可以分解成边缘分布与依赖结构。", ["M", "V"]),
    ("Hoare 1969", "Hoare, C. A. R.", 1969, "Communications of the ACM", "Coding LLM", "Hoare 逻辑：用前置/后置条件公理化程序语义。", ["C"]),
    ("Shannon 1948", "Shannon, C. E.", 1948, "Bell System Technical Journal", "信息论与泛化", "信息论奠基：熵、信道容量与率失真。", ["L", "M"]),
    ("Hyvarinen 2005", "Hyvärinen, A.", 2005, "JMLR", "扩散与生成", "Score matching：不用归一化常数也能学习对数密度的梯度。", ["V", "G"]),
    ("Hinton 2002", "Hinton, G. E.", 2002, "Neural Computation", "统计物理与学习", "对比散度：用短链 MCMC 近似受限玻尔兹曼机的梯度。", ["L", "V"]),
    ("Ziebart 2008", "Ziebart, B. D. et al.", 2008, "AAAI", "统计物理与学习", "最大熵逆强化学习：从示范中恢复一个不引入额外偏好的奖励。", ["R", "W"]),
    ("Rifai 2011", "Rifai, S. et al.", 2011, "ICML", "动力系统与控制", "Contractive autoencoder：惩罚编码器 Jacobian 范数，让表示对局部扰动不敏感。", ["L", "W"]),
]

papers = []
for aid, (venue, area, claim, use) in META.items():
    v = VER.get(aid)
    if not v:
        continue
    authors = v["authors"]
    a = ", ".join(authors[:3]) + (" et al." if len(authors) >= 3 else "")
    papers.append({
        "id": aid, "title": v["title"], "authors": a, "year": int(v["published"][:4]),
        "venue": venue, "area": area, "claim": claim, "use": use,
        "arxiv": aid, "status": "arXiv 元数据已核验",
    })
for cite, authors, year, venue, area, claim, use in CLASSICS:
    papers.append({
        "id": cite, "title": cite, "authors": authors, "year": year, "venue": venue,
        "area": area, "claim": claim, "use": use, "arxiv": "", "status": "经典文献（非 arXiv）",
    })

AREA_ORDER = ["统计物理与学习", "信息论与泛化", "Scaling 与涌现", "最优传输", "扩散与生成",
              "非平衡与 RG", "动力系统与控制", "流体与 PDE", "序列与状态空间", "架构与训练",
              "几何与 3D", "多模态", "视频生成", "对齐与 RL", "Coding LLM", "量子与张量"]
AREA_RANK = {a: i for i, a in enumerate(AREA_ORDER)}
papers.sort(key=lambda p: (AREA_RANK.get(p["area"], 99), p["year"], p["title"].lower()))
out = {"papers": papers,
       "note": "arXiv 条目的标题、作者、年份通过 export.arxiv.org API 批量核验（2026-11-30）；非 arXiv 经典文献按通行书目信息整理。论文只用于索引与证据定位，不复制原文。"}
json.dump(out, open(os.path.join(ROOT, "data", "papers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("papers:", len(papers), "areas:", len({p['area'] for p in papers}))
