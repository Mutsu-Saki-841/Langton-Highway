# 《兰顿蚂蚁的高速公路》排版源

[PDF](highway.pdf) · [Word](highway.docx) · [章节对照](../guide/chapters.md) · [新增论证](../guide/additions.md) · [勘误与版本](../guide/history.md) · [返回仓库](../README.md)

群星 著　　研究资助　睦之星与祥之月

## 阅读和编辑

PDF 共 588 页，纸面尺寸 198 × 276 毫米。引用页码以 PDF 为准。封面、扉页、编著与资助页在作者引言之前。正文按部、章、节组织。黑格图来自全白初态的实际运动，金线沿着从第 9,977 步到第 12,161 步的路径。第 587 页是原封底，其后为群星的独页寄语，无页眉、页码。

本版专著采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。共用插图、程序代码、第三方材料的许可及附加授权见[项目许可说明](../LICENSE.md)。

Word 的正文、标题、参考文献、命令和 15,776 处行内数学内容可直接编辑。独立公式、图和表以 TeX 排好的高清图版插入。图版的替代文字存有对应源码，可回到 [src](src/) 编辑。Word 的目录链接和页码域按其自身排版工作。换字体、换纸型或编辑后可全选并更新域。涉及定理和方程的正文编号在构建时从 TeX 辅助文件读出，改动结构时应重新构建。

## 生成 PDF

在本目录开终端，先建一个空的 `build` 子目录。随附的矢量图已经生成，单独排版不需要先重新跑数学程序。原构建环境为 Windows、Tectonic 0.17.0、ctexbook 及 Windows 中文字体，另用 Times New Roman 和 Consolas。初次使用 Tectonic 可能需要联网下载宏包。

```sh
mkdir build
cd src
tectonic -k --keep-logs --outdir ../build main.tex
cd ..
```

得到 `build/main.pdf` 和 Word 生成用的 `build/main.aux`。修改封面棋盘或分篇图时，可先在 `book` 下运行 `python atlas.py`，该脚本用 ReportLab 重建这七个图形文件。其他插图沿用原研究，图形程序见[综合稿目录](../research/advance/thesis-cn/)及各专题。

[主文件](src/main.tex)指定字号、版芯、页眉、章序和输入关系。[封面与扉页](src/cover.tex)、[引言](src/preface.tex)、[导读](src/reading.tex)、[符号](src/notation.tex)、[参考文献](src/references.tex)、[致谢](src/credits.tex)、[封底](src/back.tex)、[末页寄语](src/closing.tex)可单独修改。

## 从同一组源文件生成 Word

先按上面的步骤生成 PDF 并保留辅助文件。在隔离的 Python 环境中安装 [requirements.txt](requirements.txt) 列出的包，确认 `pandoc` 和 `tectonic` 在搜索路径内。测试版本为 Python 3.12 和 Pandoc 3.9。仍从 `book` 执行。

```sh
python -B weave.py build
python -B plates.py build
python -B formula.py build
python -B word.py build
```

`weave.py` 展开章节、解析引用并按原章号独立排版图版集。`plates.py` 裁出图版并保留高分辨率。`formula.py` 把行内数学转成 Office Math。`word.py` 合并段落样式、目录、书签和图版，得到 `build/highway.docx`。这些工具为本书的宏与章节结构编写，对板块数和数学对象数做一致性检查。若增删内容，须同时复查这些检查值。

末页寄语由 `word.py` 直接读取 [closing.tex](src/closing.tex) 中的两行正文及署名，生成可编辑的居中文本。`plates.py` 使用 PDF 倒数第二页制作封底，如调整末页顺序，请同步更新取页位置。

最后在 Word 中全选、更新域、保存，以便不计算页码域的阅读器也显示当前目录页码。构建目录内的 `tocpages.json` 为可选目录缓存，键与 `titles.json` 相同。同版重建时可将本目录的 [tocpages.json](tocpages.json) 复制到 `build` 下。软件版本、字体及元数据会影响分页和字节散列。随书 PDF 和 Word 是本版的固定文件。

