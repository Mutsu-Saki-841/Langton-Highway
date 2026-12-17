# 走得多远，要为黑格等多久

群星　第二次高速公路攻关　[新列的幂次估计](power.md)与[向东进入空白区](empty.md)的合用

## 1　主要结论

固定任一有限初态，假设**没有平移尾**。取 $R(T)=\max_{0\le t\le T}\|P_t-P_0\|_\infty$，$\ell=\log\log T$，默认自然对数。定义

$$
       c(t,T)=\#\{z:[t,T)\text{ 内第一次读到 }z\text{ 时读黑}\},
       \qquad\mu(t)=c(t,\infty).
$$

$\mu(t)$ 是读色前还会被访问的黑格数。以下只用已经看完的一段读数计算活动量，允许截断时漏掉尚未发生的回读。没有窗口合法性假设。

以 $D$ 表示把[平移速度](speed.md)与[逐线倍增](doubling.md)合用的穿越系数 $(s+2)/\log 2$。[新列的入射界](../periods/ADMISSIONS.md)给出 $D=54/\log2$。若只使用[纸笔计数](doubling.md#5速度形状与活动量)，全篇可独立取 $D=4/\log2$。

**定理一，活动量紧就有更严格的减速。** 对任意趋于无穷的时间子列，如果

$$
        \lim_{M\to\infty}\limsup_T
        \frac1T\#\{t<T:c(t,T)>M\}=0,
$$

那么在同一子列上

$$
                  \boxed{\displaystyle R(T)=o\!\left(\frac{T}{\log\log T}\right).}
                  \tag{1}
$$

用 $\mu(t)$ 代替 $c(t,T)$ 的条件也足够。如果只知活动量有固定上界，可用更强的[幂次减速](power.md)。

**定理二，平均活动量。** 对任何固定 $p>0$，记

$$
        A_p(T)=\sum_{t=0}^{T-1}
           \min\{c(t,T),\log_2\log T\}^{p}.
$$

则

$$
 \boxed{\displaystyle
 R(T)\ell^{p+1}\ \le\
       \frac{(p+1)(\log 2)^p}{D}\, A_p(T)+o(T+R(T)\ell^{p+1}).}
 \tag{2}
$$

特别地，若沿某一子列 $\limsup_T T^{-1}\sum_{t<T} c(t,T)=a<\infty$，则

$$
 \limsup_T\frac{R(T)(\log\log T)^2}{T}
                 \le\frac{2\log 2}{D}\, a .
$$

这允许活动量任意大，只限制它在时间上的平均。$p=1$ 时未截顶的和还有一个直观算法。每一次读白写黑、下次在 $v<T$ 读黑，若写入时刻是 $u$，就记 $v-u$。初黑首次在 $v<T$ 被读时记 $v+1$。全部相加正好等于 $\sum c(t,T)$。截至 $T$ 还没有等到的下一次黑读完全不计。

**定理三，接近双对数速度时的代价。** 若沿某个子列有 $R(T)\ell/T\to r>0$，则对任意固定 $0<\lambda<1$，

$$
 \liminf_T\frac1T\#\{t<T:c(t,T)>\lambda\log_2\log T\}
             \ge D(1-\lambda)r . \tag{3}
$$

令门槛固定为任意 $M$，右端可取 $Dr$。其中足以达到该下界的一批时刻可取为若干完整时间段的并，段长下限也随 $T$ 趋于无穷。第 3 节给出段长。

## 2　允许在纪录之前找一个低预算切口

固定朝东的正向。按[新列的定义](power.md)取首次到达、超过原点和所有初黑的列。对于 $[a,b)$，$L=b-a\ge1$，给定整数 $h\ge0$。数其中的新纪录 $t$，条件是**存在**一个

$$
         \max(0,t-h)\le u\le t,\qquad c(u,b)\le m .
$$

注意 $u$ 可以早于 $a$。记所得数量为 $K_{m,h}(a,b)$。

**引理。** [Lean 4 内核证明](../kernel/README.md)给出了下式的整数形式。对所有 $m\ge0$，有

$$
        K_{m,h}(a,b)
          \le 32^{m+1}\sqrt{h+1}\ L^{\,1-2^{-(m+1)}} .
          \tag{4}
$$

证明。置 $D_m=2^{m+1}$，$C_m=32^{m+1}$，

$$
      X=L^{1/D_m}/\sqrt{h+1}.
$$

$X<1$ 时直接成立。否则给每个所数纪录选一个合格的 $u$。编码写下 $t-u$、时刻 $u$ 的四种朝向之一，以及 $S(u,b)$ 的首黑到期表，见[到期时刻](power.md#3为首黑记下到期时刻)。相同编码可从两处 $u$ 至各自较短的后缀末尾逐步重放。由于起步时差 $t-u$ 相等，在两次新纪录处开始的后缀也一致至较短的一份结束。故[永久重放引理](power.md#2两份有限首黑集合相同时何以能永远重放)中，从相对位姿周期重复开始的论证仍然适用。这里不需要断言两个纪录从各自位置算到不同长度的有限集合相等。

记某份表的正步号按降序为 $d_j$，补零至 $m$ 项。对 $1\le j\le m$ 置

$$
      H_j=\left\lfloor L^{D_{m-j}/D_m}\right\rfloor
          =\left\lfloor\big(X\sqrt{h+1}\big)^{D_{m-j}}\right\rfloor .
$$

因为 $D_{m-j}\ge2$，有 $H_j\ge h+1$。将纪录时刻按长度 $H_j$ 分块。若一块内有纪录违反 $d_j\le H_j+h$，在该类纪录中选 $u$ 最早的那份，块的右端点为 $e$。从这个 $u$ 到 $e$ 的长度至多 $h+H_j$，故有 $j$ 个黑格一直未动，并会在 $b$ 前第一次读黑。该块内其余违反同一期限的纪录所取起点 $u'$ 都有 $u'\ge u$。因此连同首份在内，它们的 $c(u',e)$ 都至多为 $m-j$。这就是允许起点落在块首之前的理由。

对子块应用归纳，违反这个期限的纪录数至多

$$
  \left\lceil L/H_j\right\rceil C_{m-j}\sqrt{h+1}\,
                  H_j^{1-1/D_{m-j}}
       \le 4 C_{m-j} L/X .
$$

末块不足时只用实际长度。全部期限都满足的编码数至多

$$
 \begin{aligned}
  4(h+1)\prod_{j=1}^m (H_j+h+1)
    &\le 4\cdot2^m(h+1)\,L^{(D_m-2)/D_m}\\
    &=4\cdot 2^m L/X^2 .
 \end{aligned}
$$

$k=K_{m,h}(a,b)\ge2$ 时，对前 $\lceil k/2\rceil$ 份按时间分成不超过 $4L/k$ 组，同组编码互异。故 $z=kX/L$ 满足

$$
     z^2\le8\Big(\sum_{i<m} C_i\Big)z+32\cdot2^m.
$$

与[原归纳](power.md#4归纳及常数)一样得到 $z\le C_m$，包含空表基例。$k\le1$ 时无需归纳。引理得证。

## 3　覆盖高预算时间段

任意时间段长为 $q\to\infty$，其中朝东的新纪录数至多

$$
                    (1/D+o(1))q/\log\log q . \tag{5}
$$

误差对所选时间段一致。若这样的段落有反例，截到其中第一次新纪录和最后一次新纪录，区间开头前方向东全白。若通过的列数为 $n$ 且 $n\log\log q/q$ 有正下界，就有 $\log\log n\sim\log\log q$，实际用时至多 $q=O(n\log\log n)$。没有截线碰撞，故可直接使用[逐线倍增计数](doubling.md)和[分段速度式 (6)](speed.md#3每次只从第一个尚未处理的入口起算)，两者都允许各段的起始颜色不同。这给出 (5)。只取 $D=4/\log2$ 时用[显式有限版](finite-rate.md#7只靠纸笔的形式及应用)也可。

在实现 $R(T)$ 的有向坐标考察 $[0,T)$，漏掉原点、初始半径与末位至多固定多列。取

$$
 m=\lfloor\lambda\log_2\log T\rfloor,\qquad
 h=\left\lfloor\exp\big(\tfrac12(\log T)^{1-\lambda}\big)\right\rfloor .
$$

对任意固定 $0<\lambda<1$，由 (4) 和 $D_m\le2(\log T)^\lambda$，

$$
 K_{m,h}(0,T)=
 O\left(T(\log T)^5\exp\big(-\tfrac14(\log T)^{1-\lambda}\big)\right)
             =o\big(T/(\log T)^A\big)
$$

对任意固定 $A>0$ 成立。还可删去早于 $h$ 的至多 $h$ 个纪录。每份剩余纪录 $t$ 都带来一个完整的 $[t-h,t]$，其中所有起点 $u$ 的 $c(u,T)$ 均大于 $m$。

合并这些相交或相邻的整数时间段。每段长度 $q\ge h+1$，故 (5) 可按统一误差对每段使用，而 $\log\log h=(1-\lambda)\ell+O(1)$。记合并后总长为 $V$。于是

$$
   V\le\#\{u<T:c(u,T)>m\},\qquad
   R(T)\le (1/D+o(1))\frac{V}{(1-\lambda)\ell}
                    +o\big(T/(\log T)^A\big).
                    \tag{6}
$$

这就证明了 (3)，也证明固定门槛时可令 $\lambda\downarrow0$。若时间采样紧而 (1) 不成立，取正极限子列即可由 (3) 得矛盾。这里上极限有限由 (5) 保证。

## 4　对门槛积分

只需看 $R(T)\ell^{p+1}/T$ 与零保持正距离的子列，其余趋零子列直接满足 (2)。在所取子列上，对每个固定 $0<\lambda<1$，式 (6) 表明

$$
   \liminf_T
   \frac{\#\{u<T:c(u,T)>\lambda\ell/\log 2\}}{R(T)\ell}
                     \ge D(1-\lambda).
$$

将左边的比值按 $p\lambda^{p-1}$ 从 0 积分到 1。积分与有限求和交换，再对非负函数用 Fatou 引理，得

$$
 \liminf_T\frac{A_p(T)(\log 2)^p}{R(T)\ell^{p+1}}
       \ \ge\ D\int_0^1 p\lambda^{p-1}(1-\lambda)\,d\lambda
       \ =\ \frac{D}{p+1}.
$$

这推出 (2)。若 $A_p(T)/T$ 有界，先知 $R(T)\ell^{p+1}/T$ 有界，再代回可直接按同一子列取上极限。若 $c(t,T)^p$ 的时间采样还一致可积，先把上式的分层积分限制在 $\lambda\ge\delta$，此时只涉及随时间增大的门槛。均值尾部趋零，即得更强的 $R(T)\ell^{p+1}=o(T)$。这里“均值尾部趋零”指先取时间上极限、再令截断门槛趋于无穷。
