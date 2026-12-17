# 不同格点与接触数的复核次序

群星　｜　[接触数六项](README.md) · [第五次接触](ARRIVAL.md) · [稀有情形](DENSE.md) · [三个方向](DIRECTED.md)

从第二阶段目录运行，Python 3.11 或以上的标准库、C++17。命令按顺序执行，每个计算程序单进程。附表数值都是原始圆整前的精确整数或有理数，文中的近似小数另有标注。全套没有做 Lean 形式化。

## 1　先看精确结果

~~~sh
python -B contact/law.py 1/10 1/2 1 2 4
python -B contact/arrival.py 11 20 33 99
python -B contact/front_audit.py
python -B contact/flight.py
~~~

第一条的自变量是 $m/R$，内部会除以 4。它由 [73 组非负权重](volumes.txt) 计算所有差商，和 [66 行系数表](rates.txt) 作逐字节比较，另用单形上的齐次多项式核验各维八个矩，输出见 [law.txt](law.txt)。其中 `success lower estimate` 仅用[单个三方向模型的指数下界](FLIGHT.md)且给出近似小数。第四条把三个起始方向合并，给出更强的有限项下界。它另核对每次积分的微分方程、出界值与中线连续性，最后用向外舍入的有理区间给出下界乘 $10^{12}$ 后向下取整的值。可用 `--save new-terms.txt` 另存系数，与 [terms.txt](terms.txt) 对照。

第二条的自变量是新格编号除以 $R$，和 $m/R$ 无关。它核对各维末段为常数，读出首末端点、前两个矩与分位数。第三条比较两套板条记录，并用十几次入射重现 $9\cdot7-25=38$ 的等号例。上述命令均应以 `OK` 结束。

## 2　有限几何与转向

~~~sh
python -B contact/one.py
python -B contact/monotone.py
g++ -O3 -std=c++17 contact/front.cpp -o front
g++ -O3 -std=c++17 contact/front_check.cpp -o front_check
./front 9 1
./front_check
~~~

在 Windows 下用相应的 `.exe` 文件。前两个脚本读取 [check.py](../tensors/check.py) 的标准词、方向及逐词解析函数，从全白起点找出 22 个首访偏移，并核查 21 种可重复的扰动。输出分别在 [one.txt](one.txt) 与 [monotone.txt](monotone.txt)。第一步还核对整体半面接合的两个截面，没有凭长时间看似周期直接接受。

两个 C++ 程序分别重新生成 [front.txt](front.txt) 与 [front_check.txt](front_check.txt) 的数字，核对逐层的形状数、最远列、13 项亏空及末行 `closed 9/1 guard 13`。若只运行 `front_audit.py`，读到的是已附的输出，有限搜索没有重新执行。

## 3　从四格分片重建首访费用

重建前置表见[三格](../triples/THREE.md)与[四格](../quartets/RUN.md)。本节读取 `triples/table.txt`、`quartets/records/` 和 `quartets/residues.txt`。先核对已有记录，无须模拟。

~~~sh
python -B contact/meter.py
python -B contact/law.py --records contact/records
~~~

[meter.py](meter.py) 按各维度的输入排序重建每份基点的坐标、首触时刻、终点、方向和带参数。每份记录的首行核对输入摘要，末行核对行数和步数。第二条命令重建 [volumes.txt](volumes.txt)，使用 1,963 种加权分组，在每个相容单形顶点核查 (2) 的截断项与符号，比较权重表、系数和各阶矩。输出见 [verification.txt](verification.txt)。

要从坐标开始实际重放，执行

~~~sh
g++ -O3 -std=c++17 contact/meter.cpp -o meter
python -B contact/meter.py --exe ./meter --compare
~~~

或将 `--compare` 改为 `--out new-contact-records`，写入空目录，再给 `law.py --records` 指向该目录。省略 `--compare` 且目录中已有对应记录时会读取缓存。全重放需要较长时间。

| 维数 | 代表数 | 实走步数 |
|---:|---:|---:|
| 2 | 506 | 63,347,643 |
| 3 | 13,759 | 2,909,013,981 |
| 4 | 448,546 | 112,154,822,317 |

按输入顺序将各份解压记录的 SHA-256 二进制摘要连接后再取 SHA-256，应为

~~~text
b81eda6f5191a60f8f911e84ae0d01dc3d6eb3c2cdb305fc3209c158390c9aa7
~~~

[meter.cpp](meter.cpp) 给每格保留当前颜色和已读标志。轨迹重放至指定时刻，检查种子第一次读的顺序、尾词及各带侧别。每行头部是序号与永久尾所在高侧掩码，后续每四个数是带编号、其他带高侧掩码、总不同格数、末次接触以前的不同格数。最后一项只用来交叉核对汇总式。四格伸展证明没有逐份核对每一格相对于第四次接触的先后，故**全程概率用第三项，第五次接触用停止计数恒等式**。不靠第四项证明任一极限。永久入轨和多带可复制性仍以相应的上游证书为据。

## 4　入轨概率下界的逐层复核

在根目录执行。以下命令先读取随附的组合计数表，重算几何、系数或数值中的相应一层。可以逐条执行，全部单进程。三个积分脚本的输出文件放在当前目录，避免覆盖原表。

~~~sh
python -B contact/bends_audit.py
python -B contact/bends.py --save check-simple.txt
python -B contact/junction.py
python -B contact/routes.py
python -B contact/routes.py --example comb --scale 800
python -B contact/bends_audit.py --transverse
python -B contact/transverse.py --save check-crossing.txt
python -B contact/hairpin.py
python -B contact/fold_audit.py
python -B contact/fold.py --save check-return.txt
python -B contact/gain.py
~~~

* `bends` 的三向部分与输运方程逐项核对，含四向的直接枚举复查到 7 次转弯。对照 [simple-summary.txt](simple-summary.txt) 与 [simple.txt](simple.txt)。
* `junction` 列八种局部读词摘要。其后两个例子从原点真跑，分别重放 [3,887,922](routes.txt) 和 [6,932,810](comb.txt) 步。`transverse` 把有交部分和无交部分分开核对，直接几何复查到 7 次转弯。对照 [crossing-summary.txt](crossing-summary.txt) 与 [crossing.txt](crossing.txt)。
* `hairpin` 给出第 72 号初黑的两趟接合记录，[核验表](hairpin.txt)末尾含转向权数。`fold_audit` 用另一种格点判交和增维积分复核 0 至 6 次主线转弯。`fold` 在已附的全表上重算至 10 次。对照 [return-summary.txt](return-summary.txt) 与 [return.txt](return.txt)。在 $m/R=1$ 这一行，乘 $10^{12}$ 向下取整应为 **931414185989**。
* `gain` 做[折返指数](GAIN.md)里的有理数不等式检查，含水平、垂直符号的有限递推。转弯率、积分与比较原理见正文。`bridge.py` 可核对[定向桥](BRIDGE.md)的一组常数。[另一条 16 腿分块路线](PIECES.md)另有单独的重建命令。短环手算和可重复的桥不依赖那张大表。

若要重新做组合枚举，可在空输出目录执行下面的编译和运行。`CXX` 指能编译 C++17 的编译器。示例在根目录运行，输出名不与源表重合。Windows PowerShell 旧版可用 `| Set-Content -Encoding ascii 文件名` 代替重定向，防止写为 UTF-16。各程序输出均为 ASCII，比较时统一换行。请按顺序运行，末尾两项较耗时。

~~~sh
g++ -O3 -std=c++17 contact/bends.cpp -o bends
g++ -O3 -std=c++17 -DTRANSVERSE contact/bends.cpp -o transverse
g++ -O3 -std=c++17 contact/fold.cpp -o fold
./bends 12 > check-bends.txt
./transverse 10 > check-transverse.txt
./fold 10 > check-fold.txt
python -B contact/bends.py --table check-bends.txt
python -B contact/transverse.py --table check-transverse.txt
python -B contact/fold.py --table check-fold.txt
~~~

`check-bends.txt`、`check-transverse.txt` 分别和 [bends.txt](bends.txt)、[transverse.txt](transverse.txt) 比较；第三份与 [fold.txt.gz](fold.txt.gz) 解压后的内容比较。每层的合并默认读取上一层随附的精确系数，不能只凭最后一个整数断定上游表均已复算。

## 5　提高白板条的每列下界

~~~sh
g++ -O3 -std=c++17 contact/strip.cpp -o strip
./strip 4
~~~

输出须以 `closed 4 width 24` 结束，[weak4.txt](weak4.txt) 记录完整使用量。默认缓存有 $2^{21}$ 个槽位，约 384 MiB，另需旧层及运行栈。若要对照更低价格可运行 `./strip 0` 和 `./strip 7`。`OPEN` 表示有未闭合分支或越过保护值。较高价格的试算没有用于结论。见[板条证明](STRIP.md)。

## 6　转弯、支线和不可分段

~~~sh
python -B contact/renew.py
~~~

[程序](renew.py)的四项有理余量见 [renew.txt](renew.txt)。预期以 `all bounds OK` 结束，分别用于[单段的指数尾](RENEWAL.md#2不可分桥的费用)及[折返密度](RESPONSE.md)。这里只检验不等式中的算术。解析更新方程、伸缩等式及极限分布需要阅读相应的证明。
