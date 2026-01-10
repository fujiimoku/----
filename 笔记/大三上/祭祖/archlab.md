
```
# Loop header
xorq %rax, %rax        # count = 0;
andq %rdx, %rdx
jle Done               # len <=0 直接返回

# 展开4次的主循环：一次处理4个元素
Loop4:
# 处理第1个元素
mrmovq (%rdi), %r10
rmmovq %r10, (%rsi)
andq %r10, %r10
jle Skip1
iaddq $1, %rax
Skip1:

# 处理第2个元素（直接用偏移地址，无需中间src++）
mrmovq 8(%rdi), %r11
rmmovq %r11, 8(%rsi)
andq %r11, %r11
jle Skip2
iaddq $1, %rax
Skip2:

# 处理第3个元素
mrmovq 16(%rdi), %r8
rmmovq %r8, 16(%rsi)
andq %r8, %r8
jle Skip3
iaddq $1, %rax
Skip3:

# 处理第4个元素
mrmovq 24(%rdi), %r9
rmmovq %r9, 24(%rsi)
andq %r9, %r9
jle Skip4
iaddq $1, %rax
Skip4:

# 批量更新指针和len（4个元素=32字节）
iaddq $32, %rdi        # src +=4（4*8=32）
iaddq $32, %rsi        # dst +=4
iaddq $-4, %rdx        # len -=4
jg Loop4               # 分支次数减少为1/4

# 处理剩余元素（len mod4 = 1~3个）
Remainder:
irmovq $3, %r10        # 第一步：将立即数3加载到临时寄存器%r10
andq %r10, %rdx        # 第二步：%rdx = %rdx & %r10（等价于len mod4）
jle Done
irmovq $1, %r11
Loop1:
mrmovq (%rdi), %r10
rmmovq %r10, (%rsi)
andq %r10, %r10
jle SkipRem
iaddq $1, %rax
SkipRem:
iaddq $8, %rdi
iaddq $8, %rsi
subq %r11, %rdx
jg Loop1
```
正确性上只有20个过了，
1. **“越界访问” (Buffer Overflow) - 最主要的原因**
    
    - **现象**：如果数组长度只有 2 (`len=2`)，你的代码会直接进入 `Loop4`。
        
    - **后果**：代码会尝试读取第 3 和第 4 个元素（`16(%rdi)` 和 `24(%rdi)`），但这些地址超出了数组范围，导致程序读取垃圾数据甚至崩溃。
        
    - **修正**：在进入 `Loop4` 之前，必须先检查 `len` 是否大于等于 4。
        
2. **循环判断逻辑错误**
    
    - **现象**：你使用了 `iaddq $-4, %rdx` 然后 `jg Loop4`（大于0就跳转）。
        
    - **举例**：假设 `len=5`。
        
        - 进入 Loop4，处理完前 4 个。
            
        - `rdx` 变为 $5 - 4 = 1$。
            
        - 执行 `jg Loop4`：因为 $1 > 0$，**程序会再次进入 Loop4**。
            
        - 第二次 Loop4 试图处理剩下的 1 个元素，却硬要读写 4 个，导致越界。
            
    - **修正**：需要使用“预减法”逻辑，或者调整跳转条件为“剩余长度 >= 4”。



```asm
# 优化说明：
# 1. 用iaddq替代"irmovq+addq/subq"，减少指令数和数据依赖；
# 2. 循环展开4次（性能优化），但增加前置长度检查（避免越界）；
# 3. 重构主循环逻辑：先判断len≥4再处理，解决跳转条件倒置问题；
# 4. 剩余元素处理覆盖1~3个元素，兼容任意数组长度；
# 5. 每个元素使用独立临时寄存器（%r10/%r11/%r8/%r9），避免寄存器冲突。
```

```asm
# Loop header
xorq %rax, %rax        # count = 0;
andq %rdx, %rdx
jle Done               # len <=0 直接返回

# 主循环前置检查：仅当len≥4时，才进入Loop4处理4个元素
MainCheck:
irmovq $4, %r10        # 加载常量4到临时寄存器
subq %r10, %rdx        # 预减4：rdx = len - 4（判断是否≥4）
jl RemainderRestore    # len-4 < 0 → 原len<4，恢复rdx后处理剩余元素
jge Loop4              # len-4 ≥0 → 原len≥4，进入主循环处理4个元素

# 展开4次的主循环：仅处理4个元素（已确保len≥4）
Loop4:
# 处理第1个元素（%r10）
mrmovq (%rdi), %r10
rmmovq %r10, (%rsi)
andq %r10, %r10
jle Skip1
iaddq $1, %rax
Skip1:

# 处理第2个元素（%r11）
mrmovq 8(%rdi), %r11
rmmovq %r11, 8(%rsi)
andq %r11, %r11
jle Skip2
iaddq $1, %rax
Skip2:

# 处理第3个元素（%r8）
mrmovq 16(%rdi), %r8
rmmovq %r8, 16(%rsi)
andq %r8, %r8
jle Skip3
iaddq $1, %rax
Skip3:

# 处理第4个元素（%r9）
mrmovq 24(%rdi), %r9
rmmovq %r9, 24(%rsi)
andq %r9, %r9
jle Skip4
iaddq $1, %rax
Skip4:

# 批量更新指针（4个元素=32字节）
iaddq $32, %rdi        # src +=4（4*8=32）
iaddq $32, %rsi        # dst +=4

# 再次检查剩余长度是否≥4（rdx已预减4，当前为len-4）
andq %rdx, %rdx
jge MainCheck          # 剩余长度≥4 → 继续处理下4个元素
jmp RemainderRestore   # 剩余长度<4 → 恢复rdx后处理剩余元素

# 恢复rdx（预减的4加回，得到剩余元素数）
RemainderRestore:
irmovq $4, %r10
addq %r10, %rdx        # rdx = 原剩余长度（0~3）
andq %rdx, %rdx
jle Done               # 剩余0个 → 直接返回

# 处理剩余元素（1~3个）
Remainder:
irmovq $1, %r11        # 临时寄存器存储1，用于subq递减
Loop1:
# 处理1个剩余元素（%r10）
mrmovq (%rdi), %r10
rmmovq %r10, (%rsi)
andq %r10, %r10
jle SkipRem
iaddq $1, %rax
SkipRem:
# 更新指针和len
iaddq $8, %rdi
iaddq $8, %rsi
subq %r11, %rdx        # len--
jg Loop1               # 剩余元素>0 → 继续处理
```

Average CPE	11.04

```
# You can modify this portion
# 一次性加载常用立即数（用于双寄存器指令的中转）
irmovq $4, %r10        # 存储常量4（主循环长度判断）
irmovq $2, %r11        # 存储常量2（剩余元素展开判断）
irmovq $1, %r12        # 存储常量1（subq递减用）
xorq %rax, %rax        # count = 0;
andq %rdx, %rdx
jle Done               # len <=0 直接返回

# 主循环前置检查：仅当len≥4时，进入Loop4处理4个元素
MainCheck:
subq %r10, %rdx        # 预减4：rdx = len - 4（%r10=4，双寄存器合法）
jl RemainderRestore    # len-4 < 0 → 原len<4，恢复rdx后处理剩余元素
jge Loop4              # len-4 ≥0 → 原len≥4，进入主循环

# 主循环（4次展开，指令重排优化+格式修正）
Loop4:
# 并行读取4个元素（无依赖，流水线并行执行）
mrmovq (%rdi), %r8     # 元素1 → %r8
mrmovq 8(%rdi), %r9    # 元素2 → %r9
mrmovq 16(%rdi), %r13  # 元素3 → %r13
mrmovq 24(%rdi), %r14  # 元素4 → %r14

# 并行存储4个元素（无依赖，流水线并行执行）
rmmovq %r8, (%rsi)     # 元素1 → dst
rmmovq %r9, 8(%rsi)    # 元素2 → dst+8
rmmovq %r13, 16(%rsi)  # 元素3 → dst+16
rmmovq %r14, 24(%rsi)  # 元素4 → dst+24

# 并行判断4个元素是否为正（无依赖，流水线并行执行）
andq %r8, %r8          # 元素1判断（双寄存器合法）
andq %r9, %r9          # 元素2判断
andq %r13, %r13        # 元素3判断
andq %r14, %r14        # 元素4判断

# 计数更新（修正iaddq格式：必须带$立即数）
jle Skip1
iaddq $1, %rax         # 元素1为正，count++（$1是立即数，合法）
Skip1:
jle Skip2
iaddq $1, %rax         # 元素2为正，count++
Skip2:
jle Skip3
iaddq $1, %rax         # 元素3为正，count++
Skip3:
jle Skip4
iaddq $1, %rax         # 元素4为正，count++
Skip4:

# 批量更新指针（4个元素=32字节）
iaddq $32, %rdi        # src +=4（$32是立即数，iaddq合法）
iaddq $32, %rsi        # dst +=4

# 检查剩余长度是否≥4，继续循环
andq %rdx, %rdx
jge MainCheck
jmp RemainderRestore

# 恢复rdx（预减的4加回）
RemainderRestore:
addq %r10, %rdx        # rdx = 原剩余长度（0~3）（%r10=4，addq双寄存器合法）
andq %rdx, %rdx
jle Done

# 剩余元素处理（展开2次，格式修正）
Remainder:
Loop2:
# 修正andq格式：用%r11（存储$2）中转，避免立即数
andq %r11, %rdx        # 判断剩余元素数≥2？（%r11=2，双寄存器合法）
jl Loop1               # 剩余<2，跳至单元素处理

# 并行读取2个元素
mrmovq (%rdi), %r8     # 元素1 → %r8
mrmovq 8(%rdi), %r9    # 元素2 → %r9
# 并行存储2个元素
rmmovq %r8, (%rsi)
rmmovq %r9, 8(%rsi)
# 并行判断并计数（修正iaddq格式）
andq %r8, %r8
jle SkipRem2_1
iaddq $1, %rax         # 元素1为正，count++
SkipRem2_1:
andq %r9, %r9
jle SkipRem2_2
iaddq $1, %rax         # 元素2为正，count++
SkipRem2_2:
# 批量更新指针和len（修正subq格式：用%r11=2中转）
iaddq $16, %rdi        # src +=2（$16是立即数，合法）
iaddq $16, %rsi        # dst +=2
subq %r11, %rdx        # len -=2（%r11=2，双寄存器合法）
jg Remainder           # 剩余>0，继续处理

# 处理最后1个剩余元素（若有）
Loop1:
andq %rdx, %rdx
jle Done
mrmovq (%rdi), %r8
rmmovq %r8, (%rsi)
andq %r8, %r8
jle SkipRem1
iaddq $1, %rax         # 修正iaddq格式
SkipRem1:
iaddq $8, %rdi         # src +=1
iaddq $8, %rsi         # dst +=1
subq %r12, %rdx        # len--（%r12=1，双寄存器合法）
jg Loop1

```
正确性只过了五个

#### 1. 条件码被覆盖（Critical Logic Error）

你写了这样的代码：

代码段

```
# 并行判断
andq %r8, %r8     # 设置 CC (基于 r8)
andq %r9, %r9     # 设置 CC (基于 r9) -> 覆盖了 r8 的结果！
andq %r13, %r13   # 设置 CC (基于 r13) -> 覆盖了 r9 的结果！
andq %r14, %r14   # 设置 CC (基于 r14) -> 覆盖了 r13 的结果！

# 计数更新
jle Skip1         # 错误！这里使用的是最后一次 andq (r14) 的 CC！
iaddq $1, %rax
...
```

**解释**：CPU 只有**一组**条件码寄存器（ZF, SF, OF）。当你执行 `andq %r9, %r9` 时，上一条 `andq %r8, %r8` 产生的标志位就被彻底抹掉了。 **后果**：你的 `jle Skip1`、`jle Skip2` 等全部都是基于最后那个 `%r14` 的值在跳转，前面的判断全失效了。 **修正**：必须**配对使用**。`andq` 之后必须紧跟 `jle`。

#### 2. 使用了 Callee-Saved 寄存器（Convention Violation）

你使用了 `%r13` 和 `%r14`。 **规则**：在 x86-64/Y86-64 约定中，`%rbx`, `%rbp`, `%r12`, `%r13`, `%r14` 是 **被调用者保存（Callee-saved）** 寄存器。 **后果**：如果你不先 `pushq` 它们，直接使用会破坏调用者（Caller）的数据（在这个实验中，就是破坏了 `main` 或测试驱动的数据），导致测试直接挂掉。 **修正**：只使用 Caller-saved 寄存器：`%rax, %rcx, %rdx, %rdi, %rsi, %r8, %r9, %r10, %r11`。对于 4 路展开，`r8-r11` 刚好够用。

#### 3. 余数判断逻辑错误

你写了 `andq %r11, %rdx` （其中 %r11=2）。 **解释**：`andq` 是按位与，不是比较大小。

- 如果 `len=3` (二进制 11)，`3 & 2` = 2 (非零)，跳转逻辑可能还凑合。
    
- 如果 `len=1` (二进制 01)，`1 & 2` = 0 (零)，结果被误判。 **修正**：判断余数建议直接用 `iaddq` 配合条件跳转，或者简单的减法。

修改：
```
# ncopy.ys - Optimized 4-way unrolling with bubble removal
# ID: 2023011598

    # Loop header
    xorq %rax, %rax         # count = 0;
    iaddq $-4, %rdx         # 预减4，判断是否够进入主循环
    jl Remainder            # 不够4个，去处理余数

Loop4:
    # --- 第 1, 2 个元素 ---
    mrmovq (%rdi), %r8      # 读 1
    mrmovq 8(%rdi), %r9     # 读 2
    rmmovq %r8, (%rsi)      # 写 1
    rmmovq %r9, 8(%rsi)     # 写 2
    
    andq %r8, %r8           # 判 1 (现在配对了，安全)
    jle Check2
    iaddq $1, %rax
Check2:
    andq %r9, %r9           # 判 2
    jle Check34
    iaddq $1, %rax
Check34:

    # --- 第 3, 4 个元素 ---
    mrmovq 16(%rdi), %r10   # 读 3
    mrmovq 24(%rdi), %r11   # 读 4
    rmmovq %r10, 16(%rsi)   # 写 3
    rmmovq %r11, 24(%rsi)   # 写 4
    
    andq %r10, %r10         # 判 3
    jle Check4
    iaddq $1, %rax
Check4:
    andq %r11, %r11         # 判 4
    jle Update
    iaddq $1, %rax

Update:
    # 批量更新
    iaddq $32, %rdi
    iaddq $32, %rsi
    iaddq $-4, %rdx         # 再次预减
    jge Loop4               # 如果 len >= 0 (实际上是>=4)，继续

Remainder:
    # 恢复余数 (此时 rdx = len - 4)
    iaddq $4, %rdx          # 恢复真实长度 (0, 1, 2, 3)
    iaddq $-1, %rdx
    jl Done                 # 0个，直接结束

    # 剩余 1, 2, 3 个的处理 (巧妙利用 fall-through)
    # 这种写法叫 "Switch Statement" 风格，比循环更从容
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    mrmovq 16(%rdi), %r10   # 可能会读越界？没关系！
                            # 只有真正处理 3 个时才会用到 r10 的值
                            # 但是这里为了安全，我们用传统跳转表逻辑

    # 简单的余数处理逻辑 (安全版)
    # rdx 此时是 真实长度 - 1
    # rdx = 0 (剩1个), 1 (剩2个), 2 (剩3个)

    # 处理第 1 个 (所有余数情况至少有1个)
    mrmovq (%rdi), %r8
    rmmovq %r8, (%rsi)
    andq %r8, %r8
    jle Rem2Check
    iaddq $1, %rax

Rem2Check:
    iaddq $-1, %rdx         # 还有吗？
    jl Done                 # 没了个屁的
    
    # 处理第 2 个
    mrmovq 8(%rdi), %r8     # 复用 r8
    rmmovq %r8, 8(%rsi)
    andq %r8, %r8
    jle Rem3Check
    iaddq $1, %rax

Rem3Check:
    iaddq $-1, %rdx         # 还有吗？
    jl Done
    
    # 处理第 3 个
    mrmovq 16(%rdi), %r8
    rmmovq %r8, 16(%rsi)
    andq %r8, %r8
    jle Done
    iaddq $1, %rax
```

**优化策略：**

1. **交替读写**：`读1, 读2` -> `写1, 写2`，消除 Load-Use 气泡。
    
2. **配对判断**：`andq` 后紧跟 `jle`。
    
3. **使用合法寄存器**：只用 `%r8` 到 `%r11`。
    
4. **余数处理**：使用简单的 Fall-through 逻辑，不需要复杂的跳转。
   
   
Average CPE 8.40


```
# Loop header
    xorq %rax, %rax         # count = 0
    iaddq $-8, %rdx         # 预减 8，看够不够一次大循环
    jl RemainderRoot        # 不够 8 个，去处理余数

Loop8:
    # --- 前 4 个元素 (Batch A) ---
    mrmovq (%rdi), %r8      # 读 1
    mrmovq 8(%rdi), %r9     # 读 2
    mrmovq 16(%rdi), %r10   # 读 3
    mrmovq 24(%rdi), %r11   # 读 4
    
    rmmovq %r8, (%rsi)      # 写 1
    rmmovq %r9, 8(%rsi)     # 写 2
    rmmovq %r10, 16(%rsi)   # 写 3
    rmmovq %r11, 24(%rsi)   # 写 4
    
    andq %r8, %r8           # 判 1
    jle Check2a
    iaddq $1, %rax
Check2a:
    andq %r9, %r9           # 判 2
    jle Check3a
    iaddq $1, %rax
Check3a:
    andq %r10, %r10         # 判 3
    jle Check4a
    iaddq $1, %rax
Check4a:
    andq %r11, %r11         # 判 4
    jle Check5a
    iaddq $1, %rax
Check5a:

    # --- 后 4 个元素 (Batch B) ---
    mrmovq 32(%rdi), %r8    # 读 5 (复用 r8)
    mrmovq 40(%rdi), %r9    # 读 6
    mrmovq 48(%rdi), %r10   # 读 7
    mrmovq 56(%rdi), %r11   # 读 8
    
    rmmovq %r8, 32(%rsi)    # 写 5
    rmmovq %r9, 40(%rsi)    # 写 6
    rmmovq %r10, 48(%rsi)   # 写 7
    rmmovq %r11, 56(%rsi)   # 写 8
    
    andq %r8, %r8           # 判 5
    jle Check6b
    iaddq $1, %rax
Check6b:
    andq %r9, %r9           # 判 6
    jle Check7b
    iaddq $1, %rax
Check7b:
    andq %r10, %r10         # 判 7
    jle Check8b
    iaddq $1, %rax
Check8b:
    andq %r11, %r11         # 判 8
    jle Update
    iaddq $1, %rax

Update:
    iaddq $64, %rdi         # src += 8*8
    iaddq $64, %rsi         # dst += 8*8
    iaddq $-8, %rdx         # len -= 8 (预减)
    jge Loop8               # 如果还够 8 个，继续

# --- 余数处理：跳转树 (Jump Tree) ---
# 此时 rdx = len - 8。范围是 -8 到 -1。
# 我们把它恢复成 0 到 7，方便思考
RemainderRoot:
    iaddq $8, %rdx          # 恢复真实长度. rdx 现在是 0..7
    je Done                 # 0个，直接走
    
    # 二分查找树：先看是不是 < 4
    iaddq $-4, %rdx         # rdx -= 4
    jl LessThan4            # 如果 < 0，说明剩 0-3 个
    
    # --- 处理 4, 5, 6, 7 个 ---
    # rdx 现在的实际值: 0(是4), 1(是5), 2(是6), 3(是7)
    
    # 4,5,6,7 都有前 4 个元素，先处理掉前 4 个
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    mrmovq 16(%rdi), %r10
    mrmovq 24(%rdi), %r11
    rmmovq %r8, (%rsi)
    rmmovq %r9, 8(%rsi)
    rmmovq %r10, 16(%rsi)
    rmmovq %r11, 24(%rsi)
    
    andq %r8, %r8
    jle R4_2
    iaddq $1, %rax
R4_2:
    andq %r9, %r9
    jle R4_3
    iaddq $1, %rax
R4_3:
    andq %r10, %r10
    jle R4_4
    iaddq $1, %rax
R4_4:
    andq %r11, %r11
    jle CheckTail
    iaddq $1, %rax
CheckTail:
    # 此时处理完了前4个。看还剩几个？
    # rdx 依然是 0(4), 1(5), 2(6), 3(7)
    iaddq $-1, %rdx         # 减1
    jl Done                 # 如果之前是0(即只有4个)，现在-1变负，结束
    
    # 还有剩余，调整指针
    iaddq $32, %rdi
    iaddq $32, %rsi
    # 此时剩余 1, 2, 3 个 (对应原来的 5, 6, 7)
    # 巧妙逻辑：跳到 LessThan4 里面的逻辑复用代码！
    # 但要注意 rdx 的值。现在 rdx 是 0, 1, 2。
    # 我们直接跳到处理 0,1,2 的入口即可
    # 为了逻辑清晰，直接用 Fall-through 结构写在下面
    
    # 处理剩下的 1, 2, 3 个 (对应原5,6,7的尾巴)
    # rdx 现在是 0(剩1), 1(剩2), 2(剩3)
    jmp RemainderLeft       # 复用下面的代码

LessThan4:
    # --- 处理 1, 2, 3 个 ---
    # 进来时 rdx 是 len-4。
    # 范围: -3(剩1), -2(剩2), -1(剩3)
    # 我们加 2，把它变成 -1, 0, 1，方便判断
    iaddq $2, %rdx          
    # rdx: -1(剩1), 0(剩2), 1(剩3)
    
RemainderLeft:
    # 统一入口：rdx 分别为 -1(1个), 0(2个), 1(3个)
    
    jl RemOne               # -1 -> 剩1个
    je RemTwo               # 0  -> 剩2个
    
    # RemThree (剩3个)
    mrmovq 16(%rdi), %r8
    rmmovq %r8, 16(%rsi)
    andq %r8, %r8
    jle RemTwo
    iaddq $1, %rax
    
RemTwo:
    mrmovq 8(%rdi), %r8
    rmmovq %r8, 8(%rsi)
    andq %r8, %r8
    jle RemOne
    iaddq $1, %rax
    
RemOne:
    mrmovq (%rdi), %r8
    rmmovq %r8, (%rsi)
    andq %r8, %r8
    jle Done
    iaddq $1, %rax
```

52个ok其余是badcount

你的跳转表有两个入口来源：

1. **LessThan4**: 处理 1-3 个元素。此时 `%rdx` 被你调整为 `-1, 0, 1`。
    
2. **CheckTail**: 处理 5-7 个元素（先处理了4个，剩1-3个）。
    

**问题出在 `CheckTail` 传递给 `RemainderLeft` 的 `%rdx` 值上：**

- 假设 **len = 5**（剩 1 个）：
    
    - 在 `CheckTail` 处，`%rdx` 初始值为 `1`（因为之前减了4）。
        
    - 执行 `iaddq $-1, %rdx` 后，`%rdx` 变为 **0**。
        
    - 代码跳到 `RemainderLeft`。
        
    - 在 `RemainderLeft` 中，`0` 对应的是 `je RemTwo`。
        
    - **后果**：本来该复制 1 个，结果代码跑去复制了 2 个。**计算错误！**
        
- 假设 **len = 6**（剩 2 个）：
    
    - 同理，`%rdx` 变为 **1**，代码跑去执行 `RemThree`（默认分支），复制了 3 个。
      
```
# Loop header
    xorq %rax, %rax         # count = 0
    iaddq $-8, %rdx         # 预减 8
    jl RemainderRoot        # 不够 8 个，处理余数

Loop8:
    # --- Batch A (0-3) ---
    mrmovq (%rdi), %r8      # 读 1
    mrmovq 8(%rdi), %r9     # 读 2
    mrmovq 16(%rdi), %r10   # 读 3
    mrmovq 24(%rdi), %r11   # 读 4
    
    rmmovq %r8, (%rsi)      # 写 1
    rmmovq %r9, 8(%rsi)     # 写 2
    rmmovq %r10, 16(%rsi)   # 写 3
    rmmovq %r11, 24(%rsi)   # 写 4
    
    andq %r8, %r8           # 判 1
    jle Check2a
    iaddq $1, %rax
Check2a:
    andq %r9, %r9           # 判 2
    jle Check3a
    iaddq $1, %rax
Check3a:
    andq %r10, %r10         # 判 3
    jle Check4a
    iaddq $1, %rax
Check4a:
    andq %r11, %r11         # 判 4
    jle Check5a
    iaddq $1, %rax
Check5a:

    # --- Batch B (4-7) ---
    mrmovq 32(%rdi), %r8    # 读 5
    mrmovq 40(%rdi), %r9    # 读 6
    mrmovq 48(%rdi), %r10   # 读 7
    mrmovq 56(%rdi), %r11   # 读 8
    
    rmmovq %r8, 32(%rsi)    # 写 5
    rmmovq %r9, 40(%rsi)    # 写 6
    rmmovq %r10, 48(%rsi)   # 写 7
    rmmovq %r11, 56(%rsi)   # 写 8
    
    andq %r8, %r8           # 判 5
    jle Check6b
    iaddq $1, %rax
Check6b:
    andq %r9, %r9           # 判 6
    jle Check7b
    iaddq $1, %rax
Check7b:
    andq %r10, %r10         # 判 7
    jle Check8b
    iaddq $1, %rax
Check8b:
    andq %r11, %r11         # 判 8
    jle Update
    iaddq $1, %rax

Update:
    iaddq $64, %rdi         # src += 64
    iaddq $64, %rsi         # dst += 64
    iaddq $-8, %rdx         # len -= 8
    jge Loop8               # 继续循环

# --- 余数处理 ---
RemainderRoot:
    iaddq $8, %rdx          # 恢复真实长度 (0..7)
    je Done
    
    iaddq $-4, %rdx         # rdx -= 4
    jl LessThan4            # < 0 说明是 0-3
    
    # --- 处理 4, 5, 6, 7 ---
    # 先处理前 4 个
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    mrmovq 16(%rdi), %r10
    mrmovq 24(%rdi), %r11
    
    rmmovq %r8, (%rsi)
    rmmovq %r9, 8(%rsi)
    rmmovq %r10, 16(%rsi)
    rmmovq %r11, 24(%rsi)
    
    andq %r8, %r8
    jle R4_2
    iaddq $1, %rax
R4_2:
    andq %r9, %r9
    jle R4_3
    iaddq $1, %rax
R4_3:
    andq %r10, %r10
    jle R4_4
    iaddq $1, %rax
R4_4:
    andq %r11, %r11
    jle CheckTail
    iaddq $1, %rax

CheckTail:
    # 此时处理完了4个，检查还有没有剩余
    iaddq $-1, %rdx         # 这里的 rdx 是 0(len=4), 1(len=5)...
    jl Done                 # 如果是 -1 (即原len=4)，结束
    
    # 还有剩余 (len 5, 6, 7)
    iaddq $32, %rdi
    iaddq $32, %rsi
    
    # 【关键修复】再减 1，对齐 RemainderLeft 的预期值
    # 原来 rdx 是 0(5), 1(6), 2(7)
    # 现在变为 -1(5), 0(6), 1(7)
    iaddq $-1, %rdx         
    
    jmp RemainderLeft

LessThan4:
    # rdx 在这里是 -3(1), -2(2), -1(3)
    iaddq $2, %rdx          # 变为 -1(1), 0(2), 1(3)

RemainderLeft:
    # 入口预期: -1(剩1), 0(剩2), 1(剩3)
    jl RemOne
    je RemTwo
    
    # RemThree (剩3个)
    mrmovq 16(%rdi), %r8
    rmmovq %r8, 16(%rsi)
    andq %r8, %r8
    jle RemTwo              # Fall-through
    iaddq $1, %rax
    
RemTwo:     # (剩2个)
    mrmovq 8(%rdi), %r8
    rmmovq %r8, 8(%rsi)
    andq %r8, %r8
    jle RemOne              # Fall-through
    iaddq $1, %rax

RemOne:     # (剩1个)
    mrmovq (%rdi), %r8
    rmmovq %r8, (%rsi)
    andq %r8, %r8
    jle Done
    iaddq $1, %rax
```

Average CPE	7.91

```
# Loop header
    xorq %rax, %rax         # count = 0
    iaddq $-8, %rdx         # 预减 8
    jl RemainderRoot        # 不够 8 个，处理余数

Loop8:
    # --- Batch A (0-3) ---
    mrmovq (%rdi), %r8      # 读 1
    mrmovq 8(%rdi), %r9     # 读 2
    mrmovq 16(%rdi), %r10   # 读 3
    mrmovq 24(%rdi), %r11   # 读 4
    
    rmmovq %r8, (%rsi)      # 写 1
    rmmovq %r9, 8(%rsi)     # 写 2
    rmmovq %r10, 16(%rsi)   # 写 3
    rmmovq %r11, 24(%rsi)   # 写 4
    
    andq %r8, %r8           # 判 1
    jle Check2a
    iaddq $1, %rax
Check2a:
    andq %r9, %r9           # 判 2
    jle Check3a
    iaddq $1, %rax
Check3a:
    andq %r10, %r10         # 判 3
    jle Check4a
    iaddq $1, %rax
Check4a:
    andq %r11, %r11         # 判 4
    jle Check5a
    iaddq $1, %rax
Check5a:

    # --- Batch B (4-7) ---
    mrmovq 32(%rdi), %r8    # 读 5
    mrmovq 40(%rdi), %r9    # 读 6
    mrmovq 48(%rdi), %r10   # 读 7
    mrmovq 56(%rdi), %r11   # 读 8
    
    rmmovq %r8, 32(%rsi)    # 写 5
    rmmovq %r9, 40(%rsi)    # 写 6
    rmmovq %r10, 48(%rsi)   # 写 7
    rmmovq %r11, 56(%rsi)   # 写 8
    
    andq %r8, %r8           # 判 5
    jle Check6b
    iaddq $1, %rax
Check6b:
    andq %r9, %r9           # 判 6
    jle Check7b
    iaddq $1, %rax
Check7b:
    andq %r10, %r10         # 判 7
    jle Check8b
    iaddq $1, %rax
Check8b:
    andq %r11, %r11         # 判 8
    jle Update
    iaddq $1, %rax

Update:
    iaddq $64, %rdi         # src += 64
    iaddq $64, %rsi         # dst += 64
    iaddq $-8, %rdx         # len -= 8
    jge Loop8               # 继续循环

# --- 余数处理 ---
RemainderRoot:
    iaddq $8, %rdx          # 恢复真实长度 (0..7)
    je Done
    
    iaddq $-4, %rdx         # rdx -= 4
    jl LessThan4            # < 0 说明是 0-3
    
    # --- 处理 4, 5, 6, 7 ---
    # 先无脑处理前 4 个 (无气泡优化)
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    mrmovq 16(%rdi), %r10
    mrmovq 24(%rdi), %r11
    
    rmmovq %r8, (%rsi)
    rmmovq %r9, 8(%rsi)
    rmmovq %r10, 16(%rsi)
    rmmovq %r11, 24(%rsi)
    
    andq %r8, %r8
    jle R4_2
    iaddq $1, %rax
R4_2:
    andq %r9, %r9
    jle R4_3
    iaddq $1, %rax
R4_3:
    andq %r10, %r10
    jle R4_4
    iaddq $1, %rax
R4_4:
    andq %r11, %r11
    jle CheckTail
    iaddq $1, %rax

CheckTail:
    # 检查是否还有剩余 (5, 6, 7)
    iaddq $-1, %rdx         # 这里的 rdx 是 0(len=4), 1(len=5)...
    jl Done                 # 如果是 -1 (即原len=4)，结束
    
    # 还有剩余 (5, 6, 7)，调整指针
    iaddq $32, %rdi
    iaddq $32, %rsi
    
    # 对齐跳转表预期值: 5->-1, 6->0, 7->1
    iaddq $-1, %rdx         
    jmp RemainderLeft

LessThan4:
    # rdx 在这里是 -3(1), -2(2), -1(3)
    iaddq $2, %rdx          # 变为 -1(1), 0(2), 1(3)

RemainderLeft:
    # 跳转表：-1(剩1), 0(剩2), 1(剩3)
    jl RemOne
    je RemTwo
    # jmp RemThree (Fall-through)

# --- 独立优化块 (消除 Load-Use 气泡) ---

RemThree: # 剩 3 个
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    mrmovq 16(%rdi), %r10   # 一次性读完
    
    rmmovq %r8, (%rsi)      # 开始写，此时 r8 已就绪，无气泡
    rmmovq %r9, 8(%rsi)
    rmmovq %r10, 16(%rsi)
    
    andq %r8, %r8           # 判 1
    jle R3b
    iaddq $1, %rax
R3b:
    andq %r9, %r9           # 判 2
    jle R3c
    iaddq $1, %rax
R3c:
    andq %r10, %r10         # 判 3
    jle Done
    iaddq $1, %rax
    ret

RemTwo: # 剩 2 个
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9     # 一次性读完
    
    rmmovq %r8, (%rsi)
    rmmovq %r9, 8(%rsi)
    
    andq %r8, %r8
    jle R2b
    iaddq $1, %rax
R2b:
    andq %r9, %r9
    jle Done
    iaddq $1, %rax
    ret

RemOne: # 剩 1 个
    mrmovq (%rdi), %r8
    rmmovq %r8, (%rsi)
    andq %r8, %r8
    jle Done
    iaddq $1, %rax
```

Average CPE	7.83

```
 # 1. 初始化
    xorq %rax, %rax         # count = 0
    iaddq $-8, %rdx         # len = len - 8
    jl Remainder            # if len < 8, goto Remainder

Loop8:
    # --- 8-way Unrolling ---
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    mrmovq 16(%rdi), %r10
    mrmovq 24(%rdi), %r11
    mrmovq 32(%rdi), %r12
    mrmovq 40(%rdi), %r13
    mrmovq 48(%rdi), %r14
    mrmovq 56(%rdi), %rbx

    rmmovq %r8, (%rsi)
    rmmovq %r9, 8(%rsi)
    rmmovq %r10, 16(%rsi)
    rmmovq %r11, 24(%rsi)
    rmmovq %r12, 32(%rsi)
    rmmovq %r13, 40(%rsi)
    rmmovq %r14, 48(%rsi)
    rmmovq %rbx, 56(%rsi)

    andq %r8, %r8
    jle C1
    iaddq $1, %rax
C1: andq %r9, %r9
    jle C2
    iaddq $1, %rax
C2: andq %r10, %r10
    jle C3
    iaddq $1, %rax
C3: andq %r11, %r11
    jle C4
    iaddq $1, %rax
C4: andq %r12, %r12
    jle C5
    iaddq $1, %rax
C5: andq %r13, %r13
    jle C6
    iaddq $1, %rax
C6: andq %r14, %r14
    jle C7
    iaddq $1, %rax
C7: andq %rbx, %rbx
    jle NextLoop
    iaddq $1, %rax

NextLoop:
    iaddq $64, %rdi
    iaddq $64, %rsi
    iaddq $-8, %rdx
    jge Loop8

##################################################################
# 决策树 (Decision Tree)
# rdx 当前为 len - 8 (范围 -8 到 -1)
##################################################################

Remainder:
    iaddq 5, %rdx           # len - 3. 范围 -3 到 4
    jl Left                 # len < 3 (0, 1, 2)
    je Len3                 # len == 3
                            # len > 3 (4, 5, 6, 7)
    
Right:
    iaddq -2, %rdx          # len - 5.
    jl Len4                 # len == 4
    je Len5                 # len == 5
    iaddq -1, %rdx          # len - 6
    je Len6                 # len == 6
    jmp Len7                # len == 7

Left: # 处理 0, 1, 2 (rdx 为 -3, -2, -1)
    iaddq 2, %rdx           # len - 1
    je Len1                 # len == 1
    jg Len2                 # len == 2
    ret                     # len == 0

##################################################################
# 瀑布流处理 (Waterfall) for Len 4-7
# 每一个处理完后 Fall-through 到下一个
# 最终汇入 Len3 (Batch)
##################################################################

Len7:
    mrmovq 48(%rdi), %r8
    rmmovq %r8, 48(%rsi)
    andq %r8, %r8
    jle Len6
    iaddq 1, %rax
Len6:
    mrmovq 40(%rdi), %r8
    rmmovq %r8, 40(%rsi)
    andq %r8, %r8
    jle Len5
    iaddq 1, %rax
Len5:
    mrmovq 32(%rdi), %r8
    rmmovq %r8, 32(%rsi)
    andq %r8, %r8
    jle Len4
    iaddq 1, %rax
Len4:
    mrmovq 24(%rdi), %r8
    rmmovq %r8, 24(%rsi)
    andq %r8, %r8
    jle Len3
    iaddq 1, %rax

##################################################################
# 批处理 (Batch Processing) for Len 3
# Len 4,5,6,7 最终都会流向这里处理剩下的 3 个
##################################################################

Len3:
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    mrmovq 16(%rdi), %r10
    rmmovq %r8, (%rsi)
    rmmovq %r9, 8(%rsi)
    rmmovq %r10, 16(%rsi)
    andq %r8, %r8
    jle L3_2
    iaddq 1, %rax
L3_2:
    andq %r9, %r9
    jle L3_3
    iaddq 1, %rax
L3_3:
    andq %r10, %r10
    jle Done
    iaddq 1, %rax
    ret

##################################################################
# 独立批处理 for Len 2 (Isolated)
##################################################################

Len2:
    mrmovq (%rdi), %r8
    mrmovq 8(%rdi), %r9
    rmmovq %r8, (%rsi)
    rmmovq %r9, 8(%rsi)
    andq %r8, %r8
    jle L2_2
    iaddq 1, %rax
L2_2:
    andq %r9, %r9
    jle Done
    iaddq 1, %rax
    ret

##################################################################
# 独立处理 for Len 1 (Isolated)
##################################################################

Len1:
    mrmovq (%rdi), %r8
    rmmovq %r8, (%rsi)
    andq %r8, %r8
    jle Done
    iaddq 1, %rax
```

Average CPE	7.63
