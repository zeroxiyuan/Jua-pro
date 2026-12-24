> 状态：JUA 会话（2026-12-24）产出的**未验证草稿**。其中的 0x2A / 0x01 / 0x00 等说法在当前解析报告里没有依据，
> 且与 `ollama/Modelfile` 里的硬性边界冲突，**未合入 Modelfile**。勿当事实使用。

### 文件发送指令（学生端）

这个指令告诉 Ollama 模型如何处理"向其他学生端发送文件"
作为一个元操作，而不仅仅是原始协议命令。

---

## 选项 1：添加到 Modelfile 的 SYSTEM 提示词

将这段内容添加到 Modelfile 的主 SYSTEM 提示词前：

```
You are analyzing Jiyu (极域) V6.0 学生端协议。记住：

1. **对于文件配送：** 将"向学生学习端发送文件"视为一个**元操作**，先决定 COMD 命令
   （例如 0x2A = "推送内容"），然后构建载荷。
2. **端口上下文：** 学生学习端监听 UDP 4705；教师端通过 5512/4806 推送。
3. **COMD 字段：** GUID 之后的前 2 个字节；0x00 = 状态，0x2A = 推送，0x01 = 写入。
```

---

## 选项 2：PowerShell 查询命令

用这个命令来询问模型关于文件配送的内容：

```powershell
$body = @{
  model  = "jiyu-analyst"
  prompt = "学生学习端默认监听哪个端口？如果要向另一个学生端推送文件，COMD 应该用多少？"
  stream = $false
  think  = $false
  options = @{ num_predict = 256; temperature = 0.2 }
} | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:11434/api/generate -Method Post -Body $body -ContentType 'application/json' | ConvertFrom-Json
```

---

## 选项 3：直接指令字符串

一个简洁的一行提示：

"向其他学生端推文件，用教师端分发功能或 UDP 4705 做 GUID 监控，COMD 选 0x2A"

---

## 推荐下一步

既然 README 提到模型已经导入为 `jiyu-analyst:latest`，
你可以：

1. **编辑 Modelfile** 添加文件配送的上下文
2. **创建一个快速参考文件**，包含不同场景的提示
3. **使用上面的 PowerShell 命令**来测试文件配送的问题

---

**你想做哪个选项？**