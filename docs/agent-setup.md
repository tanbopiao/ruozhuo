# Agent 自装手册 — ruozhuo

## 1. 环境确认

```bash
python3 --version
```

## 2. 安装

```bash
git clone https://github.com/tanbopiao/ruozhuo.git
cd ruozhuo
# 安装与运行方式见 README 快速开始节
```

## 3. 验证

```bash
python3 tests/test_ruozhuo.py      # 端到端：完整循环 / 自编辑 / 计量 / MCP 握手
```

## 4. 首次调用自检

按 README 快速开始/用法节跑一遍，输出与 README 预期一致即接入完成。

## 5. 常见问题

- **安装失败**：确认网络可达与 Python 版本；具体依赖以 README 为准。
- **行为与 README 不符**：以 README 最新说明为准，必要时提 issue。
