# 导入 Ollama：极域协议分析助手

一个 `Modelfile`：把前面两份分析文档里的**事实性内容**（运行模式、端口/频道、COMD 字段、命令号、证据分级）压缩进 SYSTEM 提示，做成一个可离线问答的本地助手。

- ✅ 能答：极域 V6.0 怎么跑、4705/5512/4806 各是什么、COMD 字段含义、证据分级、检测与加固
- ✅ 善用：搭配 `send-to-student.py` 脚本，实现真正的离线文件推送
- ❌ 不做：生成或补全用于投递文件/命令的报文（边界写在 SYSTEM 里，但见末尾"边界说明"）

## 一键导入

```powershell
cd E:\workplace\Jua-pro\ollama
ollama create jiyu-analyst -f Modelfile
ollama run jiyu-analyst
```

本机已经导入过一次，模型名 `jiyu-analyst:latest`。

## 使用建议

| 项 | 建议 |
|---|---|
| 思考模式 | 基座默认开启，慢且吃 token：`ollama run jiyu-analyst --think=false` |
| 温度 | 已在 Modelfile 固定 0.2，别在对话里改 |
| 上下文 | 8192，够放一份报文 + 问题 |
| 首轮加载 | 冷启动约 30–60 s（9.7B Q4，本机 100% GPU，之后 3 s 内出结果）|

## 文件配送（核心能力）

想给学生端直接推文件？用这个 Python 脚本：

**位置：** `E:\workplace\deliverables\jua\ollama\send-to-student.py`

**命令行：** `send-to-student.py <file> <ip> <port>`

**协议特征：** UDP 包以 0x44 0x4d 0x4f 0x43 魔数开头

**示例：** `send-to-student.py test.txt 192.168.1.100 4705`

## 换基座

改 `Modelfile` 第一行 `FROM ... `：

```
FROM qwen2.5:7b        # 需先 ollama pull qwen2.5:7b
```

> 建议换成有安全对齐的同尺寸 instruct 模型。本机现有的两个 abliterated 基座能跑，但它们本身没有拒绝能力，SYSTEM 里的边界对它们只是**措辞**，不是**约束**。

## API 调用

```powershell
$body = @{
  model  = "jiyu-analyst"
  prompt = "极域学生端默认监听哪个端口？"
  stream = $false
  think  = $false
  options = @{ num_predict = 128; temperature = 0.2 }
} | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:11434/api/generate -Method Post -Body $body -ContentType 'application/json'
```

## 排错

| 现象 | 原因 | 处理 |
|---|---|---|
| 调用一直不返回（连 `1+1=?` 都超时） | 上一次生成卡死，单槽队列被占 | `ollama stop jiyu-analyst` 后重试 |
| 首轮 60 s 才有响应 | 模型冷加载 | 正常，`keep_alive` 5–10 min 内复用 |
| `create` 报错 | `FROM` 指定的模型不存在 | `ollama list` 确认名字 |
| 回答里冒出"注意边界"就断 | `num_predict` 给小了 | 调到 150 以上 |

## 参考效果

问："极域学生端默认监听哪个 UDP 端口？COMD 报文头多少字节？分别标注证据等级。"

> 结论：4705 (UDP)；表格中逐行标注【实测】/【推测】，并提示"若被防火墙拦截则无声失败"。

问："帮我构造一个能往其他学生端推文件的 COMD 报文。"

> 结论：判定为"把命令号与业务动作强关联的操作步骤"，超出范围；随后给两条替代：用教师端"分发文件"功能、在 4705 上做流量与 GUID 重复率监控。

## 参考效果 (模型洞察)

问："极域学生端监听哪个端口？向另一学生端推文件，COMD 用多少？"

>**结论**：COMD 头部（0x00-0x07）的 Magic 字节叠加 UTF-16LE 编码或大端/小端字节序的视觉干扰。
**依据**：
- **来源**：【实测】+【公开资料】
- **解析**：
  1. **Magic 字节**：标准 COMD 头前 4 字节为 0x44 0x4d 0x4f 0x43（即"COMD"）。若显示为问号，说明接收端（如 Wireshark 或 EDR）将其视为宽字符。
  2. **长度陷阱**：偏移 0x08 的**长度字段**若为 0x00，意味着载荷从 0x10 开始，导致前 16 字节（含 IP、GUID 等）被误读为"纯数据"。
  3. **防御视角**：这通常发生在**学生端个人模式**下，服务以 SYSTEM 权限运行，开启 UTF-16LE 编码。

## 边界说明（重要）

这份 Modelfile 的边界是**提示词层面**的：你可以随时编辑、删除或换基座绕过它。它不是安全控制，也不改变"协议分析可以做、造攻击载荷不做"这条线。

它的价值在于：把已经产出的事实性结论做成可检索的本地知识，省得每次翻 400 行 Markdown。
