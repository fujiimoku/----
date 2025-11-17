# 回顾
信息在计算机中的表示：
***信息=位+上下文***
![[Pasted image 20251013095525.png]]
浮点数：
![[Pasted image 20251013095751.png]]
# intel x86 Processors and AMD
- CISC：复杂指令集 x86属于这一类
- RISC：精简指令集
而作为x86的克隆产品，AMD一致紧随在英特尔之后，虽然速度略慢，但价格便宜很多。
# C语言转化为可执行文件的步骤
![[Pasted image 20251013101810.png]]
```c
C 源文件 → 编译器(gcc -S) → 汇编器(as) → 链接器(ld)
```
- **每个阶段的产物：**
    - `.c` → `.s`（汇编）
    - `.s` → `.o`（目标文件）
    - `.o` + `.a` → 可执行文件
## 第一步
编译器转变为汇编语言
![[Pasted image 20251013102215.png]]
上面右边是把人可读的部分提取出来的
实际上还有一些别的。
指令：`gcc -Og -S sum.c`
Produce file sum.s
## 第二以及第三步
转为目标代码
![[Pasted image 20251013102528.png]]
- 汇编器将每条指令转为二进制编码，生成几乎完整可执行代码镜像，但缺少不同文件之间的连接信息。
- 而链接器1解析并解决不同文件之间的引用关系，与静态运行时库(static run-time libraries)进行组合，而对于某县动态连接的库，在程序执行开始时进行。
## 一条代码的示例：
![[Pasted image 20251013102808.png]]
# 反汇编
- **反汇编工具 `objdump` 与 gdb disassemble 的使用**
`objdump -d sum`
# Assembly Basics: Registers, operands, move
- 汇编语言需要考虑CPU的可见状态
## Definitions
- Architecture（又称 **ISA: Instruction Set Architecture 指令集体系结构**）
> 指的是 **处理器设计中** 需要理解以便编写汇编或机器代码的那部分内容。如指令集规范（instruction set specification）、寄存器（registers）
- Microarchitecture
> 指的是体系结构的具体实现方式。 如缓存大小，核心频率。
- Code Forms
	- Machine Code：处理器实际执行的字节级程序
	- Assembly Code：机器码的文本表示形式
- 
## Assembly/Machine Code View
![[Pasted image 20251013104906.png]]
## Assembly：Data Types
- 整数数据：（"Integer"data）汇编语言中，整数数据可以占**1、2、4或8字节**，对应不同位宽的整数类型。
- 浮点数数据：4、8字节，分别对应float和double，而10字节对应扩展精度浮点数
- SIMD vector data types of 8, 16, 32, or 64 bytes（向量类型 / SIMD）。用于一次性并行处理多个数据元素（Single Instruction Multiple Data）
	- 对应 SSE、AVX、AVX-512 等指令集扩展。
	- 例如：`addps`（并行单精度加法），可同时处理 4 个浮点数。
- Code（代码段）程序的代码也是一种数据形式：以字节序列（byte sequences）存储的一系列机器指令。
- No aggregate types such as arrays or structures（无复合类型）
	- 汇编语言中不存在数组或结构体的抽象概念，
	- 它们在底层只是连续分配的字节（contiguously allocated bytes）
## Assembly: Operations
- 所有汇编操作可分为三大类：  
- **数据传输（move） → 运算操作（compute） → 控制流（branch/jump）**。
- 这三类构成了 CPU 执行任何程序的基本行为模式。
先拿加法举个例子
```asm
addq %rbx, %rax
```
这是 **x86-64 汇编** 的加法指令。
指令格式为：
```nginx
addq Source, Destination
```
表示rax += rbx
其中 `%rbx` 和 `%rax` 都是 **64 位寄存器（registers）**。
![[Pasted image 20251013105047.png]]
- x86-64处理器一般有16个处理器
- 前八个继承自x86-32，16个寄存器都是通用寄存器
- %eax表示用的是低32位
![[Pasted image 20251013105242.png]]
- 这是32位的处理器，两个专用的剩下的是通用的。
### move指令
#### 指令格式
```nginx
movq Source, Dest
```
- `mov`：代表“移动数据（move data）”；
- `q`：表示 **quadword（8字节 / 64位）**；
- 这意味着这条指令是 **64 位的数据传送**。
>[!note]
>在 AT&T 语法（Linux / gcc 默认）中：
movq 源, 目标 (Source, Dest)
而在 Intel 语法（官方文档）中顺序相反：
mov 目标, 源 (Dest, Source)
→ 教材特别提醒：Intel 文档使用反向参数顺序！
#### 操作数类型
##### 立即数（Imm）
**常量形式**的整数数据。
- 示例：`$0x400`、`$-533`
- 与 C 语言常量类似，但要加上 `$` 前缀。
- 立即数在机器码中会直接被编码成 1、2 或 4 字节。
##### 寄存器（Reg）
来自 16 个整数寄存器之一。
- 示例：`%rax`, `%r13`
- 特殊寄存器：
    - `%rsp` 用于栈指针（Stack Pointer），**不能随意使用**；
    - 其他寄存器也可能有特殊用途（如参数传递）。
- 右侧方框展示了常见的 64 位寄存器列表。
##### 内存操作数（Mem）
- 表示某个寄存器指向的内存地址上的 **连续 8 字节（64 位）数据**。
- 最简单的例子：`(%rax)`  
    表示“取出 %rax 指向的内存地址中的 8 字节内容”。
- 实际上，汇编还支持多种复杂的寻址模式（如带偏移、比例索引等）。
指令对照：
![[Pasted image 20251013110203.png]]

|操作|含义|类比|
|---|---|---|
|`Imm → Reg`|常量 → 寄存器|给变量赋常数|
|`Imm → Mem`|常量 → 内存|给指针指向的内容赋常数|
|`Reg → Reg`|寄存器 → 寄存器|变量赋值|
|`Reg → Mem`|寄存器 → 内存|把变量写入内存|
|`Mem → Reg`|内存 → 寄存器|从内存读到变量|
1. **movq 是拷贝，不是移动**（不会清空源）。
2. **禁止内存对内存直接传送。**  
    必须借助寄存器中转。
3. **AT&T 语法**使用 `movq 源, 目标`。  
    Intel 语法会写成 `mov 目标, 源`。
### Memory Addressing Modes
汇编寻址模式的本质是“如何算出要访问的内存地址”。
- **简单形式**：`(R)` 或 `D(R)`，即 `基址 + 偏移`。
- **完整形式**：`D(Rb, Ri, S)`，即 `基址 + 索引×比例 + 偏移`。
这种灵活的寻址方式让 CPU 可以高效访问数组、结构体、栈变量等复杂数据结构。
#### Simple Memory Addressing Modes（简单寻址模式）
##### Normal 形式
`(R)` → `Mem[Reg[R]]`
**含义：**
- 括号 `()` 表示“取内存地址中的值”。
- 寄存器 `R` 存放了内存地址。
- 即：**取寄存器 `R` 指向的内存内容。**
```asm
movq (%rcx), %rax
```
相当于c语言
```c
rax = *rcx
```
- `%rcx`：保存一个地址。
- `(%rcx)`：这个地址中存放的内容（即“解引用”）。
- `movq (%rcx), %rax`：把该内容加载进 `%rax`。
##### Displacement 形式
`D(R)` → `Mem[Reg[R] + D]`
**含义：**
- 在寄存器 `R` 指定的基础地址上，加上一个**固定偏移量 D**。
- 常用于访问结构体成员或数组中某个元素。
```asm
movq 8(%rbp), %rdx
```
相当于c语言
```c
rdx = *(rbp + 8);    // 从 rbp+8 的地址读取数据
```
- `%rbp`：通常是栈帧基地址（base pointer）。
- `8(%rbp)`：偏移 8 个字节的内存位置。
- 常用于函数局部变量或参数的访问。
#### Complete Memory Addressing Modes（完整寻址模式）
通用格式：
`D(Rb, Ri, S)`
对应计算方式
`Mem[Reg[Rb] + S * Reg[Ri] + D]`
**含义：**
- `Rb`（Base Register）：基址寄存器（base）
- `Ri`（Index Register）：索引寄存器（index）
- `S`（Scale）：比例因子（1, 2, 4, 8）
- `D`（Displacement）：常数偏移量
> 这四个部分共同决定访问的**最终内存地址**。

例：
```asm
movq 16(%rax, %rbx, 8), %rdx
```
计算方式
```ini
Address = 16 + %rax + 8 * %rbx
```
相当于：
```c
rdx = *(rax + 8*rbx + 16);
```
![[Pasted image 20251013111623.png]]
%rax就是直接看0x100
带上括号就是以0x100作为地址去看，所以应该是0xFF
0x104就是地址，直接看是0xAB
\$0x108因为带了\$所以它是立即数应该是它本身，为0x108
![[Pasted image 20251013112134.png]]
![[Pasted image 20251013112420.png]]
# Arithmetic & logical operations
## Address Computation Instruction
**`leaq`（Load Effective Address）**。  
虽然看起来像是“加载（load）”指令，但其实它**不访问内存**，而是用来**做地址或算术计算**。
`leaq` 是一条“假装访问内存、实则做加法”的指令。  
它能在不影响标志位的情况下高效实现 `x + k*y + c` 形式的算术计算或地址生成。
### 指令形式
`leaq Src, Dst`
- `Src`：一个**地址表达式（address mode expression）**，例如 `8(%rbx,%rcx,4)`
- `Dst`：结果存放的目标寄存器
- 含义：
    > 把地址表达式计算出的“地址值”放入寄存器 `Dst` 中，  
    > **但不去访问该地址对应的内存内容**。\
## 主要用途
### 计算地址而不访问内存
相当于取变量的地址
```c
p = &x[i]
```
在汇编中可编译成：
```asm
leaq (%rdi,%rsi,4), %rax   # rax = rdi + 4*rsi
```
这里 `leaq` 只是把地址算出来放入寄存器，不去“读内存”。
### 执行简单的算术运算
编译器经常利用 `leaq` 来实现**加法和乘法的组合**，形式为：

```nginx
x + k*y   （其中 k = 1, 2, 4, 或 8）
```
> 因为 `leaq` 支持「Base + Scale × Index + Displacement」寻址模式，  
> 所以可以高效地实现线性表达式的计算，而不影响标志位（Condition Codes）。

示例：
```c
long m12(long x) {
    return x * 12;
}
```
编译成汇编：
```asm
leaq (%rdi, %rdi, 2), %rax   # rax = rdi + 2*rdi = 3x
salq $2, %rax                # 左移 2 位 = 乘以 4 → 3x * 4 = 12x
```
**解释：**
1. `leaq (%rdi,%rdi,2), %rax`：计算 `x + 2x = 3x`
2. `salq $2, %rax`：左移两位，相当于 `3x * 4 = 12x`
3. 结果保存在 `%rax`，作为函数返回值。
## 常见算数与逻辑运算指令
![[Pasted image 20251013114317.png]]
![[Pasted image 20251013114439.png]]
## 例子
```c
long arith(long x, long y, long z)
{
    long t1 = x + y;
    long t2 = z + t1;
    long t3 = x + 4;
    long t4 = y * 48;
    long t5 = t3 + t4;
    long rval = t2 * t5;
    return rval;
}
```
### 寄存器参数传递约定

|参数|寄存器|
|---|---|
|`x`|`%rdi`|
|`y`|`%rsi`|
|`z`|`%rdx`|
### 编译器生成的汇编代码
```asm
arith:
    leaq (%rdi,%rsi), %rax        # t1 = x + y
    addq %rdx, %rax               # t2 = z + t1
    leaq (%rsi,%rsi,2), %rdx      # t4 部分:  y + 2*y = 3y
    salq $4, %rdx                 # t4 = 3y << 4 = y * 48
    leaq 4(%rdi,%rdx), %rcx       # t5 = (x + 4) + t4
    imulq %rcx, %rax              # rval = t2 * t5
    ret
```

|汇编指令|含义|对应的 C 表达式|寄存器结果|
|---|---|---|---|
|`leaq (%rdi,%rsi), %rax`|计算 `x + y`|`t1 = x + y`|`%rax = t1`|
|`addq %rdx, %rax`|加上 `z`|`t2 = z + t1`|`%rax = t2`|
|`leaq (%rsi,%rsi,2), %rdx`|计算 `y + 2*y = 3*y`|临时用于 `t4`|`%rdx = 3y`|
|`salq $4, %rdx`|左移 4 位，相当于乘以 16|`t4 = 3y * 16 = 48y`|`%rdx = t4`|
|`leaq 4(%rdi,%rdx), %rcx`|计算 `(x + 4) + t4`|`t5 = (x + 4) + t4`|`%rcx = t5`|
|`imulq %rcx, %rax`|相乘|`rval = t2 * t5`|`%rax = rval`|
|`ret`|返回|—|返回值 `%rax`|
寄存器使用总结

|寄存器|用途|说明|
|---|---|---|
|`%rdi`|`x`|函数第 1 个参数|
|`%rsi`|`y`|函数第 2 个参数|
|`%rdx`|`z`、`t4`|第 3 个参数；后被重用于 `t4 = y * 48`|
|`%rax`|`t1`、`t2`、`rval`|中间结果与返回值|
|`%rcx`|`t5`|存放 `t5 = (x + 4) + y * 48`|

**重点指令讲解**
- **`leaq`**（Load Effective Address）  
    用于**计算地址或线性表达式**，但不访问内存。  
    在这里被巧妙地用作“算术加法优化器”：
    - `leaq (%rdi,%rsi), %rax` → `rax = x + y`
    - `leaq 4(%rdi,%rdx), %rcx` → `rcx = x + 4 + rdx`
- **`salq`**（Shift Arithmetic Left）  
    相当于乘以 2 的幂：`salq $4` 就是乘以 16。
- **`imulq`**  
    真正执行一次乘法：`rval = t2 * t5`。
**核心思想：**
- `leaq` 用来“算加法 + 乘以常数”，不用访问内存；
- `salq` 代替乘以 2ⁿ；
- `imulq` 仅用于真正的乘法。

![[Pasted image 20251013115704.png]]
