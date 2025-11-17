![[Pasted image 20250929095450.png]]
# Background: Fractional binary numbers
什么是$1011.101_{2}$（二进制数1011.101）
![[Pasted image 20250929095856.png]]
***定点数***
(确定给多少位给小数，也就是小数点的位置不变)
![[Pasted image 20250929095911.png]]
局限：
Can only exactly represent numbers of the form x/2 k
Other rational numbers have repeating bit representations
![[Pasted image 20250929100208.png]]

# IEEE floating point standard: Definition
## Floating Point Representation
$$(-1)^{s}M 2^{E}$$
$s$ ：符号位，决定数是负数还是正数
$M$ ：小数，常是一个在区间 \[1.0,2.0) 内的分数值
$2^{E}$：指数部分，按二的幂为数值加权
***类似科学计数法***

![[Pasted image 20250929101315.png]]
单精度和双精度浮点数
- **最高有效位 MSB s** 是符号位 s
- **exp 字段编码 E**（但不等于 E）
- **frac 字段编码 M**（但不等于 M）
## Normalized Values
*阶数*
阶数既不全1也不全0
*Exp位用偏置编码*
单精度浮点数用八位表示exp部分，但是需要既有正数又有负数，因此有偏移量Bias。
因此$E$ = Exp-Bias
- **Exp**：无符号值 exp
- **Bias**：$2^{k-1}-1$，其中 $k$ 是指数位数
    - **单精度**：127（Exp: 1…254, E: -126…127）
    - **双精度**：1023（Exp: 1…2046, E: -1022…1023）
*尾数用隐含的首位 1 编码*
$M$ = $1.x x x x x x ……x_{2}$
- `xxx...x`：frac 的位
- **最小值** 当 `000...0`（M=1.0）
- **最大值** 当 `111...1`（M=2.0−ε）
- **额外的首位** 是“免费”得到的（隐含的 1）

![[Pasted image 20250929102017.png]]
1. 首先先变科学计数法
2. 接下来就是存1.1101101101101和13这两个数
3. 由于M是隐含首位编码，所以说实际上存的1101101101101
4. E等于13，由于是单精度，所以有127的偏置，因此实际上存的Exp等于E+Bia
## Denormalized Values
规格化表示没法表示0，只能接近0，这不好，因此在非规格化中没有隐藏的1了
*阶数*
阶数全是0
*指数值*
- **指数值**：E=−Bias +1（而不是 E=0− Bias）
*尾数（Significand）编码*
- **尾数用隐含的首位 0 编码**：$M=0.xxx…x_{2}$
    - `xxx...x`：`frac` 的位

Case
- **情况 1**：`exp = 000...0, frac = 000...0`
    - 表示零值
    - 注意有不同的零值：`+0` 和 `-0`（为什么会有？）
- **情况 2**：`exp = 000...0, frac ≠ 000...0`
    - 表示非常接近 0 的数
    - 随着数值变小精度会丢失
    - 数值是等间距的（equispaced）
## 特殊值
*阶数*
阶数全1
![[Pasted image 20250929103105.png]]

## 将以上所有数画都在数轴上：
![[Pasted image 20250929103253.png]]
# Example and properties
![[Pasted image 20250929103542.png]]
非规格化等间距
***此处开始睡着了***
![[Pasted image 20250929104507.png]]
越小越密
![[Pasted image 20250929110852.png]]
![[Pasted image 20250929110912.png]]
![[Pasted image 20250929110948.png]]
![[Pasted image 20251014134229.png]]
- 最小的**规格化数** 0 01 00
    - exp 01
        $E = \text{Exp} - \text{Bias} = 1 - (2^{2-1}-1) = 0$
    - frac 00
    - 表示的数字：$1 \times 2^0 = 1$
- 最小的**非规格化数** 0 00 01
    - exp 00
        E=1−Bias=1−(22−1−1)=0
    - frac 01
    - 表示的数字：$\frac{1}{4} \times 2^0 = 0.25$
![[Pasted image 20251014134304.png]]
- k 位阶码，$n$ 位尾数，$\text{Bias} = 2^{k-1}-1$
- 最小的正非规格化值：$0~~00\cdots00~~00\cdots01$
    - 数值：$\frac{1}{2^n} \times 2^{1-\text{Bias}} = \frac{1}{2^n} \times 2^{2-2^{k-1}}$
- 最大的正非规格化值：$0~~00\cdots00~~11\cdots11$
    - 数值：$(1 - \frac{1}{2^n}) \times 2^{1-\text{Bias}} = (1 - \frac{1}{2^n}) \times 2^{2-2^{k-1}}$
- 最小的正规格化值：$0~~00\cdots01~~00\cdots00$
    - 数值：$1 \times 2^{\text{Exp}-\text{Bias}} = 2^{1-(2^{k-1}-1)} = 2^{2-2^{k-1}}$
- 最大的正规格化值：$0~~11\cdots10~~11\cdots11$
    - 数值：$(2 - \frac{1}{2^n}) \times 2^{\text{Exp}-\text{Bias}} = (2 - \frac{1}{2^n}) \times 2^{(2^k-2)-(2^{k-1}-1)} = (2 - \frac{1}{2^n}) \times 2^{2^{k-1}-1}$
# Rounding, addition, multiplication
## Rounding
- 向零舍入
- 向负方向舍入、向正方向舍入
- 向偶数舍入：类似于四舍五入，单卡在中间的时候是向偶数舍入
![[Pasted image 20250929111210.png]]
向偶数舍入：比如1.235和1.245两个都处在两个数的中间，那么就需要都舍入位1.24，保证为偶数。
![[Pasted image 20251014134346.png]]
- A 10.010处在10.0和10.1正中间的位置，向偶数舍入，得到10.0
- D 10.110处在10.1和11.0正中间的位置，向偶数舍入，得到11.0
### 二进制
- **“偶数（Even）”** 当最低有效位为 `0`
- **“正好一半（Half way）”** 当待舍入位置右侧的位为 `100...₂`
例：
- **向最接近的 1/4 舍入**（即在二进制小数点右侧保留 2 位）
![[Pasted image 20250929112011.png]]
- - `10.00011₂` 表示十进制的$2 \frac{3}{32}$，舍入到 2 位二进制小数为 `10.00₂`（即 2）。
- 当尾部小于半时向下舍入，大于半时向上舍入；恰好为半（1/2）时按“四舍六入五取偶”（round-to-even）的规则处理（向偶数方向舍入）。
例题：（？）
下面这些二进制小数值将根据 _四舍六入五取偶（round-to-even）_ 规则舍入到最接近的半位（在二进制小数点右侧保留 1 位）。哪个会被舍入为 `10.1`？
10.010（x）
10.011（yes）
10.101（yes）
10.110（x）
## FP Multiplication
$$(-1)^{s 1}\space M 1 \space 2^{E 1} \times (-1)^{s 2}\space M 2\space2 ^{E 2}$$
精确结果：$(-1)^{s}M 2^{E}$
- **符号 s**：`s1 ^ s2`（按位异或）
- **尾数 M**：`M1 × M2`
- **指数 E**：`E1 + E2`
*修正*
- 如果$M\geq{2}$：将 $M$ 右移一位，且 $E$ 加一（归一化）
- 如果 $E$ 超出范围：发生溢出
- 将 $M$ 舍入以适应`frac`的精度（按目标尾数位数进行舍入）
## Floating Point Addition
![[Pasted image 20250929113216.png]]

## 浮点数一些很好的性质：
### 与阿贝尔群（Abelian Group）性质的比较
- **在加法下封闭吗？**
    - _但可能产生无穷大（infinity）或 NaN_
- **是否交换（Commutative）？**
- **是否结合（Associative）？**
    - _溢出和舍入的不精确性_ 会影响结合性
- **0 是加法恒等元吗？**
- **每个元素都有加法逆元吗？**
    - _除了无穷大和 NaN_
### 单调性（Monotonicity）
- **若 a≥b 是否总有 a+c≥b+c？**
    - _除了无穷大和 NaN_
# Floating point in C
## C 保证两种浮点级别
- **`float`**：单精度（single precision）
- **`double`**：双精度（double precision）
## 转换 / 强制类型转换（Conversions / Casting）
- **在 `int`、`float` 和 `double` 之间转换会改变位表示**
- **`double/float` → `int`**
    - **截断小数部分**（Truncates fractional part）
    - **类似向零舍入**（Like rounding toward zero）
    - **当超出范围或为 NaN 时未定义**：通常设置为 `TMin`（Not defined when out of range or NaN: Generally sets to TMin）
- **`int` → `double`**
    - **精确转换**，只要 `int` 的位宽 ≤ 53 位（Exact conversion, as long as `int` has ≤ 53 bit word size）
- **`int` → `float`**
    - **将根据当前舍入模式进行舍入**（Will round according to rounding mode）

![[Pasted image 20250929113547.png]]
B：精度丢失
D为什么不行？：关键在于“不同精度之间的转换与舍入误差”。表达式 `f + d` 会把 `f` 提升为 `double` 后与 `d` 做加法，结果是 `double`。
# Summary
![[Pasted image 20250929113723.png]]
# 思考
IEEE 754 标准有哪些不足？
从处理器设计的角度？
从数值计算的角度？