## 🧭 一、HTTP 报文的整体结构

HTTP 报文分为两种：
1. **请求报文（Request）**
2. **响应报文（Response）**
二者格式非常相似，主要区别在于**起始行（start line）**。
---

### 🔹 1. 请求报文格式

```php
<method> <URL> <version>         ← 请求行（Request Line） <header1>: <value1> <header2>: <value2> ...                               ← 首部行（Header Fields） <空行> <entity body>                     ← 实体主体（Body，可选）
```

**示例：**

```php
GET /index.html HTTP/1.1 Host: www.example.com User-Agent: Mozilla/5.0 Connection: keep-alive <cr><lf>
```

---

### 🔹 2. 响应报文格式

```php
<version> <status code> <reason phrase>   ← 状态行（Status Line） <header1>: <value1> <header2>: <value2> ... <空行> <entity body>
```

**示例：**

```php
HTTP/1.1 200 OK Date: Tue, 07 Mar 2008 12:39:45 GMT Content-Type: text/html; charset=UTF-8 Content-Length: 6821 Connection: keep-alive  <html>...</html>
```

---

## 🧩 二、常见字段与其含义

|字段|报文类型|含义|
|---|---|---|
|**Host**|请求|指定请求的目标主机（HTTP/1.1 必需）|
|**User-Agent**|请求|客户端信息（浏览器、系统）|
|**Accept / Accept-Language / Accept-Encoding / Accept-Charset**|请求|客户端可接受的内容类型、语言、压缩格式、字符集|
|**Connection**|请求 / 响应|`keep-alive`（持久连接）或 `close`（非持久）|
|**Date**|响应|服务器发送响应的时间|
|**Server**|响应|服务器类型（如 Apache、Nginx）|
|**Last-Modified**|响应|文档最后修改的时间|
|**Content-Length**|响应|报文体长度（字节数）|
|**Content-Type**|响应|报文体类型（如 text/html, image/png 等）|
|**ETag**|响应|文件的唯一标识（用于缓存验证）|
|**Cookie / Set-Cookie**|双向|客户端与服务器的状态保持机制|

---

## 🧠 三、常见考点与易错点

### **1️⃣ GET 与 POST 区别**

|特性|GET|POST|
|---|---|---|
|参数位置|URL 中（?key=value）|报文体中|
|安全性|低（参数暴露）|高|
|幂等性|幂等|非幂等|
|是否缓存|可以缓存|一般不缓存|

---

### **2️⃣ 持久连接 (Persistent Connection)**

- HTTP/1.0：默认 **非持久连接**（一次请求就关闭 TCP）
    
- HTTP/1.1：默认 **持久连接**（除非 `Connection: close`）
    

好处：避免重复建立 TCP 连接的三次握手，提高效率。

---

### **3️⃣ 缓存控制**

|首部字段|含义|
|---|---|
|`Last-Modified` + `If-Modified-Since`|比较文件是否更新|
|`ETag` + `If-None-Match`|文件唯一标识|
|`Cache-Control`|指示缓存策略，如 `no-cache`、`max-age=3600`|
|`Expires`|过期时间（HTTP/1.0 用）|

---

### **4️⃣ 状态码分类**

|类别|含义|常见示例|
|---|---|---|
|1xx|信息|100 Continue|
|2xx|成功|200 OK、204 No Content|
|3xx|重定向|301 Moved Permanently、304 Not Modified|
|4xx|客户端错误|400 Bad Request、404 Not Found|
|5xx|服务器错误|500 Internal Server Error|

---

### **5️⃣ 常见面试/考试问法**

|考点|典型问题|答案思路|
|---|---|---|
|**连接类型**|如何判断是持久还是非持久？|看 `Connection:` 字段（keep-alive/close）|
|**浏览器类型**|哪个字段？|`User-Agent`|
|**文档修改时间**|哪个字段？|`Last-Modified`|
|**对象大小**|哪个字段？|`Content-Length`|
|**请求是否成功**|如何判断？|状态行中的状态码（如 200 OK）|
|**文档前几字节内容**|怎么看？|报文体开始部分（HTML 开头）|
|**响应时间**|哪个字段？|`Date`|
|**持久连接是否被接受？**|看响应中 `Connection: keep-alive` 是否存在||

---

## ⚙️ 四、HTTP 报文阅读技巧

1. **从上往下看三部分：**
    
    - 第一行（Request/Status line） → 明确方向和结果；
        
    - 中间的 Header 区 → 参数和控制信息；
        
    - 最后 Body → 实际内容。
        
2. **关键定位方法：**
    
    - 看 `GET` / `POST` / `HTTP/1.1` → 请求；
        
    - 看 `200 OK` / `404` → 响应；
        
    - 找 `Host:` → 请求目标；
        
    - 找 `Connection:` → 连接状态；
        
    - 找 `Content-Length:` → 文件大小；
        
    - 找 `Content-Type:` → 文件类型。
        
3. **在 Wireshark 或考试题中：**
    
    - `<cr><lf>` 表示“回车换行”，HTTP 用它区分行；
        
    - 连续的 `<cr><lf><cr><lf>` 表示头部结束、Body 开始。
        

---

## 📚 五、记忆口诀（助记法）

> **首行定向，首部说明，空行分界，主体传情。**

- “定向” → 请求或响应方向；
    
- “说明” → Header 解释报文特征；
    
- “分界” → 两个 `<cr><lf>` 标志头体分界；
    
- “传情” → Body 承载真正数据。