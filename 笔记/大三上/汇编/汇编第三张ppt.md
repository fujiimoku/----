### 第一部分：字符串处理指令 (String Primitive Instructions) [P1 - P17]
- **5组核心指令 (必须记住名字和功能)** [P3]:
    - **MOVSB/MOVSW/MOVSD**: 移动数据 (Move String Byte/Word/Doubleword)。
    - **CMPSB/CMPSW/CMPSD**: 比较数据 (Compare String)。
    - **SCASB/SCASW/SCASD**: 扫描/搜索数据 (Scan String)。通常用于在字符串中找特定字符。
    - **STOSB/STOSW/STOSD**: 存储数据 (Store String)。通常用于初始化数组。
    - **LODSB/LODSW/LODSD**: 加载数据 (Load String)。把内存数据载入累加器(AL/AX/EAX)。
- **关键寄存器与标志位** [P4-P6]:
    - **ESI**: 源索引寄存器 (Source Index)，指向源数据。
    - **EDI**: 目标索引寄存器 (Destination Index)，指向目标位置。
    - **方向标志位 (Direction Flag, DF)**:
        - **CLD** 指令 (Clear Direction Flag) -> DF=0 -> 地址**自动增加** (从前向后处理)。
        - **STD** 指令 (Set Direction Flag) -> DF=1 -> 地址**自动减少** (从后向前处理)。
- **重复前缀 (REP Prefixes)** [P7-P10]:
    - **REP**: 无条件重复 (通常配合 MOVS, STOS)。重复次数由 **ECX** 寄存器控制。
    - **REPE / REPZ**: 相等时重复 (Repeat while Equal/Zero)。常用于 CMPS (比较两个字符串是否相同)。
    - **REPNE / REPNZ**: 不相等时重复 (Repeat while Not Equal/Zero)。常用于 SCAS (查找特定字符)。

### 第二部分：数组与二维数组 (Arrays) [P18 - P27]
这部分重点是**寻址方式**，即如何计算内存地址
- **基址变址操作数 (Base-Index Operand)** [P19]:
    - 格式：`[Base + Index]`
    - 用途：访问结构体数组等。
- **相对基址变址 (Base-Index-Displacement)** [P22-P23]:
    - 格式：`[Base + Index + Displacement]`
    - 常用于二维数组。
- **二维数组的内存布局** [P24-P26]:
    - 汇编中没有真正的二维数组，都是一维线性存储的。
    - **核心计算公式** (假设行号为Row, 列号为Col):
        - 地址偏移 = `(Row * NumberOfColumns) + Col`
        - _考试若有计算题，记得区分数据类型大小（Byte是1, Word是2, Dword是4），计算出的偏移量可能需要乘以数据类型的字节数。_
### 第三部分：搜索与排序算法 (Searching and Sorting) [P28 - P31]
- **冒泡排序 (Bubble Sort)** [P29-P31]:
    - **原理**：成对比较相邻元素，如果顺序错误就交换 (Exchange)。
    - **关键指令**：`CMP` (比较), `XCHG` (交换)。
    - **特点**：适用于小数组。
- **二分查找 (Binary Search)** [P28]:
    - **特点**：适用于**已排序**的大数组。
    - _PPT中仅提到了概念，重点在于知道它比冒泡排序更适合大数组查找。_

### 第四部分：结构体 (Structures) [P32 - P46]
这部分类似C语言的struct，重点是定义的语法和如何访问成员。
- **定义语法** [P37]:
    代码段
    ```
    name STRUCT
      field type ?
    name ENDS
    ```
- **常用操作**:
    - **声明变量** [P40]: `worker Employee <...>` (尖括号内是初始值)。
    - **引用成员** [P43-P44]: 使用点号 `.`，例如 `mov eax, worker.Years`。
    - **关键运算符** [P43]:
        - `TYPE`: 返回结构体或字段的字节大小。
        - `SIZEOF`: 返回整个结构体的大小。
    - **嵌套结构体 (Nested Structures)** [P45]: 结构体里套结构体，访问时连用点号，如 `rect1.UpperLeft.X`。

### 第五部分：联合体 (Unions) [P47 - P49]
- **核心概念** [P47]:
    - 类似结构体，但**所有字段共享同一个内存起始地址** (Offset 0)。
    - 语法：`UNION ... ENDS`。
- **用途**: 提供对同一数据的不同访问方式 (例如既可以看作一个DWORD，也可以看作4个BYTE)。
### 第六部分：宏 (Macros) [P51 - P61]
宏就是“代码替换”，在汇编前预处理阶段展开，不是函数调用（没有压栈出栈的开销）。
- **定义与调用** [P53-P54]:
    - **定义格式**:
        ```
        宏名 MACRO [参数1, 参数2, ...]
          ; 汇编指令
        ENDM
        ```
    - **调用**: 直接写 `宏名 参数值`。
- **原理**: 汇编器会把宏调用处的代码**原样替换**成宏定义里的代码。
### 第七部分：宏的高级用法 (Advanced Macros) [P62 - P79]
这部分考试常考填空或选择，特别是那几个奇怪的符号。
- **条件汇编指令 (Conditional-Assembly Directives)** [P63-P71]:
    - **IF / ELSE / ENDIF**: 如果条件为真，才汇编这段代码。
    - **IFB <参数>**: (If Blank) 如果参数**为空**，则为真。常用于检查宏调用时是否漏传参数。
    - **IFIDN \<A>, \<B>**: (If Identical) 如果字符串A和B**完全相同**（区分大小写），则为真。常用于防止寄存器冲突（如 `IFIDNI <dest>, <EDX>`）。
- **4个关键操作符 (必须分清)** [P72-P76]:
    - **`&` (Substitution)**: **替换/连接符**。用于在字符串中拼接参数。例如 `Group_&code` -> `Group_A`。
    - **`%` (Expansion)**: **展开符**。强制先计算表达式的值，再作为文本传给宏。例如 `%(5*10)` 会传 `50` 而不是字符串 `5*10`。
    - **`<>` (Literal-Text)**: **字面量符**。把一串内容当成**一个**参数，即使里面有逗号。例如 `mWrite <"Line 1", 0dh, 0ah>`。
    - **`!` (Literal-Character)**: **转义符**。让特殊字符（如 `>`）变成普通字符。   
### 第八部分：重复汇编块 (Repeat Blocks) [P80 - P88]
这部分指令不是运行时循环，而是**在汇编期间让编译器帮你把代码复制粘贴N遍**。
- **WHILE 表达式**: 当表达式为真时，重复生成代码块。
- **REPEAT 次数**: 固定重复生成代码N次。
- **FOR 参数, <列表>**: 遍历列表中的每一项生成代码。例如 `FOR color, <red, blue, green>`。
- **FORC 参数, <字符串>**: **按字符**遍历字符串生成代码。例如 `FORC char, <123>` 会分别对 1, 2, 3 生成代码。
### 第九部分：Win32 控制台编程 (Win32 Console Programming) [P89 - P100]
从这里开始进入Windows环境，重点是**API调用**。
- **基础概念** [P92-P94]:
    - 程序运行在保护模式。
    - 数据类型映射：`HANDLE`, `DWORD` 都是 32位整数。
- **标准句柄 (Standard Handles)** [P95-P96]:
    - **STD_INPUT_HANDLE**: 标准输入（键盘）。
    - **STD_OUTPUT_HANDLE**: 标准输出（屏幕）。
    - **GetStdHandle**: 获取句柄的函数。
        - 用法: `INVOKE GetStdHandle, STD_OUTPUT_HANDLE` -> 句柄会放在 **EAX** 中。
- **输入输出函数 (核心API)** [P97-P100]:
    - **ReadConsole**: 从控制台读取字符。
    - **WriteConsole**: 向控制台写入字符。
- **坐标结构体** [P99]:
    - **COORD**: 包含 `X`, `Y` (Word类型) 的坐标结构，用于定位光标。
    - **SMALL_RECT**: 定义矩形区域（左, 上, 右, 下），用于窗口位置。
### 第十部分：控制台高级操作 (Console Manipulation) [P101 - P114]
这部分主要讲怎么控制黑框框（控制台）的大小、颜色和光标。
- **屏幕缓冲区 (Screen Buffer)** [P103, P105]:
    - 控制台显示的只是缓冲区的一部分。
    - **GetConsoleScreenBufferInfo**: 获取当前窗口大小、光标位置等信息的“万能”函数 [P105]。
- **控制光标 (Cursor)** [P109-P110]:
    - **SetConsoleCursorPosition**: 移动光标位置 (X, Y)。
    - `CONSOLE_CURSOR_INFO` 结构体：控制光标的**粗细** (1-100%) 和 **可见性** (Visible)。
- **控制颜色**:
    - **SetConsoleTextAttribute**: 设置后续输出文字的前景色和背景色 [P111]
### 第十一部分：文件操作 (File Manipulation) [P115 - P122] **(重点)**
Windows API 中处理文件的“四大金刚”，考试必考函数名。
- **CreateFile** [P116-P119]:
    - **功能**：既能**创建**新文件，也能**打开**现有文件。
    - **返回值**：成功返回 **Handle** (句柄)，失败返回 `INVALID_HANDLE_VALUE`。
    - **关键参数**：`GENERIC_READ/WRITE` (读写模式)，`OPEN_EXISTING/CREATE_ALWAYS` (打开方式)。
- **ReadFile** [P120]: 从文件读数据到缓冲区。
- **WriteFile** [P121]: 把缓冲区数据写入文件。
- **SetFilePointer** [P122]: 移动文件读写指针（例如移动到文件末尾进行追加写入）。
### 第十二部分：时间与日期 (Time and Date) [P123 - P126]
- **SYSTEMTIME 结构体** [P125]: 包含年、月、日、时、分、秒、毫秒。
- **GetLocalTime / SetLocalTime**: 获取/设置系统时间。
- **Sleep** [P126]: 让程序暂停指定的毫秒数 (ms)。
- **GetTickCount**: 返回系统启动到现在经过的毫秒数（常用于计算程序运行时间）。
### 第十三部分：图形界面编程 (Graphical Windows Application) [P128 - P144] **(难点)**
从这里开始，程序从“黑框框”变成了“窗口程序”。这是**事件驱动**的编程模型。
- **核心概念**:
    - **链接选项**: 必须用 `/SUBSYSTEM:WINDOWS` 而不是 Console [P131]。
    - **MessageBox** [P129-P130]: 弹出一个简单的对话框（有确定按钮和图标）。
- **两个核心函数 (必须分清)**:
    1. **WinMain** [P136]: **程序的入口**。负责初始化窗口、显示窗口，并启动**消息循环 (Message Loop)**。
    2. **WinProc** [P137, P142]: **消息处理函数**。系统把鼠标点击、键盘按下等事件发给它，它负责处理（用 `WM_LBUTTONDOWN`, `WM_CLOSE` 等常量判断事件类型）。
- **关键结构体**:
    - **MSGStruct** [P133]: 存放消息内容。
    - **WNDCLASS** [P134]: 定义窗口的“模子”（图标、背景色、处理函数指针等）。
### 第十四部分：动态内存管理 (Dynamic Memory) [P145 - P149]
汇编里的 `malloc` 和 `free`。
- **Heap (堆)**: 用于运行时动态分配内存。
- **关键流程**:
    1. **GetProcessHeap**: 拿到当前进程的堆句柄 [P147]。
    2. **HeapAlloc**: 分配内存 [P148]。
    3. **HeapFree**: 释放内存 [P149]。
### 第十五部分：浮点数处理 (Floating-Point Unit) [P151 - P163]
这部分主要考浮点数在内存里怎么存，以及怎么用FPU指令算数。
- **IEEE 浮点数格式** [P152-P154]:
    - **单精度 (Single Precision, 32-bit)**: 类似 C 语言的 `float`。
        - 结构：1位符号 (Sign) + 8位指数 (Exponent) + 23位尾数 (Significand)。
        - **指数偏移 (Bias)**: 127。
    - **双精度 (Double Precision, 64-bit)**: 类似 C 语言的 `double`。
- **FPU 寄存器栈** [P158-P159]:
    - FPU 有8个数据寄存器 (R0-R7)，像**栈 (Stack)** 一样工作。
    - 当前栈顶叫 **ST(0)**，下一个是 ST(1)，以此类推。
- **核心指令 (记名字)**:
    - **FLD** (Load): 把内存的浮点数**压入**栈顶 [P159]。
    - **FST** (Store): 把栈顶数据**复制**到内存 [P160]。
    - **FSTP** (Store and Pop): 把栈顶数据存入内存并**弹出**。
    - **FADD / FADDP**: 浮点加法 [P162]。
### 第十六部分：x86 指令编码 (Instruction Encoding) [P164 - P172]
这部分比较底层，通常考“指令由哪几部分组成”。
- **指令格式** [P165]:
    - **Opcode (操作码)**: 唯一**必须**有的部分 (例如 `B8` 代表 `MOV EAX, imm`)。
    - **Mod R/M 字节**: 也就是 "Mode Register/Memory"，用来告诉CPU操作数是在寄存器里还是内存里 [P171]。
    - **Immediate Data**: 立即数（常数）。
