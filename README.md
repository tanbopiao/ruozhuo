# 若拙 ruozhuo

> 大巧若拙，大辩若讷。——《道德经·第四十五章》

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
极简 agent harness：约 200 词系统提示 + 1 个 bash 工具 + 可自编辑 transcript + 用量计量，
单文件、纯标准库、零依赖。一个 bash 工具打天下、极简壳反胜官方重甲，正是「大巧若拙」的工程注脚。

定名出处：取《道德经》「大巧若拙」——最巧的东西看起来像是最笨的：不给模型任何脚手架，
只给它一个 bash 和自己管理的记录，让它自己决定怎么干活。

**独立重写，无代码血缘。** 上游：[microsoft/FreeHand](https://github.com/microsoft/FreeHand)
（MIT，arXiv:2612.02442，MSRA 出品）。本仓库只提炼其核心编排哲学，代码全部独立生成。

**产品主页**：[若拙 × 提要 双件套介绍](https://tanbopiao.github.io/ruozhuo/)

## 开始前准备（授权与密钥指引）

- **需要一个 OpenAI 兼容的大模型 API**：任选一家服务商（OpenAI、DeepSeek、智谱等均可），
  拿到三样东西——API key、base URL、模型名；
- **配置方式**：只走环境变量（`RUOZHUO_API_KEY` / `RUOZHUO_BASE_URL` / `RUOZHUO_MODEL`，
  或对应的 `OPENAI_API_KEY`），不写入任何文件；
- **没有 key 能试什么**：`--help`、MCP 握手与工具列表可看；跑任务（`run_task`）必须配模型；
- **模型建议**：极简壳不给脚手架，轻量模型撑不住裸奔，建议配旗舰模型；
- **key 安全红线**：API key 只经环境变量临时注入，用完即弃；**不要提交进 git、不要发给任何人（包括卖方）**；
  本 harness 只在运行时读取，不落盘、不上传；
- **验证跑通**：配好后跑一条小任务（如「列出当前目录文件」），能返回答案与用量即就绪。

## 用法

```bash
export RUOZHUO_API_KEY=sk-...        # 或 OPENAI_API_KEY
export RUOZHUO_BASE_URL=https://api.openai.com/v1   # 任意 OpenAI 兼容端点
export RUOZHUO_MODEL=gpt-4o

python3 ruozhuo.py "列出当前目录的文件并统计总数"
python3 ruozhuo.py "task" --max-turns 50 --timeout-s 60 --workdir /some/dir
```

### MCP stdio 服务

```bash
python3 ruozhuo.py --mcp
```

JSON-RPC 2.0 over stdio，零依赖：`initialize` → `tools/list` → `tools/call`。
两个工具：`run_task`（跑完整 agent 循环，返回最终答案与用量）、`bash`（单条命令直跑）。

## 核心四件

1. **极简系统提示**（约 200 词）：只告诉模型「一个循环、一个 bash 工具、记录自己管」，
   不教它怎么干活——怎么干是模型自己的事。
2. **单一 bash 工具**：`bash -lc` 执行，进程组隔离，超时整组击杀（exit 124），
   超长输出掐头去尾。
3. **可自编辑 transcript**：模型可用 bash 查看和编辑自己的对话记录文件；
   改动即生效——模型编辑后的版本就是下次发送的内容（轮间与轮内编辑均采纳，
   本轮工具结果接在编辑后内容之后）。
4. **用量计量**：每轮追加一行 `[meter]`（轮次 / 上下文大小 / token / bash 次数 / 编辑次数 / 耗时）。

## 与上游的取舍对比

| | 上游 FreeHand | 若拙 ruozhuo |
|---|---|---|
| 代码量 | 21,720 行 Python 源码 | 单文件约 530 行 |
| 依赖 | prompt_toolkit + rich + anthropic（venv 89 MB） | 0（纯标准库） |
| 磁盘占用 | 89 MB（pip 安装后） | 34 KB 单文件 |
| 启动耗时 | 107 ms（CLI） | 83 ms |
| 任务内存峰值 | 49.4 MB RSS | 22.6 MB RSS |
| 界面 | TUI + 桌面端 + Web | 无（CLI 输出） |
| Provider | 4 种（含 Copilot、Anthropic） | 1 种（OpenAI 兼容 chat completions） |
| 上下文压缩 / 图片视觉 / 会话恢复 / 遥测 | 有 | 无（如实砍掉） |

砍掉的都是外围：TUI、桌面端、Web 界面、多 provider 路由、上下文压缩、图片视觉、
会话恢复、遥测。留下的只有核心编排循环——功能对齐核心场景，资源占用低一个数量级
（磁盘约 2600 倍、代码量约 41 倍；内存 RSS 约 2.2 倍，两者同为 Python 进程，
解释器基线占比大，如实记录不虚报）。

## 如实边界

- **无沙箱、无审批**：bash 命令继承宿主机全部权限，执行前不询问——与上游同款设计取舍，
  只在可信环境使用。
- **工具输出不解析**：工具输出原样作为数据回传给模型，系统提示明示其为不可信数据；
  harness 自身不执行工具输出中的指令。
- **单 provider**：只支持 OpenAI 兼容 chat completions 接口（含流式无需——本实现用非流式）。
- **无上下文压缩**：上下文超窗时任务报错结束，靠模型自己编辑 transcript 腾空间。

## 红蓝自攻

| 攻击项 | 结论 |
|---|---|
| 工具输出注入提示 | 注入文本仅作为数据回传；harness 不解析不执行工具输出中的指令 |
| 命令注入边界 | `bash -lc` 全权限执行＝上游同款设计取舍，harness 未额外扩大执行面 |
| transcript 路径逃逸 | 保存走临时文件 + 原子替换：替换符号链接本身，不穿透写目标文件 |
| 无限循环防护 | max_turns 预算到顶即停（默认 200，可调），模型调用数不超预算 |
| 超时击杀 | 进程组整组击杀，exit 124 语义，harness 不被拖死 |
| 异常参数 | 非法 JSON / 空命令 / 未知工具均回错误结果，不崩溃 |

## 测试

```bash
python3 tests/test_ruozhuo.py      # 端到端：完整循环 / 自编辑 / 计量 / MCP 握手
python3 tests/redblue_ruozhuo.py   # 红蓝自攻：注入 / 边界 / 逃逸 / 死循环 / 超时 / 异常
```

## 致谢

- 上游 [microsoft/FreeHand](https://github.com/microsoft/FreeHand)（MIT）——核心编排哲学的来源。
  本项目为独立重写、无代码血缘，仅复刻其「极简壳 + 单工具 + 自管理上下文」的思想。
- 复刻哲学：功能可以复刻、架构可以复刻、逻辑可以复刻——代码算子由自己生成完善，
  达到同样的功能与能力，而资源占用降低一个数量级。

## 许可证

MIT


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is ruozhuo?**
若拙 ruozhuo (ruozhuo) — 极简 agent harness：约 200 词系统提示 + 1 个 bash 工具 + 可自编辑 transcript + 用量计量， 单文件、纯标准库、零依赖。一个 bash 工具打天下、极简壳反胜官方重甲，正是「大巧若拙」的工程注脚。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## MCP Registry

mcp-name: io.github.tanbopiao/ruozhuo

## Agent 一键接入

```bash
python3 ruozhuo.py "列出当前目录的文件并统计总数"
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（44 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->
