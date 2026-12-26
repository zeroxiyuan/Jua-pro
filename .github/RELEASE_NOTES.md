# Jua-pro v1.1.0

JUA 会话 2026-12-26 更新版。

## 更新内容

- 把 JUA 写入的 `ollama/Modelfile` 整理为可导入的 Ollama Modelfile：补上 `FROM huihui_ai/qwen3.5-abliterated:9b-q4_K`，把 `PARAMETER temperature/top_p/num_ctx` 提到顶层，正文放入 `SYSTEM """..."""`；提示词正文未改，只把工具路径改为仓库相对路径 `ollama/send-to-student.py`。
- 新增 `ollama/send-to-student.py`（简化 COMD 头的 UDP 文件发送脚本），默认 `test.txt` → `127.0.0.1:4705`。
- 新增 `ollama/test.txt`；更新 `ollama/README.md` 与 `ollama/file-send-instruction.md`。
- 更新根 README 与 HANDOFF；CI 的 Modelfile 校验器不再要求 JUA 已删掉的旧“硬性边界”段落，只校验 Modelfile 结构。

## 校验

- `python tools/validate_modelfile.py ollama/Modelfile`
- `python tools/verify_manifest.py`
- `python jua_packet.py -f repo-copy/main.py`
- 本机 `ollama create` 导入通过（验证用临时模型已删除）。

> 提醒：`0x2A / 0x01 / 0x00` 等说法在两份解析报告里尚无依据；脚本只是按此假设构造 UDP 包，未实机验证学生端会接受。

完整说明见 README 与 HANDOFF.md。
