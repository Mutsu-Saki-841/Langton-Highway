# 有限图形平移下兰顿蚂蚁的缺陷分类与极值

**历史版本 · 555 页综合研究稿第二版 · 2026 年 12 月**　以下页码和链接均指旧稿。请从[588 页专著](../book/highway.pdf)、[版本与勘误](../guide/history.md)或[中英文定理对照](../papers/COVERAGE.md)查现行文本。

直接打开 [离线审阅目录](START-HERE.html) 或 [中文总稿](output/pdf/langton-thesis-cn-review.pdf)。审阅目录可按章号、题名或核验主题查找，不需要网络服务。PDF 从封面起算共 555 页。正文另起页码，正文第 1 页是 PDF 第 16 页。

## 推荐的阅读入口

| 想先核对的内容 | 正文页码 | PDF 页码 |
|---|---:|---:|
| 读法、量词与主题跳转 | 前置页 III | [4](output/pdf/langton-thesis-cn-review.pdf#page=4) |
| 七格构造为何能无限复制 | 13 | [28](output/pdf/langton-thesis-cn-review.pdf#page=28) |
| 平移分类、几何最小值与十八种图形 | 21–22 | [36–37](output/pdf/langton-thesis-cn-review.pdf#page=36) |
| 整个未来九位合法时为什么能入轨 | 78 | [93](output/pdf/langton-thesis-cn-review.pdf#page=93) |
| 精确反演的已证范围与四格门槛 | 324 | [339](output/pdf/langton-thesis-cn-review.pdf#page=339) |
| 两次普查的比较粒度、形式化与修订 | 522–530 | [537–545](output/pdf/langton-thesis-cn-review.pdf#page=537) |
| 一页结论与未决问题 | 531 | [546](output/pdf/langton-thesis-cn-review.pdf#page=546) |
| 七格例子与半径门槛两侧复算 | 535 | [550](output/pdf/langton-thesis-cn-review.pdf#page=550) |
| 复现包使用说明 | 537–539 | [552–554](output/pdf/langton-thesis-cn-review.pdf#page=552) |

[逐章索引](review/INDEX.md)　·　[证明审计](review/AUDIT.md)　·　[中文可编辑源码](advance/thesis-cn/README.md)　·　[英文专题稿目录](advance/paper/README.md)　·　[极值交互页](advance/explorer/langton-lab.html)　·　[延迟阈值交互页](advance/rank/lab/langton-thresholds.html)

### 范围

- 方框分类固定形状，只作整体平移。允许几块图形改变相对距离时，部分方框界失效。锚点半径和所有黑格到原点的最大距离另作区分。
- 九位判据要求有限黑格初态的**整个未来**都合法。有限段观测不能排除以后再次出现异常。**一般有限初态的高速公路猜想仍未解决。**
- 在先给出窗长、再选择棋盘的约定下，总数至少为 137 时四格足够。首个仍未判定的输入为窗长 463、总数 381969，已知最少需要三格或四格。未决输入的密度不能解释成必须使用四格的频率。

## 复现

解压后进入含本文件的 `langton-three`。保留目录结构。以下命令从根目录运行，`python` 可按本机情况替换为 `python3`。请用 Python 3.10 及以上版本并保留断言。只执行默认检查不安装任何依赖。

~~~sh
python -B review/check.py
python -B review/check.py --list
~~~

第一行校验逐文件 SHA-256 和 12 个短例，第二行列出全部分组。单独的 [七格程序](output/seven.py) 可以脱离包运行。

~~~sh
python -B output/seven.py 0
python -B output/seven.py 1
~~~

两次的 `E, N5, N10` 应分别为 `22875, 466, 10308` 与 `23095, 467, 10355`。第一步的黑格坐标、条带穿越和永久尾直接从棋盘恢复。

### 按证据选择工作量

| 所需检查 | 命令或入口 | 依赖与边界 |
|---|---|---|
| 只查本版清单 | `python -B review/check.py files` | 只校验清单列出的文件，新增本地文件不影响结果 |
| 比较两轮完整重放记录 | `python -B review/census.py` | Python 标准库，核对 29 个单元的非运行环境字段和摘要 |
| 专题复核 | `python -B review/check.py local targets --jobs 2 --log check-local` | 示例选局部判据、精确目标，日志目录须为新目录 |
| 全部常规检查 | `python -B review/check.py all --jobs 4 --log run-all` | 173 条命令，需 C++17 及 Node.js 18+，包含大棋盘重放 |
| 重放小组并测试错误输入 | `python -B review/census.py --prepare control-run` | 独立还原输入，测试 3×5 组及汇总流程 |
| 重放 29 个单元 | `python -B review/census.py --rebuild replay-run --jobs 4` | 重新走棋，共约 1.73 万亿步，另需临时磁盘和较长运行时间 |
| 完整主程序与派生表重建 | [基础复现说明](REPRODUCE.md)、[独立重放](audit/README.md)、[短窗核验](audit/WINDOWS.md) | 新工作副本，须分开主程序与复核程序的输出 |
| Lean 证明 | [九位](advance/lean-nine/README.md)、[分类](advance/lean-exclusion/README.md)、[半径与预算](advance/lean-radius/README.md) | Lean 4.30.0，源码重建和原生计算另行执行 |

`--log`、`--prepare` 和 `--rebuild` 的路径均应尚不存在。运行程序默认寻找 `c++`，可传 `--cxx` 和可执行文件名，也可传 `--zig` 和 Zig 的可执行文件路径。全组核验用约束内的固定输入。`records` 只核验源码、依赖和记录，`all` 不会调用 Lean 或重做上游每一个大规模枚举。完整分类排除、形式化证明、数值见证、有限归约各自的覆盖范围见[审计报告](review/AUDIT.md)。

阅读核验结果可从[命令表](review/checks.txt)和[逐项执行记录](review/receipts.tsv)进入。程序输出中的 `PASS` 仅对应其检查对象。例如以下第一例的最低质量已证为三，第二例通过重放的是一个四格见证。

~~~sh
python -B advance/prescribe/total.py 297 381637 --uniform --replay
python -B advance/prescribe/total.py 463 381969 --uniform --replay
~~~

### 文件与版本

- [REVIEW-SHA256SUMS](REVIEW-SHA256SUMS) 覆盖本包内除自身以外的文件。完整 ZIP 和独立源码 ZIP 的 SHA-256 随交付文件另存。校验完整 ZIP 应在解压前比对包外摘要。
- 原版 [README.md](README.md)、[SHA256SUMS](SHA256SUMS)、[英文原稿](output/pdf/langton.pdf) 及原始核验数据保持原样。旧清单只覆盖原版文件。原版中文稿和当时的两份补记保存在 `output/pdf/langton-thesis-cn.pdf`、`output/langton-thesis-cn-source.zip` 和 `output/review-note/`。早期补记使用的充分界、局部论证与研究状态以当时为准。
- 第二版以 [中文总稿](output/pdf/langton-thesis-cn-review.pdf) 为主。21 篇英文稿按专题组织，有交叉覆盖，与中文稿共用研究成果。各专题的表、程序和证明放在 `advance/`。源码包已附图，无需先运行数学程序。未打包执行缓存和本机工具链。
- 本稿采用通用硕士论文体例，未填写个人或院校信息。研究使用了 OpenAI Codex，未经过外部同行评审，不作学位授予、正式发表或优先权声明。研究说明及读稿意见的归属在总稿末页。
