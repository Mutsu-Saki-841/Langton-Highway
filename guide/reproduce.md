# 核验与复现

[首页](../README.md) · [证明审计](../research/review/AUDIT.md) · [全套命令](../research/review/checks.txt) · [原始运行记录](../research/review/receipts.tsv)

## 从一张棋盘开始

在仓库根目录执行。Python 至少 3.10，保留断言，不加 `-O`。

```sh
python -B verify.py
python -B license_inventory.py --check
cd research
python -B review/check.py
```

第一行核对顶层 [SHA256SUMS](../SHA256SUMS) 中每个文件的原始字节，校验表本身除外。第二行在干净的发行目录中核对[逐文件许可清单](../LICENSE-MAP.csv)，包括压缩包内的记录和中英文共用图。额外放入未忽略的文件也会引起清单差异。进入 `research` 后，最后一个程序核对旧版 2,413 项散列、173 条命令和配套日志，再运行 12 个短例。以上命令仅依赖 Python 标准库。保留仓库根目录的 `.gitattributes` 可以避免检出时自动改变换行符。

此页其余命令均从 `research` 执行。Windows 和类 Unix 系统使用各自安装的解释器，必要时以 `python3` 替代 `python`。

## 选择要重复的计算

| 目标 | 命令 | 覆盖范围 |
|---|---|---|
| 查询组名 | `python -B review/check.py --list` | 列出 13 组常规核验 |
| 比较全域重放记录 | `python -B review/census.py` | 核对两份存档，未重新走棋 |
| 复核精确目标 | `python -B advance/prescribe/total.py 463 381969 --uniform --replay` | 重放四格见证。最低质量三或四仍未决 |
| 全部常规检查 | `python -B review/check.py all --jobs 4 --log run-all` | 173 项，含短例、部分长棋盘、记录比对和错误输入 |
| 重放指定小组 | `python -B review/census.py --prepare control-run` | 还原输入，测试 3×5 组 |
| 重新走完几何域 | `python -B review/census.py --rebuild replay-run --jobs 4` | 29 单元，约 1.73 万亿次棋盘更新，另需较长时间及临时空间 |

常规全组和重放需要支持 C++17 的编译器及 Node.js 18 或更高版本。没有 `c++` 命令时可传 `--cxx` 或 `--zig` 与可执行文件路径。日志和重放输出目录须为新目录。原始普查与独立重放分别见 [REPRODUCE](../research/REPRODUCE.md) 和 [audit](../research/audit/README.md)。

## 证明和程序各自检查了什么

- [九位判据](../research/advance/lean-nine/README.md)中主声明可按记录核对标准公理。另见[分类排除](../research/advance/lean-exclusion/README.md)和[半径、预算、并列](../research/advance/lean-radius/README.md)。形式化环境为 Lean 4.30.0。使用 `native_decide` 的部分需要信任编译器和原生运行环境。
- `review/check.py all` 不重新编译所有 Lean 模块，也不重做每次大型枚举。173 项中 20 项另有独立数值比较，其余依赖各程序列明的检查。重新执行原生计算需要从源码重建相应模块。
- 近端原始存档按图形汇总，不能据此宣称已对照每个位置的旧轨迹。原检查逐个位置重新走棋，再比较可用的汇总和极值见证。旧带六组中有三组沿用原存档。详见[逐项审计](../research/review/AUDIT.md)。
- 新书中 186 与 236 步的条件、预算上限和精确成本、单圈增量与全程总数分别在[增补索引](additions.md)列出。本次编书重新运行了常规核验和选定实例，没有新增探索性搜索。

## 重新排版

[书稿构建说明](../book/README.md)与数学复现相互独立。仅阅读本书不需要安装编译器。
