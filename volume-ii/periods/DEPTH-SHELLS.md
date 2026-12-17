# 饱和时典型距离区间内几乎逐列都有实际回读

群星　第二阶段研究稿。接续[几乎全尺度的在场回读](../feedback/几乎全尺度的在场回读.md)。这里按最右纪录以西的**整段物理列**计数，并确定这些黑格在当时已等待多久。

## 1. 结论和取样

取[回撤深度与局部时长](../feedback/回撤深度与局部时长.md#1结论)的两种临界情形。对固定有限初态、无平移尾的轨迹，指定正向转至东，$T$ 为首次抵达 $R$ 列的时刻。最小真周期族先用[多周观察](../feedback/回撤深度与局部时长.md#8最小真周期族)。假设
```math
 \begin{gathered}
      f=\log_2\ln T,\qquad F=Rf,\qquad T/F\to56,\qquad
      \text{提取的原非标准平移段总长为 }o(T),\\
      p_t=\max_{v\le t}x_v,\quad D_t=p_t-x_t,\quad
      \tau_y=\min\{s:x_s=y\},\quad
      g(d)=\log_2(1+\ln(1+d)),\quad
      \phi_T(d)=g(d)/g(T),\quad \rho_t=\phi_T(t-\tau_{x_t}).
 \end{gathered}
```
$0\le t<T$ 按时间等权取样。给定常数
```math
                      0<\alpha<\beta<1,\qquad
               a(\theta)=\left\lceil\exp((\ln T)^\theta)\right\rceil .
```

**逐列定理。** 再独立地从 $[\alpha,\beta]$ 等长取一个实数 $\theta$，记 $a=a(\theta)$。只看 $\rho_t\le\alpha$ 的时刻。则除去比例趋零的 $(t,\theta)$，在全部 $a$ 个整数距离
```math
                            a\le d<2a
```
中，比例趋于一的 $d$ 在 $y=p_t-d$ 这一列都有一枚真实的在场黑格。它有白写时刻 $u$、同一格紧后黑读时刻 $v$，满足 $u<t<v<T$，且
```math
 \begin{gathered}
 \boxed{\displaystyle
             t-u\sim t-\tau_y\sim56d\log_2\ln d,\qquad
             \frac{v-t}{t-u}\longrightarrow\infty ,}             \tag{1}\\
      x_t-y\sim d,\qquad p_t-p_u\sim d,\qquad
      D_u=o(d),\quad d=o(D_v),\qquad
          \phi_T(v-u)=\theta+o(1).                               \tag{2}
 \end{gathered}
```
白写可取为某个更早阶段中从东面首次西穿该列的两次读取之一。闭合两端均为普通时间。每列只需一枚，不排除同列还有别的在场黑格。

严格地说，把各个渐近式用任意固定正容差和有限下界解释，数不满足者的列比例。其在 $\rho_t\le\alpha$ 条件下关于 $(t,\theta)$ 的均值趋零。因此也可先取典型 $t$，再同时对除了长度趋零的集合以外的 $\theta$ 作此断言。还可将 $\lceil\exp((\ln T)^\theta)\rceil$ 向左或向右乘任意固定正常数并取整。若距离改为从实际位置 $x_t$ 向西量，结论不变，因为 $D_t=o(a)$，两个列区间只差 $o(a)$ 列。

**向西回看定理。** 对每个固定 $0<\alpha<\theta<1$，在 $\rho_t\le\alpha$ 下有
```math
        \boxed{\displaystyle
         \max_{a\le d\le 2a}
        \left|\frac{t-\tau_{p_t-d}}{56d\log_2\ln d}-1\right|
                                   \longrightarrow 0}            \tag{3}
```
依时刻比例成立。相同证明容许 $c a\le d\le C a$，其中 $0<c<C$ 固定。式 (3) 在这一距离范围内一致。它没有对每一个固定 $\theta$ 断言该处都有在场黑格，逐列定理使用对距离尺度的平均。

## 2. 各列上真实闭合覆盖的深度

以下只对 $1\le y<R$ 各自列清单。按[西穿白写的提取](../feedback/几乎全尺度的在场回读.md#2每个可靠标准份给出一笔真实闭合)和[相邻深度分离](../feedback/西行主读点的深度分离.md#3可靠列上相邻回撤的对数比)，取 $F+o(T)$ 个白写 $u$，各有紧后同格黑读 $v<T$。可要求

* 两者都是普通读点。$D_u\to\infty$ 一致成立。同一列各写入时刻 $u$ 按先后排列，对应的 $g(D_u)$ 间距至少 $1-o(1)$。
* 按[普通闭合的时钟](CLOCK-CHAIN.md#1-结论)和[闭合两端的共同尺度](TWIN.md#1-结论)，一致有
```math
  g(D_v)-g(D_u)\ge 1-o(1),\qquad
  \phi_T(v-u)=\phi_T(D_u)+o(1),\qquad
  v-u\sim56D_v\log_2\ln D_v,\qquad
  0\le u-\tau_y\le60 fD_u.                                      \tag{4}
```
最后一项用了[首达以来的时长](../feedback/回撤深度与局部时长.md#1结论)。这些要求各只删去 $o(T)$ 项，因而可一并取充分缓慢的对角序列，不要求误差有某个固定下降速度。

取 $\eta=\eta_T\downarrow0$，对上述两种间距的下界都可写为 $1-\eta$。可让 $\eta\ge 1/f$。对每项在本列画一个区间
```math
               J_u=[g(D_u)+2\eta,\ g(D_u)+1-3\eta] .
```
同列各区间不相交，且都在 $[0,g(T)]$ 内。它们的总长度为
```math
            (1-5\eta)(F+o(T))=R g(T)-o(R f).
```
这是按各列加和，故全列没有被覆盖到的长度之和是 $o(R f)$。

若整数 $d$ 满足 $g(d)\in J_u$，且 $d\ge a(\alpha)/3$，则
```math
    g(d)\ge g(D_u)+2\eta,\qquad g(D_v)\ge g(d)+2\eta .
```
还知 $0\le g(d)-g(D_u)\le 1$。由 $g$ 的定义、$\eta\ln d\to\infty$ 一致成立，有 $D_u=o(d)$ 和 $d=o(D_v)$ 一致成立。若此时 $p_t=y+d$，则 $p_u<p_t<p_v$，这一枚黑格在第 $p_t$ 阶段的每一时刻都在场。

## 3. 从列与深度转到纪录与实际时刻

固定 $\alpha<\gamma<\beta$，先只数 $\gamma\le\theta\le\beta$。写
```math
            A=a(\gamma),\qquad B=a((\alpha+\gamma)/2),\qquad
            C=a(\beta),\qquad w_d=g(d+1)-g(d).
```
于是 $1\ll B\ll A\le C=o(R)$，这里前两个比都趋零。权重满足 $w_d\sim1/(d\ln d\ln 2)$。在第 $p$ 阶段，若 $y=p-d$ 不是所列正列，或者本列没有 $J_u$ 包含 $g(d)$，记 $M(p,d)=1$，否则为零。令
```math
                  E(p)=\sum_{A\le d\le 2C} w_d M(p,d).
```
对 $0\le p<R$，有
```math
                         \sum_p E(p)=o(R f).                     \tag{5}
```
确实，每个距离 $d$ 固定后，$p\mapsto y=p-d$ 是平移。非正列只在 $p\le2C$ 时遇到，总费用 $O(C f)=o(R f)$。其余按 $y$ 求和，用第 2 节的未覆盖总长度。把连续长度换成离散权重时，每个区间端点至多产生 $\max_{d\ge A}w_d=o(1)$ 的误差，端点总数 $O(R f)$。

还要把 (5) 从按纪录计转成按读点计。这里每个 $p$ 阶段的时长不必有统一上界。把第 2 节的每个 $J_u$ 两端各再缩进 $\eta$，距离范围两端改为 $\lfloor A/2\rfloor,\lceil 3C\rceil$，得相应的 $E'(p)$。同样有 $\sum_p E'(p)=o(R f)$。若 $|q-p|\le B$，则对原范围内的每个 $d$，置 $d'=d+q-p$，有
```math
   q-d'=p-d,\qquad w_{d'}=(1+o(1))w_d,\qquad |g(d')-g(d)|=o(\eta).
```
故在 $p$ 处未覆盖的每一项在 $q$ 处计入 $E'$，所以 $E'(q)\ge(1-o(1))E(p)$。

对 $E(p)>\epsilon f$ 的纪录，各取左右 $B$ 列并截在 $[0,R)$。由上述加宽估计，合并后总宽 $o_\epsilon(R)$，每个连通分支长至少 $B$。对 $\rho_t\le\alpha$，除 $o(T)$ 时刻外 $D_t\le B$。若 $p_t$ 取到这类纪录，则 $x_t,p_t$ 都在同一分支。非正列时刻总数 $o(T)$，截在正列后由[不交区间局部时长界](../feedback/回撤深度与局部时长.md#1结论)式 (3)，这些时刻也只占 $o_\epsilon(T)$。由 $E(p)=O(f)$ 知，在 $\rho_t\le\alpha$ 下 $E(p_t)/f$ 的均值趋零。这里 $\rho_t\le\alpha$ 的时刻有 $\alpha T+o(T)$ 个。

对某个固定 $d\ge A$，能把它纳入 $[a(\theta),2a(\theta))$ 的 $\theta$ 的长度至多为 $O(1/(f\ln d))$，直接取两次对数即可。在这些尺度上 $1/a(\theta)\le 2/d$。因此对绝对常数 $K$，
```math
   \int_\gamma^\beta
         \frac{1}{a(\theta)}
              \sum_{a(\theta)\le d<2a(\theta)} M(p_t,d)
                                           \,d\theta
                             \le K\, E(p_t)/f .                  \tag{6}
```
先取均值并令 $T\to\infty$，再令 $\gamma\downarrow\alpha$，即得到逐列覆盖。对已覆盖的列，第 2 节给出 (2)，因为 $\phi_T(d)=\theta+o(1)$，$\phi_T(D_u)$ 与它相差 $O(1/f)$。这里 $x_t-y=d-D_t\sim d$ 仍先用 $\theta\ge\gamma$ 和 $D_t\le B$。从实际列起算时，可把距离范围扩大到 $[a/2,3a]$，或直接对称差估计。

## 4. 在更大的指定距离上往回看

固定 $0<\alpha<\theta<1$，现在 $a=a(\theta)$。写
```math
             n_z=\#\{v<T:p_v=z\}=\tau_{z+1}-\tau_z
                            \qquad(0\le z<R).
```
目标是同时估计所有 $a\le d\le2a$ 的 $t-\tau_{p_t-d}$。限定 $\rho_t\le\alpha$。由[深度分布](../feedback/回撤深度与局部时长.md#1结论)，除 $o(T)$ 步外有 $D_t\le a$。当 $p_t$ 离两端小于 $10a$ 时，$x_t,p_t$ 就同属某一端长度 $11a$ 的区间，非正列另计。由局部时长界，这也只占 $o(T)$。

下文用到一个简单的求和法。给各纪录 $z$ 非负数 $e_z$，总和 $E$。对任意 $\epsilon>0$，把
```math
                \sum_{|z-p|\le 3a} e_z>\epsilon fa
```
的每个 $p$ 向两边各扩 $a$。扩后任一列 $q$ 均有 $\sum_{|z-q|\le4a}e_z>\epsilon f a$，所以并集总宽不超过 $9E/(\epsilon f)$。合并后分支长度至少 $a$，边界如前处理。由局部时长界，$p_t$ 取到这些 $p$ 且 $D_t\le a$ 的时刻至多 $O(E/\epsilon)+o(T)$。特别是 $E=o(T)$ 时，全体这些时刻也只有 $o_\epsilon(T)$ 步。

取固定 $0<\delta<\min(\theta,1-\theta)$，置
```math
                     b=a(\theta-\delta),\qquad
                     h=a(\theta+\delta).
```
按长度 $b$ 的公用网格切正列，只取整段。记 $A(I)$ 为 $x_v,p_v$ 同在整段 $I$ 的时刻数。[等宽计数](../feedback/回撤深度与局部时长.md#1结论)式 (4) 给出
```math
            \sum_I |A(I)-56(\theta-\delta)fb|=o_\delta(T).      \tag{7}
```
这些时刻必有 $D_v<h$。深度小于 $h$ 的所有时刻为 $(\theta+\delta)T+o(T)$，而 (7) 所计时刻有 $(\theta-\delta)T+o(T)$。余下深度小于 $h$ 的时刻总数是 $2\delta T+o_\delta(T)$。

对每个整段把 (7) 的误差绝对值记在第一列。对上述余下的时刻则每次记一在它的纪录列 $p_v$。用前面的求和法，除 $O(\delta T/\epsilon)+o_{\delta,\epsilon}(T)$ 个时刻外，这两种数在 $p_t$ 左右 $3a$ 内的合计不超过 $\epsilon fa$。还须处理深度不小于 $h$ 的时刻。若某个 $z$ 阶段含有这种时刻，则自首次到达 $z$ 至少已走了 $h$ 步，故这类 $z$ 不超过 $T/h$ 个。给每个这样的 $z$ 加宽左右各 $4a$，并集总宽 $O(Ta/h)=o(R)$，用局部时长界同样舍去 $o(T)$ 步。于是 $p_t$ 左右 $3a$ 内再无这种阶段。

现在夹住
```math
   \sum_{z=p_t-d}^{p_t-1} n_z
       \ \le\ t-\tau_{p_t-d}\ \le\
                        \sum_{z=p_t-d}^{p_t} n_z .
```
下界使用左边范围完全包含的网格段，上界使用右边范围相交的网格段以及余下时刻。至多两个端段只需多计 $O(fb)$ 的主项，误差已经一起控制。因此同时对每个 $a\le d\le2a$，
```math
         |t-\tau_{p_t-d}-56(\theta-\delta)fd|
                            \le \epsilon f a+O(fb).
```
先令 $T\to\infty$，再令 $\delta\downarrow0$，最后令 $\epsilon\downarrow0$，用 $\log_2\ln d\sim\theta f$ 得 (3)。这里改变 $[a,2a]$ 的固定正倍数只需相应扩大 $3a,4a,10a$。

## 5. 真实年龄和周期版本

式 (3) 对每个固定 $\theta>\alpha$ 成立，故其失效概率在 $[\alpha,\beta]$ 上的平均趋零，只用有界收敛。对上述保留列，由 (4) 和 $D_u=o(d)$ 有
```math
         u-\tau_y\le 60f D_u=o(fd),\qquad
         v-u\sim56D_v\log_2\ln D_v\gg f d .
```
第二式用 $D_v/d\to\infty$ 和 $\log_2\ln d\sim\theta f$。代入 (3) 得 (1)。

对最小真周期 $P$ 的多周观察，沿用[首达列时间的相位处理](../feedback/首达列时间与实际回读.md#6最小真周期族)。从新纪录起步，除去首末 $o(n)$ 周，所用正列的首达时间和历史最右纪录与双向延拓一致。取样相位每一相位至多有 $n$ 个代表，且见证在平移下保留。$T=nP$，$n=\lceil(\ln\ln M)^3\rceil$，$M$ 为一周净东移。改用单周 $P$ 定义 $a(\theta)$，对 $\theta\in[\alpha,\beta]$ 有
```math
      (\ln(nP))^\theta-(\ln P)^\theta
              =O((\ln P)^{\beta-1}\ln n)=o(1).
```
故距离区间只差 $o(a)$ 列，(3) 用稍大的固定倍数范围即可。$\phi_T$ 和 $\phi_P$ 的差在所用尺度上一致趋零，取样门槛的改变按 $\rho$ 的均匀极限处理。于是等权取单周相位时，允许见证跨周，(1) 至 (3) 仍成立。
