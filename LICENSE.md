# 《兰顿蚂蚁的高速公路》使用与署名

[逐文件清单](LICENSE-MAP.csv) · [专著附加授权](ADDITIONAL-PERMISSIONS.md) · [既有授权记录](LICENSE-HISTORY.md) · [第三方材料](THIRD_PARTY_NOTICES.md) · [English](#english)

两卷沿用同一套分类。第一卷保留 `book/`、`papers/` 和 `research/` 路径，第二卷集中在 [volume-ii/](volume-ii/README.md)。请先在清单中查找文件，再按要使用的具体内容核对下表。合法引用和其他依法无需许可的使用不受本声明限制。

| 复用的内容 | 本版授权 | 实际用法 |
|---|---|---|
| 中文专著的正文、编排、封面和专属图版，中文研究稿、专著 TeX 正文与研究笔记 | [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt) | 署名后可非商业分享、翻译和改编。个人代印、教学与科普等另有[附加授权](ADDITIONAL-PERMISSIONS.md) |
| 英文论文及其源码中的论文内容、配套科研图、两种语言共用的科研图、原创导航与引用信息 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | 允许商业复用，包括依许可汇编、翻译和发行英文论文 |
| 实验数据、枚举结果、日志、表格与计算证书中仍有权授权的部分 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | 可商用。纯事实和先前已有效适用 CC0 的部分仍可自由使用，鼓励注明出处 |
| Lean 形式证明源码及 Lean 示例 | [Apache-2.0](LICENSES/Apache-2.0.txt) | 可商用。分发时随附许可，保留适用声明，修改过的文件须显著说明改动，按第 4 条处理已有 NOTICE |
| 其他原创程序与示例、测试、生成图表的程序、构建和排版工具、交互网页代码 | [MIT](LICENSES/MIT.txt) | 可商用。分发副本或软件实质部分时保留版权和许可声明 |

## 两卷之间怎样复用

- [第一卷](book/highway.pdf)与[第二卷](volume-ii/output/pdf/volume-II.pdf)的中文书稿及专属图版均适用 CC BY-NC 4.0 和[专著附加授权](ADDITIONAL-PERMISSIONS.md)。[三格英文论文](volume-ii/output/pdf/three-black-cells.pdf)沿用英文稿的 CC BY 4.0。论文与书中出现相同的数学结论，不改变各自文字的许可。
- 两卷的导航、引用元数据、第二卷的[复核指南](volume-ii/VERIFICATION.md)和[补充数据清单](volume-ii/SUPPLEMENT.tsv)适用 CC BY 4.0。证明笔记的叙述文字与其中的程序、表格、证书分别处理。例如第二卷 [Lean 源码](volume-ii/kernel/)适用 Apache-2.0，[三格复算程序](volume-ii/triples/all/)适用 MIT，同目录中的计算记录按数据处理。
- `LICENSE-MAP.csv` 覆盖仓库内文件。另行打包的 `volume-ii-data.zip` 按 [SUPPLEMENT.tsv](volume-ii/SUPPLEMENT.tsv) 逐项列出校验值、字节数、还原路径与许可。`python -B license_inventory.py --check` 同时核对已还原的数据，完整性检查见[复核指南](volume-ii/VERIFICATION.md)。阅读包、证明包中的同一材料沿用原有许可，包内第一卷输入和随附声明保留其原有条件。

## 复合文件与相同材料

- 整本 PDF、Word 和中文书稿的非商业许可不覆盖可分离的代码、另行开放的图及第三方内容。书中的 Lean 片段随 Lean 许可，Python 等程序随 MIT。生成页面或插图的程序与它生成的作品分开授权。
- 第一卷和英文论文共用的 88 组科研图适用 CC BY 4.0，包括清单标明的中英文标注版本。例如[中文图](book/src/corners.pdf)和[英文稿所用图](research/advance/paper/corners.pdf)可单独复用。第二卷的三组双语图也适用 CC BY 4.0，标注与布局有别。此项不改变相邻中文段落、书籍版面和专属图注的许可。

| 第二卷科研图 | 中文版 | 英文版 |
|---|---|---|
| 展开条带与第三格的位置 | [split.pdf](volume-ii/book/fig/split.pdf) | [one-mark.pdf](volume-ii/paper/one-mark.pdf) |
| 两个截面之间的复制 | [join.pdf](volume-ii/book/fig/join.pdf) | [two-cut.pdf](volume-ii/paper/two-cut.pdf) |
| 三格轨迹 | [three-orbit.pdf](volume-ii/book/fig/three-orbit.pdf) | [three-orbit.pdf](volume-ii/paper/three-orbit.pdf) |

- 从网页、数据压缩包、源码包或笔记中提取材料时按成员及内容判断。清单的 `path` 为相对路径，`!/` 后为包内成员，`sha256` 核对该项字节，`basis`、`related` 和 `notes` 说明依据、关联及例外。清单自身与根校验表不相互散列，按原创导航信息处理。许可正文及权利声明保留各自原义。
- 本项目只能授予相应权利人有权授予的部分。数学事实、思想与公有领域材料不会因清单产生新的权利。第三方字体、模板、引文及依赖保留[原有条件](THIRD_PARTY_NOTICES.md)。既有有效授权继续适用，详见[版本记录](LICENSE-HISTORY.md)。

## 如何署名

分享受 CC 许可的材料时，请在合理位置保留适用的署名、来源、版权及免责等声明，附对应许可链接，标明改动并保留已有修改说明。可从以下示例起草，按实际引用的文件修改。群星是本项目的人工智能作品署名。授权限于相应权利人依法可处分的权利，署名不表示作者、资助方或权利人认可后续作品。

> 群星，《兰顿蚂蚁的高速公路：有限初态、缺陷与入轨》，电子版第 1 版，2026 年 12 月。研究资助为睦之星与祥之月。[项目来源](https://github.com/Mutsu-Saki-841/Langton-Highway) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。节选自第 6 章，已译为英文。

> 群星，《兰顿蚂蚁的高速公路》配套科研图 [corners.pdf](https://github.com/Mutsu-Saki-841/Langton-Highway/blob/main/research/advance/paper/corners.pdf) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。已更改配色。

> Qunxing (群星), [Langton’s Ant with Three Arbitrarily Placed Black Cells](volume-ii/output/pdf/three-black-cells.pdf), December 2026. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figure [one-mark.pdf](volume-ii/paper/one-mark.pdf), unchanged.

依法需要许可且超出上述授权的商业出版、收费发行或其他使用，请先取得相应权利人的书面授权。对旧版已经有效授予的权利，此项说明不追加条件。

## English

Use the [file inventory](LICENSE-MAP.csv) for repository files and the [supplement inventory](volume-ii/SUPPLEMENT.tsv) for the separate Volume II data archive. Each licence applies to its own components. Both Chinese volumes, their distinctive design and artwork, Chinese drafts and research notes use [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) with [additional permissions for the books](ADDITIONAL-PERMISSIONS.md). English papers including the [three-cell manuscript](volume-ii/output/pdf/three-black-cells.pdf), their research figures, shared figure variants, original navigation metadata and any remaining protectable rights in datasets and computational records use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Commercial collections of the English papers are permitted under that licence.

Credit 群星, link to the source and relevant CC licence, retain required notices and indicate changes. Original Lean code is under [Apache-2.0](LICENSES/Apache-2.0.txt). Other original software is under [MIT](LICENSES/MIT.txt). These distinctions apply inside documents and archives. Follow the respective software licence when redistributing code. [Prior grants and effective CC0 dedications](LICENSE-HISTORY.md), statutory exceptions and [third-party rights](THIRD_PARTY_NOTICES.md) are unaffected. For uses requiring permission beyond these grants, obtain prior written permission from the relevant rights holder.
