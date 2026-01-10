# HW1

## 1

即为构造结尾为abb的串

设状态集合

$$  
Q = \{q_0,q_1, q_2, q_3\}, \Sigma = \{a, b\}  
$$

  

初始状态q_0，接受状态F = \{q_3\}

转移函数定义如下：

$$  
\begin{gathered}\delta(q_0,a)=q_{1}\\\delta(q_0,b)=q_{0}\\\delta(q_1,a)=q_{1}\\\delta(q_1,b)=q_{2}\\\delta(q_{2},a)=q_{1}\\\delta(q_2,b)=q_{3}\\\delta(q_3,a)=q_{1}\\\delta(q_3,b)=q_{0}\end{gathered}  
$$

  

## 2

首先消除$A\rightarrow Sd$
也就是
$$  
A\to Sd\Rightarrow(Aa\mid b)d=Aad\mid bd  
$$
因此文法变为：

$$  
\begin{aligned}&S\to Aa\mid b\\&A\to Ac\mid Aad\mid bd\mid\varepsilon\end{aligned}  
$$

  

此时A的产生式中，Ac、Aad为左递归的，令左递归部分：$\alpha_1 = c, \alpha_2=ad$，非左递归的部分：$\beta_{1}=bd,\beta_{2}=\epsilon$
按照标准算法，
$$
\begin{gathered}
A\to\beta_1A^{\prime}\mid\beta_2A^{\prime}\\A^{\prime}\to\alpha_1A^{\prime}\mid\alpha_2A^{\prime}\mid\varepsilon
\end{gathered}
$$
代入具体符号，
$$
\begin{gathered}
A\to bdA^{\prime}\mid A^{\prime}\\A^{\prime}\to cA^{\prime}\mid adA^{\prime}\mid\varepsilon
\end{gathered}
$$
接下来检查S是否由左递归
$S\to Aa\mid b$，右侧第一个符号是A，但A不以S开头因此S没有左递归，不需要改写
最终无左递归文法如下：
$$
\begin{gathered}
S\to Aa \mid b \\
A\to bdA^{\prime}\mid A^{\prime}\\A^{\prime}\to cA^{\prime}\mid adA^{\prime}\mid\varepsilon
\end{gathered}
$$
## 3
### 计算所有非终结符的 First 集合与 Follow 集合
**文法 G：**
1. $S \to aAB \mid Bc$
2. $A \to aA \mid \varepsilon$
3. $B \to bB \mid d \mid \varepsilon$
**First 集合计算：**
- **First(A):**
    - 由 $A \to aA$，得 $a$。
    - 由 $A \to \varepsilon$，得 $\varepsilon$。
    - **First(A) = $\{a, \varepsilon\}$**
- **First(B):**
    - 由 $B \to bB$，得 $b$。
    - 由 $B \to d$，得 $d$。
    - 由 $B \to \varepsilon$，得 $\varepsilon$。
    - **First(B) = $\{b, d, \varepsilon\}$**
- **First(S):**
    - 由 $S \to aAB$，得 $a$。
    - 由 $S \to Bc$，因 First(B) 包含 $\{b, d\}$，故包含 $b, d$。
    - 又因 $B$ 可以推导出 $\varepsilon$，当 $B \to \varepsilon$ 时，$S \to c$，故包含 $c$。
    - **First(S) = $\{a, b, c, d\}$**

**Follow 集合计算：**
(假定结束符为 $\$$)
- **Follow(S):**
    - S 是开始符号，故包含 $\$$。
    - 文法右侧没有其他 S 出现。
    - **Follow(S) = $\{\$\}$**
- **Follow(A):**
    - 查找产生式 $S \to aAB$。A 后面紧跟 B。
    - 将 $\text{First}(B) \setminus \{\varepsilon\}$ 加入 Follow(A)，即 $\{b, d\}$。
    - 因为 $\varepsilon \in \text{First}(B)$（B 可能消失），所以 $S \to aA$，此时 Follow(A) 还要包含 Follow(S)。
    - Follow(S) 是 $\{\$\}$。
    - **Follow(A) = $\{b, d, \$\}$**
- **Follow(B):**
    - 查找产生式 $S \to aAB$。B 在句尾，包含 Follow(S)，即 $\{\$\}$。
    - 查找产生式 $S \to Bc$。B 后面紧跟 c，包含 $\text{First}(c) = \{c\}$。
    - 查找产生式 $B \to bB$。B 在句尾，无新元素。
    - **Follow(B) = $\{c, \$\}$**
### 构造该文法的预测分析表
根据 First 和 Follow 集合填写表格：
- 对于产生式 $X \to \alpha$，对 $\text{First}(\alpha)$ 中的每个终结符 $t$，填入 $M[X, t]$。
- 如果 $\varepsilon \in \text{First}(\alpha)$，则对 $\text{Follow}(X)$ 中的每个符号 $t$，填入 $M[X, t]$。
**详细填表过程：**
1. **S 行：**
    - $S \to aAB$: First 为 $\{a\}$，在 **a** 列填入。
    - $S \to Bc$: First 为 $\{b, d, c\}$ (因为 B 可为空)，在 **b, c, d** 列填入。
2. **A 行：**
    - $A \to aA$: First 为 $\{a\}$，在 **a** 列填入。
    - $A \to \varepsilon$: 查看 Follow(A)=$\{b, d, \$\}$，在 **b, d, $** 列填入 $A \to \varepsilon$。
3. **B 行：**
    - $B \to bB$: First 为 $\{b\}$，在 **b** 列填入。
    - $B \to d$: First 为 $\{d\}$，在 **d** 列填入。
    - $B \to \varepsilon$: 查看 Follow(B)=$\{c, \$\}$，在 **c, $** 列填入 $B \to \varepsilon$。

| **非终结符** | **a**       | **b**               | **c**               | **d**               | **#**               |
| -------- | ----------- | ------------------- | ------------------- | ------------------- | ------------------- |
| **S**    | $S \to aAB$ | $S \to Bc$          | $S \to Bc$          | $S \to Bc$          |                     |
| **A**    | $A \to aA$  | $A \to \varepsilon$ |                     | $A \to \varepsilon$ | $A \to \varepsilon$ |
| **B**    |             | $B \to bB$          | $B \to \varepsilon$ | $B \to d$           | $B \to \varepsilon$ |
### 判断该文法是否是 LL(1) 文法，并说明理由
是，因为每一个单元格中至多只有一个产生式，没有出现多重定义的情况。

## 4
题目：
起始符号S
A->aB|bS|e
B->AS|d
S->AB
S'->S
先对产生式编号：
0. $S' \to S$
1. $A \to aB$
2. $A \to bS$
3. $A \to e$ (即 $A \to \varepsilon$)
4. $B \to AS$
5. $B \to d$
6. $S \to AB$

**I0 (初始状态):**
- $S' \to \cdot S$
- (点在 S 前，加入 S 的产生式) $\to S \to \cdot AB$
- (点在 A 前，加入 A 的产生式) $\to A \to \cdot aB$
- $\to A \to \cdot bS$
- $\to A \to \cdot$ (归约项)
    

**转换:**
- Go(I0, S) = **I1**
- Go(I0, A) = **I2**
- Go(I0, a) = **I3**
- Go(I0, b) = **I4**

**I1 (接受状态):**
- $S' \to S \cdot$

**I2 (从 I0 经 A 到达):**
- $S \to A \cdot B$
- (点在 B 前，加入 B 的产生式) $\to B \to \cdot AS$
- $\to B \to \cdot d$
- (点在 A 前，加入 A 的产生式) $\to A \to \cdot aB$
- $\to A \to \cdot bS$
- $\to A \to \cdot$

**转换:**
- Go(I2, B) = **I5**
- Go(I2, A) = **I6** (注意：$B \to A \cdot S$)
- Go(I2, d) = **I7**
- Go(I2, a) = **I3** (回到 I3，因为 $A \to \cdot aB$ 结构相同)
- Go(I2, b) = **I4** (回到 I4，因为 $A \to \cdot bS$ 结构相同)

**I3 (从 I0, I2... 经 a 到达):**
- $A \to a \cdot B$
- (点在 B 前，加入 B 的产生式) $\to B \to \cdot AS$
- $\to B \to \cdot d$
- (点在 A 前，加入 A 的产生式) $\to A \to \cdot aB$
- $\to A \to \cdot bS$
- $\to A \to \cdot$

**转换:**
- Go(I3, B) = **I8**
- Go(I3, A) = **I6**
- Go(I3, d) = **I7**
- Go(I3, a) = **I3** 
- Go(I3, b) = **I4**

**I4 (从 I0, I2... 经 b 到达):**
- $A \to b \cdot S$
- (点在 S 前，加入 S 的产生式) $\to S \to \cdot AB$
- (点在 A 前，加入 A 的产生式) $\to A \to \cdot aB$
- $\to A \to \cdot bS$
- $\to A \to \cdot$

**转换:**
- Go(I4, S) = **I9**
- Go(I4, A) = **I2** 
- Go(I4, a) = **I3**
- Go(I4, b) = **I4** 

**I5 (从 I2 经 B 到达):**
- $S \to AB \cdot$ (归约)

**I6 (从 I2, I3 经 A 到达):**
- $B \to A \cdot S$
- (点在 S 前，加入 S 的产生式) $\to S \to \cdot AB$
- (点在 A 前，加入 A 的产生式) $\to A \to \cdot aB$
- $\to A \to \cdot bS$
- $\to A \to \cdot$

**转换:**
- Go(I6, S) = **I10**
- Go(I6, A) = **I2** (回到 I2)
- Go(I6, a) = **I3**
- Go(I6, b) = **I4**

**I7 (从 I2, I3 经 d 到达):**
- $B \to d \cdot$ (归约)

**I8 (从 I3 经 B 到达):**
- $A \to aB \cdot$ (归约)

**I9 (从 I4 经 S 到达):**
- $A \to bS \cdot$ (归约)

**I10 (从 I6 经 S 到达):**
- $B \to AS \cdot$ (归约)

画图：


## 5
如果一个字符串中 $a$ 和 $b$ 的数量相等，则表示为$\varepsilon$ （0个 $a$，0个 $b$）和在现有的平衡串 $E$ 的不同位置插入一对 $a$和$b$（$aEb$ 或 $bEa$），或者将两个平衡串拼接（$EE$）的方法拼接。
因此可以得到：
$$E \to aEb \mid bEa \mid EE \mid \varepsilon$$
那么a数量多于b则可以由平衡串加上额外的a构成，由此可以定义另外的S：
正好多一个 $a$为$S \to E a E$；多于一个 $a$为$S \to E a S$。
因此最终答案为
$$
\begin{aligned}
S &\to E a S \mid E a E\\
E &\to aEb \mid bEa \mid EE \mid \varepsilon
\end{aligned}$$
