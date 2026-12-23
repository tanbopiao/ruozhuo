# EVIDENCE · 声称即对账

## 声称即对账表

| 产品声称 | 证据类型 | 如何复现 | 预期结果 |
| --- | --- | --- | --- |
| 极简 agent harness：约 200 词系统提示 + 1 个 bash 工具 + 可自编辑 transcript + 用量计量， | README 审读 | 阅读 README.md 开头定位节 | 定位与仓库内容一致 |
| 可经 `python3` 运行 | 命令实测 | `python3 ruozhuo.py "列出当前目录的文件并统计总数"` | 命令可跑通，输出与 README 一致 |

## 证据待补

本仓为存量仓，产品能力的逐项对账表待补；当前以 README 为权威说明，未在此编造数值。

## 一键复现

```bash
python3 ruozhuo.py "列出当前目录的文件并统计总数"
python3 tests/test_ruozhuo.py      # 端到端：完整循环 / 自编辑 / 计量 / MCP 握手
```

## 回链

维护者站点与成果总册：[huodouai.com](https://huodouai.com)
