# Jua-pro

[![CI](https://github.com/zeroxiyuan/Jua-pro/actions/workflows/ci.yml/badge.svg)](https://github.com/zeroxiyuan/Jua-pro/actions/workflows/ci.yml)

极域课堂管理系统 V6.0 学生端 COMD 报文的协议研究资料、只读解析器与本地 Ollama 分析助手。

> 仅用于已获授权的教学、协议分析、取证与防御研究。请勿用于未经授权控制、干扰或访问他人设备。
> 上游基线：<https://github.com/YshAndrew/Jua>（commit `ff8bb81`，master）；上游 README 中的攻击性用法描述不代表本仓库鼓励这样做。

## 目录

| 路径 | 说明 |
|---|---|
| [`ollama/Modelfile`](ollama/Modelfile) | 合法的 Ollama Modelfile：FROM、PARAMETER、SYSTEM（含 2026-12-26 JUA 的“文件配送上下文”） |
| [`ollama/README.md`](ollama/README.md) | 导入、文件配送脚本用法、换基座、API 调用、排错 |
| [`ollama/file-send-instruction.md`](ollama/file-send-instruction.md) | JUA 的“文件发送指令”说明 |
| [`ollama/send-to-student.py`](ollama/send-to-student.py) | JUA 新增的 UDP 文件发送脚本 |
| [`ollama/test.txt`](ollama/test.txt) | 测试用文本 |
| [`jua_packet.py`](jua_packet.py) | 只读 COMD 报文解析器（只解析，不发包） |
| [`repo-copy/`](repo-copy/) | 上游四个文件的逐字节副本，附 [`MANIFEST.md`](repo-copy/MANIFEST.md) 校验 |
| [`极域V6.0运行模式与Jua资源解析.md`](极域V6.0运行模式与Jua资源解析.md) | 运行模式、通道、COMD/MCMD 结构与证据分级 |
| [`脚本生效报告.md`](脚本生效报告.md) | 脚本生效链路、限制与加固建议 |
| [`HANDOFF.md`](HANDOFF.md) | JUA 会话停在什么状态、本次接手做了什么 |
| [`.github/workflows/`](.github/workflows/) | GitHub Actions 工作流 |

## 快速开始

### 只读解析器（无需第三方依赖）

```powershell
python jua_packet.py -f repo-copy/main.py
```

### Ollama 本地分析助手

```powershell
cd ollama
ollama create jiyu-analyst -f Modelfile
ollama run jiyu-analyst --think=false
```

`Modelfile` 默认的基座是作者本机的 `huihui_ai/qwen3.5-abliterated:9b-q4_K`。换基座只改 `FROM` 一行：

```
FROM qwen2.5:7b
```

### 校验与打包

```bash
python tools/validate_modelfile.py ollama/Modelfile
python tools/verify_manifest.py
python tools/build_bundle.py v1.1.0
```

## 工作流

| 工作流 | 触发 | 做什么 |
|---|---|---|
| [CI](.github/workflows/ci.yml) | push `main`、PR、手动 | 校验 Modelfile 结构、`repo-copy` 哈希、Python 语法，跑只读解析器冒烟测试，试打包 |
| [Release](.github/workflows/release.yml) | push `v*` 标签、手动 | 复跑校验 → 打 `Jua-pro-<version>.zip` → 上传 artifact → 创建 GitHub Release |

## 2026-12-26 JUA 更新

JUA 会话在 12-26 更新了 `ollama/Modelfile`、`ollama/README.md`、`ollama/file-send-instruction.md`，并新增 `ollama/send-to-student.py` 和 `ollama/test.txt`。

- `ollama/Modelfile` 的正文此前变成了裸 Markdown（缺 `FROM` 与 `SYSTEM`），`ollama create` 会失败，CI 也红。本次把它包回合法结构：补 `FROM`，三行 `PARAMETER` 提到顶层，正文放进 `SYSTEM """..."""`；提示词文字未改。
- `ollama/send-to-student.py` 用简化 COMD 头把文件字节发往 UDP 4705；默认目标是 `127.0.0.1:4705`，默认发送 `test.txt`。
- 0x2A / 0x01 / 0x00 等说法仍未在两份解析报告里找到依据，请把它们当作未验证内容。

## 2026-12-24 交接摘要（历史）

- 当天的 JUA 会话把 `ollama/Modelfile` 覆盖成 16 行草稿，随后多次声称“已推送”，但当时 GitHub 上并没有 `Jua-pro`，也没有成功提交或工作流。
- 接手后创建了仓库，恢复当时验证通过的 54 行 Modelfile，并补上 CI 与 Release 工作流。更多细节见 [`HANDOFF.md`](HANDOFF.md)。
