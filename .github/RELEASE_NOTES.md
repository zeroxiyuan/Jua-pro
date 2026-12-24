# Jua-pro v1.0.0

首个公开版本：把 JUA 会话的交付物整理成一个可维护的仓库。

## 内容

- `ollama/Modelfile`：恢复为 2026-12-10 验证通过的 54 行完整版本（FROM / PARAMETER / SYSTEM / 硬性边界）。
- `ollama/file-send-instruction.md`：JUA 会话的未验证草稿，已加状态提示，未合入 Modelfile。
- `jua_packet.py`：只读的 COMD 报文结构解析器。
- `repo-copy/`：上游 YshAndrew/Jua @ ff8bb81 的原文副本与 MANIFEST。
- `极域V6.0运行模式与Jua资源解析.md`、`脚本生效报告.md`：协议与生效链路分析。
- `.github/workflows/`：CI 与 Release 工作流。

## 修复

- JUA 会话把 Modelfile 覆盖成 16 行，丢了 FROM 与 SYSTEM，`ollama create` 会失败；已恢复并将草稿留档为 `ollama/Modelfile.jua-session-draft`。
- 会话声称已推送，实际上 GitHub 上没有 Jua-pro；本版本是第一次成功推送。

详见 README 与 HANDOFF.md。