---
name: ruozhuo
description: 极简 agent harness：约 200 词系统提示 + 1 个 bash 工具 + 可自编辑 transcript + 用量计量，
---

# 若拙 ruozhuo

极简 agent harness：约 200 词系统提示 + 1 个 bash 工具 + 可自编辑 transcript + 用量计量，

## 何时使用

- 定位：极简 agent harness：约 200 词系统提示 + 1 个 bash 工具 + 可自编辑 transcript + 用量计量，
- 详细能力边界与用法以本仓 README 为权威说明。

## 最小用法

```bash
python3 ruozhuo.py "列出当前目录的文件并统计总数"
```

## 自检

```bash
python3 tests/test_ruozhuo.py      # 端到端：完整循环 / 自编辑 / 计量 / MCP 握手
```
