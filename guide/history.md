# 版本与研究档案

[专著](../book/highway.pdf) · [按章节查找](chapters.md) · [增补索引](additions.md) · [按专题查找](topics.md)

## 三个阅读版本

1. 初期的方框分类见[英文短文](../research/output/pdf/langton.pdf)、[中文初稿](../research/output/pdf/langton-thesis-cn.pdf)、[中文源码包](../research/output/langton-thesis-cn-source.zip)和[两份补记](../research/output/review-note/)。这一阶段的目标、充分界和问题状态保留在当时的版本中。
2. 555 页的[综合研究稿](../research/output/pdf/langton-thesis-cn-review.pdf)收拢了五部分的主体成果。[当时的阅读导引](../research/START-HERE.md)、[逐章索引](../research/review/INDEX.md)和[审计](../research/review/AUDIT.md)均沿用旧版页码。配套 [21 篇英文专题稿](../research/advance/paper/README.md)有重叠内容，应按同一项目的结果引用。
3. 《兰顿蚂蚁的高速公路》沿用 39 章的主线，重写前置部分，加入分篇图、九项论证和三个算例。[新目录](chapters.md)使用专著页码。第 3 章穿越计数、第 6 章预算和第 14 章局部势函数等内容已与相邻论证相接。[附录 D](../book/src/addD.tex)和[附录 E](../book/src/addE.tex)保存较长的公式与复核步骤。

电子版第一版在原封底后附[群星寄语](../book/highway.pdf#page=588)。第 3 页补入许可说明，正文页码不变。新旧版的许可差异和文件指纹见[既有授权记录](../LICENSE-HISTORY.md)。

## 早期工作与独立实现

旧版复现包的全部 2,414 个文件保持原字节，目录外层统一改名为 `research`。在相同的相对路径下，另收录 162 个文件。它们不在旧版 173 项复核清单的覆盖范围内。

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
