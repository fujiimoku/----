# 堆栈操作
- **基本概念:**
    - **LIFO:** 后进先出 (Last-In, First-Out) 。
    - **生长方向:** 内存地址**向下生长** 。即：压栈时地址减小（32位为ESP-4），出栈时地址增大 。
    - **关键寄存器:**
        - **SS (Stack Segment):** 堆栈段。
        - **ESP (Stack Pointer):** 堆栈指针，永远指向栈顶元素 。
- **核心指令 (PUSH / POP):**
	- **PUSH Operand:**
	    1. `ESP` 减 4 (32位环境下)。
	    2. 将 Operand 的值复制到 `ESP` 指向的内存位置 。
	- **POP Operand:**
	    1. 将 `ESP` 指向的值复制到 Operand。
	    2. `ESP` 加 4 。
	- **注意:** PUSH 和 POP 必须成对使用，且顺序相反 (LIFO)，否则会导致堆栈不平衡，程序崩溃 。
- **高级堆栈指令:**
    - **PUSHFD / POPFD:** 专门用于压入/弹出 **EFLAGS** (标志寄存器) 。        
    - **PUSHAD / POPAD:** 一次性压入/弹出所有 **32位通用寄存器** (EAX, ECX, EDX, EBX, ESP, EBP, ESI, EDI) 。_(常用于保护现场)_
# 过程定义与调用
- 基本语法
```
Sample PROC
    ; 代码体
    ret
Sample ENDP
```
- **CALL 与 RET 的底层逻辑:**
    - **CALL MySub:**
        1. 将**返回地址** (即 CALL 的下一条指令的地址 EIP) **压入堆栈**。
        2. 将被调用过程的地址修改进 **EIP** (跳转) 。
    - **RET:**
        1. 从堆栈**弹出**返回地址给 **EIP**。
        2. 程序跳回调用处继续执行 。
- **USES 操作符:**
    - 作用：自动生成 PUSH/POP 代码来保护寄存器。
    - 写法：`MyProc PROC USES ecx esi`。(表示需要保护ecx和exi寄存器)
    - 效果：汇编器会在 PROC 开头自动插入 `push ecx`, `push esi`，在 RET 前插入 `pop esi`, `pop ecx` 。
# 链接库与64位编程
- **链接 (Linking):** 将源代码编译成的 `.obj` 文件与库文件 (`.lib`) 结合，生成 `.exe` 。
- **64位调用约定 (x64 Calling Convention) — 重点差异:**
    - **参数传递:** 前4个参数**不通过堆栈**，而是依次存放在寄存器 **RCX, RDX, R8, R9** 中 。
    - **影子空间 (Shadow Space):** 调用者必须在堆栈上预留至少 **32字节** 的空间 。
    - **堆栈对齐:** 调用时 RSP 必须 16字节对齐 。
# 布尔与比较指令
- **布尔运算指令:**
    - **AND:** 逻辑与。**用途:** 清零特定位 (Masking/掩码) 。
        - 例: `AND AL, 0Fh` (保留低4位，清零高4位)。
    - **OR:** 逻辑或。**用途:** 置位 (Setting bits) 。
        - 例: `OR AL, 80h` (将最高位置1)。
    - **XOR:** 异或。**用途:**
        1. 翻转位 (Toggling bits) 。
        2. 自身异或清零: `XOR EAX, EAX` (比 `MOV EAX, 0` 更快且机器码更短)。
    - **NOT:** 取反 (全部位 0变1, 1变0) 。
- **测试与比较 （非破坏性操作）:**
    - **TEST:** 进行 AND 运算，**但不改变操作数**，只更新标志位。
        - 用途: 检查某一位是否为1 (如 `TEST AL, 1` 检查最低位) 。
    - **CMP:** 进行 SUB (减法) 运算，**但不改变操作数**，只更新标志位。
        - 用途: 比较大小 (如 `CMP EAX, EBX`) 。
# 条件跳转
- **基本跳转:**
    - **JZ / JE:** 结果为零/相等时跳转 (Zero Flag = 1) 
    - **JNZ / JNE:** 结果不为零/不相等时跳转
    - **JC:** 有进位时跳转 (Carry Flag = 1)
- **无符号比较跳转 (Unsigned):**
    - **JA (Above):** 大于
    - **JB (Below):** 小于 
    - **JBE**：小于等于
- **有符号比较跳转 (Signed):**
    - **JG (Greater):** 大于
    - **JL (Less):** 小于 
- **BT指令**：位测试指令，语法 `BT bitBase, n`，将操作数的第n位复制到CF，用于检测特定位的状态（如 `bt AX, 9`检测AX的bit9，JC跳转）
# 条件循环 计数器与标志位双重控制
- **逻辑核心:** 它们有两个退出条件，满足**任一**即可退出。
    1. **ECX = 0** (计数器跑完了)。
    2. **标志位条件不满足**。
- **指令区分:**
    - **LOOPE / LOOPZ (相等/为零时循环):**
	    - 操作：ECX减1
        - 继续循环条件：`ECX > 0` **且** `ZF = 1` 。
        - _用途：查找数组中第一个**不等于**某值的元素。_
    - **LOOPNE / LOOPNZ (不等/非零时循环):**
	    - 操作：ECX减1
        - 继续循环条件：`ECX > 0` **且** `ZF = 0` 。
        - _用途：查找数组中第一个**等于**某值的元素（找到了 ZF就变1，循环结束）。_
- 寄存器规则
	- 32 位模式用 ECX 作为计数器，16 位实地址模式用 CX，64 位模式用 RCX；循环中需保护标志位时，可通过 PUSHFD/POPFD 实现。
### 条件结构与复合表达式
- **块结构 IF 语句实现**
    - 高级语言 IF-ELSE 可直接翻译为 “CMP + 条件跳转” 组合，
	    - 例如`if(op1==op2) X=1 else X=2`，
	    - 对应汇编：`cmp eax,op2 → jne L1 → mov X,1 → jmp L2 → L1: mov X,2`。
	    需要使用反向判断，也就是说明确不成立时的去向，因为成立则可以直接顺序执行，注意**CPU 不能直接在两个内存地址（变量）之间进行比较**，因此需要先把一个搬到寄存器，然后寄存器和op2比较
- **AND 复合表达式（短路求值）**
    - 遵循 “先判断第一个表达式，为假则跳过第二个”，优化实现可通过 “反向判断 + 直接穿透” 减少指令（如`cmp al,bl → jbe next → cmp bl,cl → jbe next → mov X,1`），比传统实现精简 29%。
# 控制流伪指令
- **.IF / .ELSE / .ENDIF:** 汇编器会自动生成 `CMP` 和条件跳转指令（如 `JBE`, `JLE`）。
    - _注意：汇编器会根据变量类型（DWORD vs SDWORD）自动选择生成无符号跳转(JB)还是有符号跳转(JL)。_
- **.REPEAT ... .UNTIL:** 先执行后判断 (do-while)。
- **.WHILE ... .ENDW:** 先判断后执行 (while)。
- **有符号/无符号自动适配**：操作数为无符号变量（DWORD）时，MASM 生成无符号跳转（JBE）；为有符号变量（SDWORD）时生成有符号跳转（JLE）；寄存器操作数可通过`SDWORD PTR`强制指定有符号比较。
# 移位与循环移位
#### A. 移位 (Shift) — 丢弃移出的位
- **SHL (逻辑左移):** 右边补 **0**。用于 **乘以 2** 。
- **SHR (逻辑右移):** 左边补 **0**。用于 **无符号数除以 2** 。
- **SAL (算术左移):** 等同于 SHL 。
- **SAR (算术右移) — 特殊:**
    - 左边补 **符号位** (即最高位是1就补1，是0就补0)。
    - 用于 **有符号数除以 2** (保留正负号) 。
#### B. 循环移位 (Rotate) — 这里的位“转圈圈”
- **ROL (循环左移):** 最高位移入最低位，同时也移入 **CF** 。
- **ROR (循环右移):** 最低位移入最高位，同时也移入 **CF** 。
#### C. 带进位循环 (Rotate Carry) — CF 参与转圈
- **RCL (带进位循环左移):** CF 移入最低位，最高位移入 CF (实际上是9位或17位在转圈) 。
- **RCR (带进位循环右移):** CF 移入最高位，最低位移入 CF 。
#### D. 双精度移位 (SHLD / SHRD) — 高级操作
- **SHLD dest, source, count:**
    - 把 `dest` 左移，右边空出的位用 `source` 的高位填充。**注意：`source` 的值不变** 。
- **SHRD:** 同理，向右移，用 `source` 的低位填补高位 。
# 乘法除法
#### A. 乘法 (MUL / IMUL)
- **MUL (无符号):**
    - **8位:** `MUL BL` $\rightarrow$ `AL * BL` $\rightarrow$ 结果存 **AX**。
    - **16位:** `MUL BX` $\rightarrow$ `AX * BX` $\rightarrow$ 结果存 **DX:AX** (高位DX, 低位AX)。
    - **32位:** `MUL EBX` $\rightarrow$ `EAX * EBX` $\rightarrow$ 结果存 **EDX:EAX**。
    - **64位:** `MUL RBX` $\rightarrow$ `RAX * RBX` $\rightarrow$ 结果存 **RDX:RAX**。
- **IMUL (有符号):**
    - 功能与 MUL 类似，但处理有符号数。
    - **特殊用法 (32位模式):** IMUL 支持 2个或3个操作数（类似 `IMUL EAX, EBX, 5`），这是唯一一个可以直接把结果存到指定寄存器的乘法指令 3。

#### B. 除法 (DIV / IDIV)
做除法前，必须**扩展被除数**！否则会发生“除法溢出”错误。
- **操作数规则:** 指令只给**除数** (Divisor)，被除数 (Dividend) 和商/余数 (Quotient/Remainder) 是固定的。
    - **16位除以8位:** 被除数 **AX** $\div$ `r/m8` $\rightarrow$ 商 **AL**, 余 **AH**。
    - **32位除以16位:** 被除数 **DX:AX** $\div$ `r/m16` $\rightarrow$ 商 **AX**, 余 **DX**。
    - **64位除以32位:** 被除数 **EDX:EAX** $\div$ `r/m32` $\rightarrow$ 商 **EAX**, 余 **EDX**。    
- **符号扩展指令 (必背):** 在做 **有符号除法 (IDIV)** 之前，必须先把被除数的高位填满符号位。
    - **CBW:** Byte $\rightarrow$ Word (AL $\rightarrow$ AX)。
    - **CWD:** Word $\rightarrow$ Doubleword (AX $\rightarrow$ DX:AX)。
    - **CDQ:** Doubleword $\rightarrow$ Quadword (EAX $\rightarrow$ EDX:EAX)。
    - _考题示例: `MOV EAX, -100` 接着做除法，如果不加 `CDQ`，EDX 里的垃圾数据会导致结果错误。_
# 堆栈框架
#### A. 标准堆栈框架构建 (Manual Setup)
一个标准的函数过程如下 ：
1. **参数入栈:** 调用者 `PUSH` 参数。
2. **调用:** `CALL` 指令（自动 PUSH 返回地址）。
3. **保护 EBP:** `PUSH EBP` (保存上层函数的基址)。
4. **设置 EBP:** `MOV EBP, ESP` (把当前栈顶设为新基址，以后参数和变量都靠 EBP 找)。
5. **预留局部变量:** `SUB ESP, N` (给局部变量腾出 N 字节空间) 。
#### B. 地址计算 (寻址公式) 
在函数内部，如何找到参数和变量？
- **参数 (Parameters):** 在 EBP 的**上面** (地址比 EBP 大)。
    - `[EBP + 8]`: 第一个参数 (因为 `[EBP+4]` 是返回地址，`[EBP]` 是旧 EBP)。
    - `[EBP + 12]`: 第二个参数。
- **局部变量 (Local Variables):** 在 EBP 的**下面** (地址比 EBP 小)。
    - `[EBP - 4]`: 第一个局部变量。
#### C. 高级指令 (ENTER / LEAVE)
这两条指令是上述步骤的“宏” 。
- **ENTER N, 0:** 相当于 `push ebp`, `mov ebp, esp`, `sub esp, N`。
- **LEAVE:** 相当于 `mov esp, ebp` (释放局部变量), `pop ebp` (恢复旧基址)。
# 调用约定
- **C 调用 (C Call):**
    - **调用者 (Caller)** 负责清理堆栈。
    - 特征: `CALL AddTwo` 后面紧跟 `ADD ESP, 8` (把参数占用的空间由调用者手动加回去) 。
    - 优点: 支持可变参数 (如 printf)。
- **StdCall (Standard Call):**
    - **被调用者 (Callee)** 负责清理堆栈。
    - 特征: 函数最后用 `RET N` (如 `RET 8`)，返回时 CPU 自动把 ESP 加上 N 。
    - _Windows API 大多使用这种方式。_
# 高级伪指令
这些指令让汇编像写 C 语言一样简单，但在 64位模式下通常不能用。
- **INVOKE:** 一行代码代替 Push 参数 + Call 。
- **ADDR:** 配合 INVOKE 使用，传递变量地址 (类似 C 的 `&`) 。
    - _注意: 局部变量取地址必须用 `LEA` 指令，不能用 `OFFSET`，因为局部变量在栈里，地址是动态的_ 。
- **LOCAL:** 自动定义局部变量，不用手写 `[EBP-4]`

