# Mechanisms
- 过程调用需要考虑：控制权转义、传递参数、内存管理
- RSP与RBP
	- RSP：栈指针寄存器（又叫做栈顶指针寄存器），该指针指 向系统中最上面一个栈帧的栈顶。 
	- RBP：帧指针寄存器（又叫做栈底指针寄存器、基址指针寄 存器），该指针指向系统中最上面一个栈帧的栈底。 (Optional) 
	- 因此，RSP与RBP之间，是系统中最上面的栈帧。
# Stack Structure
## 位置与方向
**栈（stack）是在内存里的**，  
**而 `%rsp` 是一个寄存器，保存“栈顶的地址”。**
- x86的栈来说，栈顶是低地址位
```mathematica
高地址 ↑
        ┌──────────────┐ ← 栈底（Stack “Bottom”）
        │              │
        │    ...       │
        │              │
        ├──────────────┤
        │    top       │ ← %rsp 指向的地方
低地址 ↓ └──────────────┘
```
- **Stack Bottom** 是固定的、在高地址；
- **Stack Top** 是当前可用的最低地址；
- **%rsp (stack pointer)** 指向栈顶（即**最后压入的元素**）。
- 栈的增长方向：
	- 当有新数据压入栈时，地址会减少。
	- 因此栈是向下增长的：新数据进入 → 栈顶往下移动；数据弹出 → 栈顶往上移动。
## push
1. 读取源操作数 Src：出要压入栈的值（如某寄存器内容）
2. %rsp -= 8：栈顶向下移动八个字节。
3. `pushq %rbx`表示先将%rsp减8，再把%rbx的值写入到\[%rsp]所指向的内存
## pop
1. 读取 \[%rsp] 的值：取出当前栈顶的值；
2. 把它复制到目标寄存器 Dest；
3. %rsp += 8：栈顶“上移”，腾出这 8 字节空间；
4. 注意：值仍然**留在原内存中**，只是逻辑上不再属于栈。
5. `popq %rbx`表示：把 \[%rsp] 的内容复制到 %rbx，然后 %rsp 增加 8。
# Calling Conventions
## Passing control
### Procedure Control Flow
函数调用：call label
执行 `call label` 时，CPU 会自动做两件事：
1. **压栈返回地址**
    - 把“下一条指令的地址”（即调用点的下一行）压入栈中。
    - 就是未来执行完函数后该回到的地方。
2. **跳转到被调用函数**
    - 程序控制流跳转到 `label` 对应的函数入口。
![[Pasted image 20251027101807.png]]
- 位置：multstore 中，正在到达
```makefile
400544: call 400550 <mult2>
400549: mov %rax,(%rbx)   ; ← call 返回后要执行这一条
```
- 寄存器：
	- %rip = 0x400544（即 call 指令地址）
	- %rsp = 0x120（栈顶在高地址端，右侧示意 0x130/0x128/0x120）
- 将要发生：执行 call 400550。
- call 会先把 返回地址（下一条指令的地址 0x400549）压入栈，然后跳到 0x400550。
![[Pasted image 20251027102219.png]]
call 的两个原子动作：
1. `push return_addr` → `%rsp = 0x120 - 8 = 0x118`，并写入  
    `[0x118] = 0x400549`
2. `jmp 0x400550` → `%rip = 0x400550`
此时在 `mult2`：
`400550: mov %rdi,%rax ... 400557: ret`
寄存器与栈：
- `%rip = 0x400550`
- `%rsp = 0x118`，栈顶单元里存着**返回地址 0x400549**
![[Pasted image 20251027102230.png]]
`mult2` 执行到
`400557: ret`
此刻：
- `%rip = 0x400557`
- `%rsp = 0x118`（顶端仍是 0x400549）
执行 `ret` 的两个原子动作：
1. 读出 `[rsp]` → 取到 `0x400549`
2. `%rsp = %rsp + 8 = 0x120`（弹栈）并把刚读出的地址 **跳转** 给 `%rip`
![[Pasted image 20251027102242.png]]
 \#4：返回到调用点之后
`ret` 完成后：
- `%rip = 0x400549`（也就是 `call` 后的那条指令）
- `%rsp = 0x120`（栈已恢复到调用前的值）
- 控制流继续执行：
`400549: mov %rax,(%rbx)`
小结：
- **返回地址** = `call` **下一条**指令的地址（此例 0x400549）。
- **call** = “push 返回地址；跳到目标”。
- **ret** = “从栈顶弹出地址到 `%rip`；`%rsp += 8`”。
## passing data
***此处睡着了***
![[Pasted image 20251027102631.png]]
![[Pasted image 20251027103153.png]]
## Managing local data
为什么程序调用函数要用栈、怎么用

- 当函数多次被调用时，如何保存每一次调用的状态（局部变量、参数、返回点）：使用栈
- 每一次函数调用，都会在栈上分配一块称为 **frame（栈帧）** 的区域：
	- 用来保存该次调用的状态，包括： 
	    - **函数参数**
	    - **局部变量**
	    - **返回地址**
	    - （有时还有保存的寄存器）
当函数返回时，它的栈帧就会被销毁，栈指针 `%rsp` 上移到调用者的栈帧。
内存是以帧的形式来组织的，每一个函数的运行实例都有一个独立的帧
![[Pasted image 20251027104711.png]]
![[Pasted image 20251027104719.png]]
![[Pasted image 20251027104730.png]]
![[Pasted image 20251027104737.png]]
![[Pasted image 20251027104748.png]]
![[Pasted image 20251027104810.png]]
![[Pasted image 20251027104815.png]]
![[Pasted image 20251027104822.png]]
![[Pasted image 20251027104843.png]]
![[Pasted image 20251027104853.png]]
![[Pasted image 20251027104901.png]]
![[Pasted image 20251027105159.png]]
- 上来六个寄存器全都压栈，这是把寄存器的值存到栈上（因为16个寄存器有两组，一种是想用就用，另一种是要把原来的值在栈上保存一下才能用）。
- rsp-24，开辟了一个全新的栈上的存储空间（三个位置）
- move没涉及栈
- lea的这些在进行算数运算
- 16行是把rax里的数据放到栈顶
- 18行是把rdx里的数据放到栈顶后一项（8（%rsp）意思是rsp+8，8是偏移量）

![[Pasted image 20251027110239.png]]


![[Pasted image 20251027110939.png]]
- rsp-16，在栈上开辟两个位置
- 把15213放到了栈的次顶，可知它的地址是rsp加8
- 这两步对应上面标红的
![[Pasted image 20251027111246.png]]
- 把第二个参数放进了esi（默认是rsi）
- 然后把rsp+8（15213的地址）放进rdi
- Aside 1: movl $3000, %esi 
	- Remember, movl-> %exxzeros out high order 32 bits. 
	- Why use movlinstead of movq? 1 byte shorter.
- Aside 2: leaq 8(%rsp), %rdi
	- Computes %rsp+8
![[Pasted image 20251027111746.png]]
![[Pasted image 20251027111754.png]]
![[Pasted image 20251027111802.png]]
![[Pasted image 20251027111811.png]]
![[Pasted image 20251027111818.png]]

当一个函数调用另一个函数时，**寄存器里的数据会不会被破坏？如果会，应该谁来负责保存？**
### 问题背景
当函数 **yoo** 调用另一个函数 **who** 时：
- **yoo** → 调用者（caller）
- **who** → 被调用者（callee）

在调用前：
```
movq $15213, %rdx   # yoo 想临时用 %rdx 存一个值
call who            # 调用 who
addq %rdx, %rax     # 调用后继续用 %rdx
```
但是在 `who` 里：
```
subq $18213, %rdx   # who 也用了 %rdx
ret
```
于是问题出现了：
> who 改动了 %rdx 的值，yoo 想继续用 %rdx 的原值，却发现它被改了。
### 原因
因为寄存器是 **CPU 全局资源**，函数调用时默认**不会自动保存**寄存器内容。  
如果每个函数都随意使用寄存器，**调用链会互相覆盖数据**，造成计算错误。
### 解决方案
为了解决这个问题，体系结构（如 **x86-64 System V ABI**）规定：
> 每个寄存器都有明确的“保存责任”，要么由调用者保存，要么由被调用者保存。

#### 1. Caller-Saved Registers（调用者保存）
也叫 **“Call-Clobbered”**。  
规则：
- 调用者在调用前，如果还要用某寄存器，就**自己先保存起来（通常压栈）**；
- 调用结束后再恢复回来；
- 被调用者可以随意使用这些寄存器。
```
# yoo 想保护 %rdx
pushq %rdx          # 保存
call who
popq %rdx           # 恢复
```
这些寄存器通常用于临时计算、参数传递：`%rax, %rcx, %rdx, %rsi, %rdi, %r8–%r11`
#### 2. Callee-Saved Registers（被调用者保存）
也叫 **“Call-Preserved”**。  
规则：
- 被调用者在使用这些寄存器之前，必须**先把旧值保存（通常 push 到栈上）**；
- 返回前**再恢复**；
- 调用者可以假设这些寄存器在调用前后不会变。
```
who:
    pushq %rbx         # 保存
    subq $18213, %rdx
    popq %rbx          # 恢复
    ret
```
这些寄存器通常用于长期保存变量或基址：`%rbx, %rbp, %r12–%r15`

![[Pasted image 20251027113105.png]]

# Illustration of Recursion
```c
long pcount_r(unsigned long x) {
    if (x == 0)
        return 0;
    else
        return (x & 1) + pcount_r(x >> 1);
}
```
```asm
pcount_r:
    movl  $0, %eax        # 准备返回值 = 0
    testq %rdi, %rdi      # 判断 x 是否为 0（%rdi 保存参数 x）
    je    .L6             # 若为 0，跳转到终止返回
    pushq %rbx            # 保存 %rbx（callee-saved）
    movq  %rdi, %rbx      # %rbx = x
    andl  $1, %ebx        # %rbx = x & 1（提取最低位）
    shrq  %rdi            # x >>= 1，为递归参数
    call  pcount_r        # 调用自身
    addq  %rbx, %rax      # %rax = %rax + (x & 1)
    popq  %rbx            # 恢复 %rbx
.L6:
    rep; ret              # 返回
```
1. 递归终止条件
	- 在前三行，逻辑：
		- 如果 `x == 0`，就直接返回 0。
		- `%rdi` 是参数寄存器，`testq` 检查它是否为 0。
		- `%rax` 是返回值寄存器（System V 约定）。
2. 递归调用前准备
	- pushq %rbx到shrq  %rdi，逻辑：
		- `%rbx` 保存当前的 `(x & 1)`；
		- `%rdi` 修改为 `(x >> 1)` 传给下一次递归
		- 在递归前用 `pushq %rbx` 把 %rbx 保存起来（因为它是 **callee-saved register**）。
3. 执行递归调用：
	- call，此时：
		- 函数再次进入 `pcount_r`；
		- 返回后，`%rax` 中存放递归结果；
		- `%rbx` 仍保存当前层的 `(x & 1)`。
4. 合并结果并返回：
	- 逻辑：
		- 把当前位的结果 `(x & 1)` 加到递归返回值上；
		- 恢复 `%rbx`；
		- 返回 `%rax`（这是最终的结果）。
每次递归都会在栈上开一个栈帧，当递归返回时，栈一层层弹出，每一层恢复%rbx并累加结果。


