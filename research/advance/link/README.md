# 两块有限初态与旧带返回

中文总稿第三十三、三十四章。所有坐标文件都按最初在原点朝北的笛卡尔坐标给出，每行两个整数。文中的参考系是旋转前的 F=x+y、D=x−y。每张棋盘只含有限多个初始黑格。构造中移动一部分，不能代入固定图形的方框上界。

## 三个入口

从本目录运行，保留相邻的 [旧带词表](../five-other/narrow/cycles/TEN.md) 和 [重构程序](../reconstruction/README.md)。正常运行只用 Python 3.10 以上版本标准库。

~~~sh
python -B fast.py 12 148 9 5 6 10 45
python -B twins.py 0,1 2 5 6 10 45 --save left.txt
python -B twins.py 1,0 2 5 6 10 45 --save right.txt
python -B price.py 15111 6 10 --h 15
~~~

第一条查询 h,n,t，t 表示把多少个转角从 Q 换成 R。两条 `twins.py` 查询的是编码与完整回返次数。两张棋盘均有 3946 个黑格、半径 401、E=247333、N5=3623、N6=7731。第四条用入口处的短词补足精确的五位目标。`--save` 仅在用户给定文件名时写出坐标，示例请在工作副本运行。

## 从首访格重放

下面的 C++ 程序从坐标出发，逐步读格而不导入构造代码。命令适用 POSIX，Windows 可将 `c++` 改为 `zig c++`，将可执行文件路径改为 `./replay.exe`。无参数的 Python 检查和加 `--replay` 的实际走棋检查是两个不同层次。

~~~sh
c++ -std=c++17 -O3 replay.cpp -o replay
./replay left.txt 247333 3623 7731
python -B law.py
python -B turncheck.py --replay ./replay
python -B mixed.py --replay ./replay
python -B attach.py --replay ./replay
python -B price.py --replay ./replay
python -B compact_counts.py --replay ./replay
python -B residues.py --replay ./replay
python -B slots.py --replay ./replay
python -B verify.py --direct --replay ./replay
~~~

最后一条还要重放四个较大算例，最长的单例超过 28 亿步。缩小检查可用 `python -B verify.py --hashes`，只重建种子并读取存档。脚本的 `PASS` 说明相应的有限检查通过。推广到无穷参数还需要正文的接缝、带分离和行日志论证。

|文件|核对内容|
|---|---|
|[fittings.py](fittings.py)、[fast.py](fast.py)、[turncheck.py](turncheck.py)|单格改道、阈值两侧及任意窗长，125 个直接重放样例|
|[twins.py](twins.py)、[mixed.py](mixed.py)|弱分拆的行历史、转角长度和完整缺陷谱，215 个直接重放样例|
|[attach.py](attach.py)|三元组编码、长子词频数、前接有限桥的例子|
|[price.py](price.py)|入口补足和逐目标的分离尺度|
|[compact_counts.py](compact_counts.py)、[residues.py](residues.py)、[slots.py](slots.py)|先前构造的核查、补余数与局部替换样例|
|[sevenfold.py](sevenfold.py)、[verify.py](verify.py)|基础块与单条带两族、四份大例及 SHA-256|
|[construction.py](construction.py)、[law.py](law.py)|公共位姿运算和较早的四段构造，见 [GROWING.md](../five-other/narrow/cycles/GROWING.md) 与 [CHECK.md](../five-other/narrow/cycles/CHECK.md)|
