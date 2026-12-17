# 第三方材料与来源说明

项目的[许可说明](LICENSE.md)和[逐文件清单](LICENSE-MAP.csv)仅适用于本项目有权授权的部分。PDF 图版中的字体、Word 模板组件、引文及其他外部材料保留各自的权利和许可。单独提取这些部分使用时，请核对其来源和适用条件。

**Third-party notices.** The project licences cover only rights the project can grant. Embedded font programs, template components, quotations and other third-party materials retain their own terms. The notices below also apply to copies of these components in the archived documents.

## 研究来源与贡献

第一卷的[参考文献](book/src/references.tex)、[补充书目](book/src/sources-extra.tex)、[致谢](book/src/credits.tex)和[文献对照](research/literature.md)记录了原始出处、版本和读稿意见。下列几处特别容易与本项目的复算结果混淆。

| 来源 | 本项目中如何使用 |
| --- | --- |
| Hao Ke 的局部因子与质量估计、缺陷可达性研究 | [十位因子笔记](research/advance/local/BOUNDED.md)标明所用图结构和折叠思路的出处。[文献对照](research/literature.md)还注明了 116 步返回段的先例。 |
| imfinn 的三格长波、穿越记录与最小禁词 | [长波复算](research/advance/wave/wave.py)给出原工作版本及初始构造，独立重放 2,752 步行进段。[禁词枚举程序](research/tools/markers.py)由可行词重新生成结果，注明了用于对照的原禁词表。 |
| Ryan Blaumueller 的远端扰动分析、oliverboersma 的四阶方框检验 | [文献对照](research/literature.md)分别说明三阶方框的既有结论和四阶方框不同的初态限制。 |

外部论文、代码和数据库的链接仅用于定位来源。复用相应原作时，应查阅原作者或出版方给出的条款。

## 第二卷的研究来源与沿用材料

第二卷的[文献与版本说明](volume-ii/book/sources.tex)列出各项外部结果的原文和适用条件。[英文三格论文的核验与文献](volume-ii/paper/audit.tex)单列了任意两格的先行研究及本项目的双格输入。Hao Ke 的单格研究、imfinn 的双格定理和三格暂态构造均有各自的出处。第五部引用 Hao Ke 的单位对角位移定理，并列出 Aether-254 的相应形式化证明。第六部引用 Razborov 的通信复杂度下界和 OpenAI 的算术张量几何预印本，具体归约范围见[技术说明](volume-ii/tensors/ARITHMETIC.md)。这些引用不表示原作者已复核本项目。

本项目复用第一卷材料时，以[第一卷固定版本](https://github.com/Mutsu-Saki-841/Langton-Highway/tree/4b1a26ef7d2eab021ce38701e47ad6fef48ca326)为来源。

- 三格计算的五项输入包括 [gaps.py](research/advance/normal/gaps.py)、[pair_cover.py](research/advance/pair-audit/pair_cover.py)、[parents.csv](research/advance/pair-audit/parents.csv)、[children.csv.gz](research/advance/pair-audit/children.csv.gz) 和 [census.txt](research/advance/pair/census.txt)。前两项程序沿用 MIT，三份计算记录按[数据许可及既有授权](LICENSE.md)处理。
- [cap.c](volume-ii/record/cap.c) 从 [frontier.c](research/advance/compact-eight/frontier.c) 改写，[blocks.py](volume-ii/record/blocks.py) 沿用[第一卷程序](research/advance/compact-eight/blocks.py)。[扩展搜索脚本](volume-ii/connections/tree.py) 使用[第一卷有限转向搜索](research/advance/compact-eight/turns.c)。保留 [record/MIT.txt](volume-ii/record/MIT.txt)、[periods/MIT.txt](volume-ii/periods/MIT.txt) 以及源码中的许可声明。

**Volume II provenance.** The [bibliography](volume-ii/book/sources.tex) and [three-cell manuscript](volume-ii/paper/audit.tex) distinguish earlier work from the project’s own calculations. The five Volume I inputs retain their respective terms. The adapted search programs retain their MIT notices.

## PDF、Word 与图版

| 材料 | 来源与适用范围 |
| --- | --- |
| Bitstream Vera Sans 常规和粗体 | [绘图程序](research/tools/figures.py)及[专题图版程序](research/advance/paper/figures.py)读取 ReportLab 随附的 `Vera.ttf` 和 `VeraBd.ttf`。生成的部分 PDF 嵌有字体子集。下文保留 Bitstream 的完整版权及许可声明。 |
| Windows 字体 | 在专著 PDF 中可查到宋体、黑体、楷体、微软雅黑、Times New Roman 和 Consolas 的嵌入子集。文档嵌入与独立分发字体软件的权限有别，参见 [Microsoft 字体使用与嵌入说明](https://learn.microsoft.com/en-us/typography/fonts/font-faq#document-embedding)。重新排版时需在本机准备有权使用的字体。 |
| 第二卷及三格论文图文 | [第二卷排版](volume-ii/book/design.tex)和[三格论文](volume-ii/paper/three-black-cells.tex)指定 Times New Roman、Calibri 和 Consolas。[中文图版](volume-ii/book/plates.py)另读取宋体、微软雅黑及 Georgia。[英文插图程序](volume-ii/paper/figures.py)以 ReportLab 绘制。项目对成图的许可不包括字体软件的独立分发。 |
| TeX 字体 | 专著、论文和图版使用的字体包括 [Computer Modern](https://ctan.org/pkg/cm)、[Latin Modern](https://ctan.org/pkg/lm) 和 [AMSFonts](https://ctan.org/pkg/amsfonts) 系列。字体包的来源与许可见各自的 CTAN 记录。 |
| Word 默认模板 | [Word 构建程序](book/word.py)调用 `python-docx` 的 `Document()`。随书 DOCX 沿用了默认模板的若干组件，包括 `word/theme/theme1.xml`、`word/fontTable.xml` 和 `word/stylesWithEffects.xml`。字体表列出字体名称，文档包未附独立字体文件。下文保留 python-docx 的 MIT 声明。 |

## 构建与验证所需的外部软件

以下工具由使用者另行安装。项目对自编脚本的许可不替代外部软件的许可。

- [书稿构建说明](book/README.md)列出 Tectonic、TeX 宏包、Pandoc 和 [Python 依赖](book/requirements.txt)。其中 [图版裁切脚本](book/plates.py)调用 PyMuPDF。上游提供 [AGPL 和商业许可](https://pymupdf.readthedocs.io/en/latest/about.html#license-and-copyright)，将该依赖整合进其他软件或网络服务时请核对适用条件。
- [形式化复核](research/formal/README.md)使用 Lean 4 及其标准库。仓库中的 [Ant.lean](research/formal/Ant.lean) 导入 `Std`。[入轨证明](research/advance/lean-entry/README.md)列明可在不安装 Mathlib 的情况下复核。Lean 工具链的条款见 [Lean 4 项目](https://github.com/leanprover/lean4/blob/master/LICENSE)。
- [计算复现](research/REPRODUCE.md)、[Node.js 分析](research/analysis/README.md)和 [C# 交叉验证](research/crosscheck/README.md)各有独立的运行环境说明。[浏览器回归测试](research/advance/explorer/browser-check.cjs)另需 Playwright 和 Chromium 系浏览器。

## Bitstream Vera

以下声明取自 ReportLab 4.4.9 随附的 `reportlab/fonts/bitstream-vera-license.txt`。

```text
Copyright (c) 2003 by Bitstream, Inc. All Rights Reserved. Bitstream
Vera is a trademark of Bitstream, Inc.

Permission is hereby granted, free of charge, to any person obtaining
a copy of the fonts accompanying this license ("Fonts") and associated
documentation files (the "Font Software"), to reproduce and distribute
the Font Software, including without limitation the rights to use,
copy, merge, publish, distribute, and/or sell copies of the Font
Software, and to permit persons to whom the Font Software is furnished
to do so, subject to the following conditions:

The above copyright and trademark notices and this permission notice
shall be included in all copies of one or more of the Font Software
typefaces.

The Font Software may be modified, altered, or added to, and in
particular the designs of glyphs or characters in the Fonts may be
modified and additional glyphs or characters may be added to the
Fonts, only if the fonts are renamed to names not containing either
the words "Bitstream" or the word "Vera".

This License becomes null and void to the extent applicable to Fonts
or Font Software that has been modified and is distributed under the
"Bitstream Vera" names.

The Font Software may be sold as part of a larger software package but
no copy of one or more of the Font Software typefaces may be sold by
itself.

THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL
BITSTREAM OR THE GNOME FOUNDATION BE LIABLE FOR ANY CLAIM, DAMAGES OR
OTHER LIABILITY, INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL,
OR CONSEQUENTIAL DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF THE USE OR INABILITY TO USE THE FONT
SOFTWARE OR FROM OTHER DEALINGS IN THE FONT SOFTWARE.

Except as contained in this notice, the names of Gnome, the Gnome
Foundation, and Bitstream Inc., shall not be used in advertising or
otherwise to promote the sale, use or other dealings in this Font
Software without prior written authorization from the Gnome Foundation
or Bitstream Inc., respectively. For further information, contact:
fonts at gnome dot org.
```

## python-docx

以下声明取自 [python-docx 1.2.0](https://github.com/python-openxml/python-docx/blob/v1.2.0/LICENSE) 随附的 `LICENSE`。

```text
The MIT License (MIT)
Copyright (c) 2013 Steve Canny, https://github.com/scanny

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```
