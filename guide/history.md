# 版本与研究档案

[专著](../book/highway.pdf) · [按章节查找](chapters.md) · [增补索引](additions.md) · [按专题查找](topics.md)

## 选择版本

| 版本 | 固定的内容 |
|---|---|
| [v2.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v2.0.0) | [第二卷](../volume-ii/README.md)、英文三格论文、[核验与补充数据](../volume-ii/VERIFICATION.md)。两卷分别编号。引用定理请注明卷次 |
| [v1.1.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.1.0) | 第一卷及氖猫整编的八篇英文论文和一本核验手册，固定于 [4b1a26e](https://github.com/Mutsu-Saki-841/Langton-Highway/tree/4b1a26ef7d2eab021ce38701e47ad6fef48ca326) |
| [v1.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.0.0) | 第一卷首次公开发行时的材料 |

双卷版保留 v1.1.0 的第一卷正文与英文论集 PDF。先前的未决问题仍按当时的表述保留。请从[结论对照](progress.md)查阅后续进展，并从[未决问题](open-problems.md)确认哪些推广仍未解决。

## 现行文本与勘误

中文引用按 [588 页专著](../book/highway.pdf)的 PDF 页码。对照英文用[论集目录](../papers/README.md)和[中英文 233 条对照表](../papers/COVERAGE.md)。[核心定理与 Lean 声明](claims.md)列出证明依赖。[本轮审阅记录](../papers/REVIEW.md)说明内部校勘的范围。

| 位置 | 2026 年 12 月 15 日修订 | 依据 |
|---|---|---|
| [第 39 章，第 565 页](../book/highway.pdf#page=565) | 补明 4×4 方框内半径达到 1,664 后的唯一极值只对窗长至少为 5 的缺陷计数成立。窗长 1 至 4 的缺陷数恒为零，所有摆放并列。第 5 章的定理和证明未变。 | [第 5 章](../book/highway.pdf#page=47) · [Lean 声明](../research/advance/lean-radius/MainRadius.lean#L21-L24) |
| [第 36 章，第 522 页](../book/highway.pdf#page=522)及[第 585 页](../book/highway.pdf#page=585) | 补引 imfinn 的同底数正方形界及更精确的五行结果。[英文第一卷](../papers/01-escape-times/main.pdf)同步修订。 | [逃逸时间比较](related.md#有限区域的首次逃逸) |
| [第 15 章](../book/highway.pdf#page=203)对应的[英文第三卷](../papers/03-finite-templates/main.pdf) | 标明由 Ke 的十位可达集直接取补能得到什么，以及可伸缩间距和变窗长结论的作用。 | [有限模板比较](related.md#从十位目标到有限模板) |

中文 PDF 与 Word 同步修订，中文 PDF 各章起始页未变。[首发版](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.0.0)保留首发时的文件。引用修订稿时请附所用提交号，便于识别勘误和证明材料。

## 三个阅读版本

1. 初期的方框分类见[英文短文](../research/output/pdf/langton.pdf)、[中文初稿](../research/output/pdf/langton-thesis-cn.pdf)、[中文源码包](../research/output/langton-thesis-cn-source.zip)和[两份补记](../research/output/review-note/)。这一阶段的目标、充分界和问题状态保留在当时的版本中。
2. 555 页的[综合研究稿](../research/output/pdf/langton-thesis-cn-review.pdf)收拢了五部分的主体成果。[当时的阅读导引](../research/START-HERE.md)、[逐章索引](../research/review/INDEX.md)和[审计](../research/review/AUDIT.md)均沿用旧版页码。配套 [21 篇英文专题稿](../research/advance/paper/README.md)有重叠内容，应按同一项目的结果引用。
3. 《兰顿蚂蚁的高速公路》沿用 39 章的主线，重写前置部分，加入分篇图、九项论证和三个算例。[新目录](chapters.md)使用专著页码。第 3 章穿越计数、第 6 章预算和第 14 章局部势函数等内容已与相邻论证相接。[附录 D](../book/src/addD.tex)和[附录 E](../book/src/addE.tex)保存较长的公式与复核步骤。

电子版第一版在原封底后附[群星寄语](../book/highway.pdf#page=588)。第 3 页补入许可说明，正文页码不变。新旧版的许可差异和文件指纹见[既有授权记录](../LICENSE-HISTORY.md)。

## 早期工作与独立实现

首发版在 `research` 中收录了旧版复现包的 2,414 个文件，另收录 162 个不在旧版 173 项复核清单内的文件。本次给历史入口加了版本提示，并修正笔记中会被 Markdown 吞掉的不等式、公式编号和相邻公式分隔符。公式排版修订保留了研究笔记的原行号。[当前清单](../research/REVIEW-SHA256SUMS)核对修订后的 2,413 个文件，不含清单自身。比对首发字节请用[首发版清单](https://github.com/Mutsu-Saki-841/Langton-Highway/blob/v1.0.0/research/REVIEW-SHA256SUMS)和同一标签下的文件。

| 资料 | 用途 |
|---|---|
| [engine.cjs](../research/engine.cjs) 与 [explore.cjs](../research/explore.cjs) | 早期三联格轨迹实验 |
| [analysis](../research/analysis/README.md) | Node.js 独立推导、射线、分布和两块分离记录。远端证书单独使用时不能覆盖有限近端 |
| [crosscheck](../research/crosscheck/README.md) | C# 单线程实现与数据，按坐标对存放稀疏棋盘，从时刻零开始重放 |
| [area/work](../research/advance/area/work/) | 早期局部图、搜索、失败证书与折叠试验。有些脚本会写中间文件，重试时请用副本。最终不等式使用[正式证明与核验器](../research/advance/area/ratio/README.md) |

## 怎样读早期数值

- [指定总数](../research/advance/prescribe/README.md)的四格统一门槛已确定为 137。窗长 297、总数 381637 已经解决。当前首个未决输入为窗长 463、总数 381969。
- [九位入轨证明](../research/advance/lean-nine/PROOF.md)已经去掉预设最终入轨的条件。定理仍要求有限初态和全未来九位合法。
- [旧带上的周期段](../book/src/add35.tex)可能从以往轨迹读取颜色。不能把有限初态上永久重复运动的 236 步下界无条件移到这里。
- 关于速度、周期、资源和逃逸界，早期构造仍可用于复算。使用数值前应对照[第 14 章](../book/src/delay.tex)、[第 34 章](../book/src/link.tex)、[第 35 章](../book/src/wakes.tex)和[第 36 章](../book/src/escape.tex)的假设。

## 编校记录

两份历史复核意见分别涉及[预算、半径和指定总数](REVIEW-CN.md)、[第四条支撑线](FOURTH-REVIEW.md)。其中引述的旧句和行号属于当时的检查对象。修订后的说法见正文和[审计报告](../research/review/AUDIT.md)。

不在公开目录中重复放置整包 ZIP、编译缓存、工具链、调试用可执行文件、临时检出目录、个人通信及投稿草稿。
