# 兰顿蚂蚁的高速公路

<img align="right" width="210" src="guide/cover.png" alt="《兰顿蚂蚁的高速公路》封面。全白初态行走 12,161 步后的棋盘，金线表示最后 21 个周期。">

**有限初态、缺陷与入轨**  
群星 著　·　研究资助　睦之星与祥之月  
电子版第一版　·　2026 年 12 月

白格右转，黑格左转。每走一步，蚂蚁会把脚下的格子换一种颜色。全白棋盘上的蚂蚁在第 9,977 步进入高速公路，此后每 104 步向西、向南各移动两格。

在它前面预先涂黑七格，再把这七格往远处挪一个周期的距离。为什么蚂蚁会多走 **220 步**，其中有 **116 步** 花在去程之外？[从作者引言读起](book/highway.pdf#page=4)，或者先[动手复算](#七格实验)。

**[读 PDF](book/highway.pdf)　·　[下载 Word](book/highway.docx)　·　[按章节查证据](guide/chapters.md)　·　[按专题找代码](guide/topics.md)**

<br clear="right">

## 从哪里开始

| 想看什么 | 阅读位置 | 配套资料 |
|---|---|---|
| 先看结论和未决问题 | [第 39 章](book/highway.pdf#page=565) | [新增论证与复现实例](guide/additions.md) |
| 为什么一段有限的路能代表无限多个位置 | [第 3 章](book/highway.pdf#page=28) | [穿越时序](research/advance/strips/WINDING.md) |
| 预算从 198 到 199，最迟入轨时间从 12,065 步变为无上界 | [第 6 章](book/highway.pdf#page=67) | [预算表与最优摆放](research/advance/budget/THEOREM.md) |
| 哪些证明方法无法把九位判据推广到八位 | [第 14 章](book/highway.pdf#page=199) | [局部势函数的限制](research/advance/compact-eight/THEOREM.md) |
| 给定缺陷数，至少要涂黑几个格子 | [第三部](guide/chapters.md) | [构造与反演](research/advance/prescribe/README.md) |
| 对比实验、证明和形式化的范围 | [第 37 至 38 章](book/highway.pdf#page=556) | [审计与复现说明](guide/reproduce.md) |

本书只按平移合并图形。在能放进四行四列方框的 57,856 种非空图形中，每一种的每个摆放都会入轨。固定任一至少为五的窗长，恰有 18 种图形能使缺陷数随平移无界。**任意有限初态是否必然入轨，仍是开放问题。** 全程九位合法这一充分条件涉及无限未来。

## 七格实验

在仓库根目录用 Python 3.10 或更高版本运行。这个例子只需标准库。

```sh
python -B research/output/seven.py 0
python -B research/output/seven.py 1
```

| 七格图形的锚点 | 最早永久入轨时间 | 五位缺陷数 | 十位缺陷数 |
|---|---:|---:|---:|
| (−42, −15) | 22,875 | 466 | 10,308 |
| (−44, −17) | 23,095 | 467 | 10,355 |

七格图形的编码为 `0x1176`。两次相减得到 220、1、47。程序重放这两张棋盘，第三章与第四章给出继续平移的归纳证明。更长的实验见[附录 E](book/highway.pdf#page=581)。

## 资料分区

| 目录 | 内容 |
|---|---|
| [book](book/) | 588 页专著（含[独页寄语](book/highway.pdf#page=588)）、可编辑 Word、TeX 源码、插图和构建脚本 |
| [guide](guide/) | [39 章索引](guide/chapters.md)、[42 个专题目录](guide/topics.md)、[证据层次](guide/reproduce.md)、[版本沿革](guide/history.md) |
| [research/advance](research/advance/) | 研究笔记、构造、专项计算、形式证明及[21 篇英文专题稿索引](research/advance/paper/README.md) |
| [research/data](research/data/) · [counts](research/counts/) · [tools](research/tools/) | 原始普查、分类计数与单点查询 |
| [research/formal](research/formal/) · [audit](research/audit/) · [review](research/review/) | 形式化、独立轨迹重放、173 项检查和逐项日志 |
| [research/analysis](research/analysis/) · [crosscheck](research/crosscheck/) | 三联格的早期独立工作，Node.js 和 C# 两套实现 |
| [research/output](research/output/) | 初版、综合研究稿、专题论文、补记和独立短程序 |

下载整个目录后，可直接打开 [index.html](index.html) 搜索章名和研究主题，也可离线运行[方框实验](research/advance/explorer/langton-lab.html)与[延迟阈值实验](research/advance/rank/lab/langton-thresholds.html)。网页版代码浏览器可能只显示 HTML 源码。

## 使用与分享

我们尤其欢迎任何能够推进一般高速公路猜想的工作，无论其最终结论是否支持本书的观点。

| 复用对象 | 许可 |
|---|---|
| 中文专著、专属图版与封面、中文研究稿、研究笔记 | [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt) |
| 英文论文及中英文共用科研图 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| 数据、枚举表和计算证书中仍可授权的部分 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt)，既有 CC0 继续有效 |
| Lean 形式证明源码 | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| 其他研究代码、交互网页程序、构建工具 | [MIT](LICENSES/MIT.txt) |

读者可委托打印店制作自用纸本。非营利团印、有偿翻译服务、原创科普、教学和研究节选见[专著附加授权](ADDITIONAL-PERMISSIONS.md)。本版未一般性授权商业出版或售卖整本书及其译本。

[许可说明与署名示例 · Licensing](LICENSE.md) · [逐文件清单](LICENSE-MAP.csv) · [第三方材料](THIRD_PARTY_NOTICES.md) · [既有授权](LICENSE-HISTORY.md)

## 署名与引用

建议引用为　群星．兰顿蚂蚁的高速公路：有限初态、缺陷与入轨．电子版第 1 版，2026 年 12 月．引用数据时可加上章号、文件路径与仓库提交号。[下载引用信息](CITATION.cff)

著者、主编、理论研究、数学证明、程序验证、编辑、校对、装帧设计均署名群星。研究资助为睦之星与祥之月。群星是本书使用的人工智能署名，研究和编校使用 OpenAI Codex。项目内复核的范围见[证明审计](research/review/AUDIT.md)。本书尚未经外部同行评审。书与专题稿共享研究成果，前人工作及读稿意见见书末参考文献与致谢。

---

*Langton’s Ant and the Highway — Finite Configurations, Defects and Highway Entry.* [English manuscripts](research/advance/paper/README.md) · [Reproduction notes](research/REPRODUCE.md) · [Lean certificates](research/formal/README.md)
