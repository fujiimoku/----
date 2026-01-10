### 第14章：16位 MS-DOS 编程 (核心：INT 21h)
这一章全是“背参数”。所有的 DOS 功能调用都通过 `INT 21h` 触发，功能号放在 **AH** 寄存器中 。
#### 1. 屏幕输出 (Output)
- **输出单个字符** (AH = 02h):
    - `MOV AH, 02h`
    - `MOV DL, 'A'` -> **DL** 存放要显示的字符。
    - `INT 21h`
        
    - _考点：记得是 DL 不是 AL。_
        
- **输出字符串** (AH = 09h) **(超高频考点)**:
    
    - `MOV AH, 09h`
        
    - `MOV DX, OFFSET myString` -> **DS:DX** 指向字符串地址。
        
    - `INT 21h`
        
    - _注意：字符串必须以_ `'$'` _字符结尾，否则会乱码！_
        
- **向文件/设备写数据** (AH = 40h):
    
    - 既能写文件，也能写屏幕（使用句柄 1）。
        
    - `MOV AH, 40h`
        
    - `MOV BX, 1` -> **BX** = 文件句柄 (1 代表标准输出/屏幕)。
        
    - `MOV CX, count` -> **CX** = 要写的字节数。
        
    - `MOV DX, OFFSET buffer` -> **DS:DX** = 数据缓冲区地址。
        

#### 2. 键盘输入 (Input)

- **读单个字符 (回显)** (AH = 01h):
    
    - `INT 21h` -> 等待按键，字符存入 **AL**。
        
- **读缓冲字符串** (AH = 0Ah) **(难点)**:
    
    - 这是读取一行输入最常用的方法。
        
    - **数据结构要求**：必须定义一个结构，第一个字节存“最大容量”，第二个字节系统会填“实际输入长度”，后面是缓冲区。
        
    - `MOV AH, 0Ah`
        
    - `MOV DX, OFFSET myStruct` -> **DS:DX** 指向该结构。
        

#### 3. 文件操作 (File I/O) (记清楚寄存器)

- **创建/打开文件** (AH = 716Ch):
    
    - 这是一个扩展功能，比老式的 3Ch/3Dh 更强大。
        
    - `MOV AX, 716Ch`
        
    - `MOV BX, accessMode` (0=读, 1=写, 2=读写) 。
        
    - `MOV DX, action` (1=打开, 2=截断, 10h=创建) 。
        
    - `MOV SI, OFFSET fileName` -> **DS:SI** 指向文件名 (注意这里是 SI)。
        
    - _返回：成功时 AX = 文件句柄 (Handle)。_
        
- **读取文件** (AH = 3Fh):
    
    - `MOV AH, 3Fh`
        
    - `MOV BX, handle` -> **BX** = 句柄。
        
    - `MOV CX, maxBytes` -> **CX** = 最大读取字节数。
        
    - `MOV DX, OFFSET buffer` -> **DX** = 缓冲区。
        
    - _返回：AX = 实际读取的字节数 (若为0表示读到了文件末尾 EOF)。_
        
- **移动文件指针** (AH = 42h):
    
    - `MOV AH, 42h`
        
    - `MOV AL, method` (0=从头, 1=从当前, 2=从尾) 。
        
    - `MOV CX:DX, offset` -> 32位偏移量 (CX高位, DX低位)。
        

---

### 第16章：BIOS 级编程 (INT 10h, 16h, 33h)

BIOS 比 DOS 更底层，不可重定向 I/O。

#### 1. 键盘服务 (INT 16h)

- **等待按键** (AH = 10h):
    
    - `INT 16h` -> 阻塞等待。
        
    - 返回：**AH** = 扫描码 (Scan Code), **AL** = ASCII 码 。
        
    - _考点：能区分扫描码(物理按键位置)和ASCII码(字符含义)。_
        
- **检查缓冲区** (AH = 11h):
    
    - `INT 16h` -> 不阻塞。
        
    - 返回：**ZF=0** 表示有按键，**ZF=1** 表示无按键。常用于轮询循环。
        

#### 2. 视频服务 (INT 10h)

- **设置光标位置** (AH = 02h):
    
    - `MOV AH, 02h`
        
    - `MOV BH, 0` (页号)。
        
    - `MOV DH, row` (行), `MOV DL, col` (列) -> **DX** 控制坐标 。
        
- **写图形像素** (AH = 0Ch):
    
    - 用于画图。
        
    - `MOV AH, 0Ch`
        
    - `MOV AL, color` (颜色值) 。
        
    - `MOV CX, x`, `MOV DX, y` (CX=列/X, DX=行/Y) 。
        

#### 3. 鼠标服务 (INT 33h)

- **复位鼠标** (AX = 0000h) 。
    
- **显示鼠标** (AX = 0001h) 。
    
- **获取状态** (AX = 0003h):
    
    - 返回：**BX** = 按键状态 (位0=左键, 位1=右键), **CX** = X坐标, **DX** = Y坐标。
        

---

### 第17章：高级 DOS 编程技巧

#### 1. 内存段定义 (Segments)

- **简化定义** (Simplified):
    
    - `.MODEL small/large...`
        
    - `.STACK 1024`
        
    - `.CODE`, `.DATA`
        
    - 适合大多数情况。
        
- **显式定义** (Explicit):
    
    - `Name SEGMENT ... Name ENDS`。
        
    - 必须使用 `ASSUME` 伪指令告诉汇编器哪个段寄存器对应哪个段 (例如 `ASSUME ds:myData`) 。
        

#### 2. 中断处理 (Interrupt Handling)

- **中断向量表 (IVT)**:
    
    - 位置：内存 **00000h - 003FFh**。
        
    - 大小：每个表项 **4字节** (2字节 Offset + 2字节 Segment)。
        
    - 计算公式：表项地址 = `中断号 * 4`。
        
- **修改中断向量** (自定义中断):
    
    1. `CLI` (关中断，防止修改途中被打断) 。
        
    2. `MOV AH, 35h` -> 获取旧向量 (保存在 ES:BX)，用于恢复 。
        
    3. `MOV AH, 25h` -> 设置新向量 (DS:DX 指向你的中断处理函数) 。
        
    4. `STI` (开中断)。
        

#### 3. 硬件端口 I/O

- 直接读写硬件寄存器。
    
- **OUT 指令**: `OUT port, AL` (将 AL 的值发给端口) 。
    
- **IN 指令**: `IN AL, port` (从端口读值到 AL)。
    
- 常识：端口 **60h** 是键盘数据端口 。