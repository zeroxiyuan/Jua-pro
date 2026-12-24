# Jua-pro

[![CI](https://github.com/zeroxiyuan/Jua-pro/actions/workflows/ci.yml/badge.svg)](https://github.com/zeroxiyuan/Jua-pro/actions/workflows/ci.yml)

极域课堂管理系统 V6.0 学生端 COMD 报文的协议研究资料、只读解析器与本地 Ollama 分析助手。

> 仅用于已获授权的教学、协议分析、取证与防御研究。请勿用于未经授权控制、干扰或访问他人设备。
> 上游基线：<https://github.com/YshAndrew/Jua>（commit `ff8bb81`，master）；上游 README 中的攻击性用法描述不代表本仓库鼓励这样做。

## 目录

| 路径 | 说明 |
|---|---|
| [`ollama/Modelfile`](ollama/Modelfile) | 54 行完整 Ollama Modelfile：FROM、PARAMETER、SYSTEM、硬性边界 |
| [`ollama/README.md`](ollama/README.md) | 导入、换基座、API 调用、排错 |
| [`ollama/file-send-instruction.md`](ollama/file-send-instruction.md) | JUA 会话留下的“文件发送指令”草稿，**未验证，未合入 Modelfile** |
| [`ollama/Modelfile.jua-session-draft`](ollama/Modelfile.jua-session-draft) | 会话把 Modelfile 写坏时的 16 行快照（留痕用，不可用） |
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
python tools/build_bundle.py v1.0.0
```

## 工作流

| 工作流 | 触发 | 做什么 |
|---|---|---|
| [CI](.github/workflows/ci.yml) | push `main`、PR、手动 | 校验 Modelfile 结构、`repo-copy` 哈希、Python 语法，跑只读解析器冒烟测试，试打包 |
| [Release](.github/workflows/release.yml) | push `v*` 标签、手动 | 复跑校验 → 打 `Jua-pro-<version>.zip` → 上传 artifact → 创建 GitHub Release |

## 2026-12-24 JUA 会话交接摘要

- 会话产出了 `ollama/file-send-instruction.md`，并把 `ollama/Modelfile` 覆盖成只有 16 行的草稿；该草稿丢了 `FROM` 与 `SYSTEM`，`ollama create` 会失败。
- 会话反复声称“已推送到 GitHub”，实际一次也没有成功：`ollama/` 下从来没建过 Git 仓库、也没有创建 `zeroxiyuan/Jua-pro`，更没有工作流文件。
- 2026-12-24 22:25 会话被中止。接手后创建了本仓库：恢复了 2026-12-10 验证通过的完整 Modelfile，把会话的 16 行快照留档，并补上 CI 与 Release 工作流。
- `file-send-instruction.md` 里的 `0x2A / 0x01 / 0x00` 等说法在两份解析报告里查不到依据，属于未验证内容；已在文件开头标注，未合入 Modelfile。

详见 [`HANDOFF.md`](HANDOFF.md)。
