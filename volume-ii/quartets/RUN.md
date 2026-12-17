# 四格主项的分级复核

[计数与缺陷](FOUR.md) · [入轨和九位缺陷的联合分布](JOINT.md) · [全窗长谱](SPECTRA.md) · [环词秩](../tensors/PHASES.md)

在第二阶段目录运行。Python 3.11 或以上，标准库。全量轨道重放另需 C++17。这里的 `--jobs 1` 每次只用一个工作进程。步骤依次执行。若脚本异常退出、文件缺失或只运行部分分片，不能跳过异常继续引用全量结论。

## 一分钟内可开始的核对

~~~text
python -B quartets/plan.py
python -B quartets/volume.py 96 1
python -B quartets/joint_proof.py
python -B quartets/powers.py 5 6 9 21 66
python -B quartets/recovery.py --quick
~~~

1. [plan.py](plan.py) 从[三格主表](../triples/table.txt)导出 13,759 个基点，核对原表摘要。
2. [volume.py](volume.py) 查询 $X\ge96,Y\ge1$ 的极限概率，约为 0.00013849030553446783。参数接受整数和分数。两项都取零应为 1。
3. [joint_proof.py](joint_proof.py) 直接检查两张有理数表的整个联合分布相同，并检验支撑、上端单形与边际尾公式。预期最后为 `OK`。见[逐项记录](joint_proof.txt)。
4. [powers.py](powers.py) 在四条最短根上重新算循环缺陷。对九位要与[五行权重表](law.txt)相等。这里读取已保存的环词归类。
5. [recovery.py](recovery.py) 在真实棋盘上重放两个基点。删除 `--quick` 可加测多组位移。加 `--big` 还可重放九位数相同、五位数不同的两对大例子，见[输出](recovery.txt)。

## 核对已存档记录

~~~text
python -B quartets/run.py
python -B quartets/patch.py
python -B quartets/replay.py
python -B quartets/area.py
python -B quartets/joint.py
~~~

[主程序输出](records/)有 128 片。第一条的 `Additional checks needed` 指 32 个未直接闭合的四格根，须紧接第二条。第二条用显式栈验证每个根如何分出余数类，共 944 个通过节点，只有一个正的起点平移。第三条检查[129 片独立重放记录](curves/)与主表、补表之间的逐行对应和统计关系。第四条重建四次体积 $2804307/1280$ 和九位边际分布。第五条重建 209 行联合分布，逐字核对文本，结果见 [summary.txt](summary.txt)。

只有这些 Python 命令时，已检查数据结构、依赖、划分以及统计推导，没有重走每一条轨迹。若需从给定基点验证轨迹，使用下一节。

## 重放轨迹与从头生成

在一个独立的本地副本中建立空的 `bin`、`fresh` 两个目录。下列输出名保留 `.exe`，在非 Windows 主机上也可如此命名。若已有 `bin`，请使用另一处空输出目录并相应更换命令中的路径。

~~~text
g++ -std=c++17 -O3 quartets/bulk.cpp -o bin/four.exe
g++ -std=c++17 -O3 quartets/patch.cpp -o bin/patch4.exe
g++ -std=c++17 -O3 quartets/cross.cpp -o bin/checkfour.exe
g++ -std=c++17 -O3 -DEMIT_RINGS quartets/cross.cpp -o bin/rings.exe
python -B quartets/plan.py bin/trio.txt
~~~

**已有档案的独立轨迹重放。** 可单独运行以下命令。第二条的 `--compare` 强制重新计算已有文件，匹配后保留原文件。

~~~text
python -B quartets/patch.py --exe bin/patch4.exe
python -B quartets/replay.py --exe bin/checkfour.exe --compare --jobs 1
python -B quartets/powers.py --exe bin/rings.exe 9
python -B quartets/recovery.py bin/checkfour.exe --big
~~~

[第二实现](cross.cpp)从时间零重新走格，按坐标与首次接触顺序检验父子关系、遗漏、永久尾和各个接缝，重建每个完整环的词、净层移、九位增量和标记点。常规重放包含 13,759 条父轨迹、447,634 个初始子样本和 944 个细分子样本，共 115,078,202,108 步。初始 32 个未闭合的子样本计入轨迹开销，不计入 448,546 个通过的四参数族。环词模式只抽取含非标准环的 5,274 个族，核对最短根、权重和未压缩内容。

**从空目录重新搜索。** 对照原文件时请比较解压后的文本或下表摘要。搜索使用已有分片作为断点，只有从空输出目录开始才是全新计算。

~~~text
python -B quartets/run.py --dir fresh/records --run bin/four.exe --plan bin/trio.txt --save fresh/exceptions.txt --jobs 1
python -B quartets/patch.py --dir fresh/records --out fresh/residues.txt --make --exe bin/patch4.exe
python -B quartets/replay.py --dir fresh/records --curves fresh/curves --patch fresh/residues.txt --exe bin/checkfour.exe --jobs 1
python -B quartets/area.py --dir fresh/records --patch fresh/residues.txt --table fresh/law.txt
python -B quartets/joint.py --dir fresh/records --curves fresh/curves --patch fresh/residues.txt --out fresh/joint.txt --pulling fresh/pulling.txt
~~~

`powers.py` 的轨迹来源固定为自身同级的 `records` 和 `residues.txt`。若要把它用于新档案，请在新的副本内让这两个路径指向新文件，并先核对补表。默认不加 `--write` 时只与现有四条环词和权重比对。

## 五周标记

[数学说明](JOINT.md#2两个变量如何同时线性化)给出一般证明。各条带先复制到能够在每个环中看见连续五周的层数。第一层算一份，故增加层数为 `cap-1`。在每个环上找一个标记周，其前后各有两个完整的相同周。若标记周完全在末次失配之前，就把这一周的长度计入入轨时间斜率。若已在标准尾的内部，程序检查这确为标准周期幂。两个条件均不满足就拒绝该证书。所存记录依次是群号、子号、标记样本的 $E,N_9$、四个层数、四个入轨时间增量。程序另外比较一层基点按斜率外推的数值与标记样本，观测差均为零。正文只在层数达到标记门槛时使用入轨时间的仿射公式。

## 核对值

摘要为 SHA-256。文本使用 LF。主表和重放记录的汇总是按分片顺序连接各解压文本的二进制摘要，再求一次 SHA-256。重放记录还包括与输入绑定的首行。

| 对象 | 摘要 |
|---|---|
| 三格基点输入 | `0e598ed44c164c60d8ed630d2cdf3fbf406060c8afd68126efb708cf54e71971` |
| 主表汇总 | `445208df50a7607c0ad100d2f32984bdf09f8a58be17fc2f2dda0d5281ee16b1` |
| 余数补表 | `4c100c923ca4ccb105fc48fccc94842fbd81b4a5011605e6de423403af1a5931` |
| 重放汇总 | `df18dec9ccb3afa2fe3b7bc6f09f7979488e8e0700839e8960e459817c139f84` |
| 四环与权重，解压后 | `a975eed39fa2cec63390f78d8261c82e8aff844965f35e00af53a950fd02a246` |
| 九位边际 | `56a2ce8614b2e3f72d5526eb9b3589462df43935cef4bdd9966871decfab27ef` |
| 联合表，209 行 | `1633993ef9c02a7c57cb34531faa4fc532f0ec2b956a4aa528cb6c5583325b57` |
| 联合表，139 行 | `9140802b39cda1d4c4fa962278eace7810569d0aa33055bb5b0757622ac931f3` |
