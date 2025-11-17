# Memory Layout
![[Pasted image 20251103100352.png]]
# Buffer Overflow




## String Library Code
`gets()`的实现：
```c
/* Get string from stdin */
char *gets(char *dest)
{
    int c = getchar();
    char *p = dest;
    while (c != EOF && c != '\n') {
        *p++ = c;
        c = getchar();
    }
    *p = '\0';
    return dest;
}
```
- `gets()` 从标准输入（stdin）中读取字符；
- 遇到换行符 `'\n'` 或文件结束符 `EOF` 时停止；
- 把读到的内容依次写入 `dest` 指向的缓冲区；
- 最后在字符串末尾加上 `'\0'`；
- 返回 `dest`（字符串的起始地址）。

- `gets()` 的最大问题是 —— 它**无法限制读取的字符数量**。  
	也就是说，如果输入的字符比 `dest` 缓冲区能容纳的多，就会导致 **缓冲区溢出（Buffer Overflow）**。
- 这种漏洞在历史上被攻击者频繁利用，是 **经典的安全漏洞来源**。
- 类似的还有：
	- `strcpy`, `strcat`：复制或拼接字符串时不检查目标数组大小；
	- `scanf`, `fscanf`, `sscanf`：如果使用 `%s` 而不指定长度限制，也会导致溢出。

- 实际漏洞情景：
```c
/* Echo Line */
void echo()
{
    char buf[4];      /* Way too small! */
    gets(buf);        /* ❌ No length check! */
    puts(buf);
}

void call_echo() {
    echo();
}
```
- 这个函数 `echo()`：
	1. 定义了一个长度为 4 的字符数组 `buf`；
	2. 使用 `gets()` 从标准输入读取字符串；
	3. 然后用 `puts()` 打印它。
- 问题是：  
	`gets()` 不会限制输入长度。  
	无论你输入多少字符，它都会往 `buf` 里写，哪怕超过了 `buf` 的容量。
	![[Pasted image 20251103102321.png]]
![[Pasted image 20251103102843.png]]
- 最上面是上层函数（`main`）的栈帧。
- 紧接着是 **Return Address（返回地址）** —— 当 `echo()` 返回时 CPU 跳回这里。
- 再下面是保存的 `%ebp`（旧帧指针）和其它被保存的寄存器（例如 `%ebx`）。
- 最下方的浅紫色区域是 `echo` 自己的局部变量区，**其中 `buf` 占 4 字节**，图中标为 `[0][1][2][3]`（地址从低到高或高到低取决于平台）。
- 箭头 `%ebp` 指示当前帧基址寄存器，常用来寻址局部变量和访问保存的寄存器 / 返回地址。
重要结论：`buf` 在栈上，紧靠着保存的寄存器和返回地址 —— 如果向 `buf` 写入超出它容量的数据，就会先覆盖保存的寄存器，继续写会覆盖 `%ebp`，再进一步就覆盖返回地址。
简化汇编：
```perl
echo:
    pushl %ebp            # 保存旧的 EBP（建立栈帧）
    movl  %esp, %ebp      # ebp <- esp（建立新的帧指针）
    pushl %ebx            # 保存 %ebx（callee-saved）
    subl  $20, %esp       # 在栈上分配局部空间（给 buf 等）
    leal  -8(%ebp), %ebx  # 计算 buf 的地址（例如 buf 在 ebp-8）
    movl  %ebx, (%esp)    # 将 buf 地址压入栈作为 gets 的参数
    call  gets            # 调用 gets(buf)
    ...

```
解释关键点：
- `subl $20, %esp` 为局部变量分配空间（这里示例分配了 0x14 字节）。
- `leal -8(%ebp), %ebx` 把 `buf` （假设在 `ebp-8`）的地址放到 `%ebx`。
- `movl %ebx, (%esp)` 是把参数（buf 指针）放到栈上，随后 `call gets` 使用这个指针
- `gets` 会把 stdin 的数据写到这个 `buf` 指向的位置 —— 但不做长度检查，所以可能覆盖 `ebp` 上方的保存区和返回地址。

如何一步步破坏控制流？
```css
buf[0] ... buf[3]  <-- 正常写入区域（4 bytes）
saved %ebx
saved %ebp
return address    <-- gets 写得更长会覆盖这里 -> 控制流被篡改
```
- 写入多于 `buf` 空间的数据会先覆盖 `saved %ebx`，继续覆盖 `saved %ebp`，再继续覆盖 `return address`。
- 如果攻击者能精确写入新的返回地址，就能在 `echo` 返回时把执行流跳到任意地址（典型的代码注入/重定向攻击）。
![[Pasted image 20251103104344.png]]

![[Pasted image 20251103104408.png]]
![[Pasted image 20251103104419.png]]
### 栈溢出总结
- 程序运行时每次函数调用都会在栈上分配一个 **栈帧**，栈帧里有：局部变量（比如 `char buf[64]`）、函数保存的寄存器（例如旧的 RBP）、以及**返回地址**（返回到调用者的指令地址）。
    
- 有些不安全的输入函数（`gets()`、早期 `strcpy()` 未检查长度的用法等）会把超长输入写进栈上分配的缓冲区，如果写入的字节超过缓冲区大小，后面的字节就会“溢出”并覆盖栈上紧随其后的数据（pad、保存的寄存器、返回地址等）。
    
- 如果能覆盖到**返回地址**，当函数 `ret` 时，CPU 会从栈中取出这个被覆盖的地址并跳转到那里执行。攻击者可以把返回地址改成任意代码的位置，从而劫持程序控制流（比如跳到某个攻击者控制的函数 `smash()` 或者注入的 shellcode / ROP 链）。
### 如何构造溢出字符
- **确定缓冲区与返回地址的相对偏移**：也就是从缓冲区开始写到栈上“重要位置”（常见是 saved RBP 或 saved RIP/return address）之间的字节数。幻灯片里示意为“24 bytes”之类的偏移。
    
- **填充（padding）**：先写入足够的字节把栈填满直到要覆盖的位置（通常是任意字符或 NOP），这保证下一部分刚好落在返回地址处。
    
- **覆盖返回地址**：把想要的目标地址的字节写进返回地址的位置。注意：在 x86/x86-64 上内存是**小端（little-endian）**，地址要按字节低位到高位的顺序写入。
    
- （可选）**放入 shellcode / ROP 链**：如果不能直接跳到现成的可执行代码段，攻击者可能把机器码（shellcode）放在缓冲区里，然后把返回地址改为缓冲区地址；或使用“ret2libc”/ROP 技术把现有库函数组合起来实现复杂行为而不用注入代码。  
    幻灯片中展示了 hex 字节流（先是很多可见字符作为 padding，然后是若干字节代表目标函数地址）——这是教学里常用的“攻击字符串示例”。
    ![[Pasted image 20251103114011.png]]
    ![[Pasted image 20251103114052.png]]

## Protection
### Avoid Overflow Vulnerabilities in Code
- 将gets替换为fgets
- 将strcpy替换为strncpy
- 不使用带有%s的scanf
	- 用fgets读字符串
	- 或使用%ns来限定
	- 
### System-Level Protections Can Help
*Randomized stack offsets*
1. 原理
	- 程序启动时，操作系统在用户栈（stack）、堆（heap）、共享库（libc）、可执行文件基址等处加入一个随机偏移量（offset），使这些段的虚拟地址在不同进程/不同次运行间不同。
	- 因此攻击者**无法可靠地预测**某个目标数据（比如栈上 shellcode 的确切地址、或 libc 中 `system()` 的地址）在哪里，从而难以把返回地址准确改写到可控位置。
2. 为什么能挡住栈溢出利用
	- 经典溢出利用（把返回地址改成指向栈上已写入的 shellcode）依赖于**地址可预测**。ASLR 把地址变成随机的，攻击者很难命中正确地址，攻击失败或崩溃。
	- 与不可执行栈（NX/DEP）结合时，攻击者不能简单把 shellcode 放栈并跳到它上面。
3. 常见的绕过
	- 随机熵有限：如果系统只使用少量熵，攻击者可通过**暴力试探**（多次尝试）或**信息泄露**（泄露地址空间信息）来降低随机性。
	- 信息泄露漏洞：若程序泄露某个地址（比如打印出 libc 地址或泄露回显），攻击者可以算出其它地址，从而恢复可预测性。
	- 不可执行栈 + ASLR 仍然可能被 ROP（返回导向编程）利用 —— 利用已存在的代码片段（gadgets）而非在栈上执行注入代码，尤其当库地址可预测或可泄露时。
	- 内核/平台差异：某些平台对 ASLR 的实现、熵大小不一样，效果也不同。

*Non-executable memory*
1. 原理：通过硬件（CPU 的 **NX** 位，或 x86-64 的页表执行权限）和操作系统的页表属性，把某些内存页标记为 **非可执行**，即使页里有可读的数据，CPU 也不能当成指令去执行。
2. 效果：如果程序试图跳转/调用到这些被标记为不可执行的区域（例如栈上注入的 shellcode），CPU 会触发异常（通常是 `SIGSEGV`），程序立即崩溃，从而阻止“把栈当作代码执行”的经典代码注入攻击。
3. 实现：
	- 硬件层面叫 **NX (No eXecute)**，微软称 **DEP (Data Execution Prevention)**；
	- 策略上也叫 **W^X**（写时不可执行 / Write xor Execute）：一个页要么可写要么可执行，不同时具备。
![[Pasted image 20251103112143.png]]
![[Pasted image 20251103112152.png]]
![[Pasted image 20251103112202.png]]
### Stack Canaries Can Help
在函数的局部变量和返回地址之间，**放一个随机的特殊值（称作金丝雀）**。  
函数结束前（执行 `ret` 前），程序会**检查这个值是否被改动**。
1. 原理
	1. 正常情况下，`canary` 的值保持不变；
	2. 如果发生了**缓冲区溢出**，攻击者往往会覆盖到返回地址；
	3. 但要覆盖返回地址，就会**顺带破坏金丝雀值**；
	4. 程序检测到金丝雀被篡改，就会立即报错并终止执行（防止利用）。
2. 实现：
	1. 编译时开启：`gcc -fstack-protector example.c -o example`
	2. 运行时表现：
```csharp
Type a string: 0123456
0123456                ✅ 正常

Type a string: 012345678
*** stack smashing detected ***  ❌ 栈被破坏，程序终止
```
