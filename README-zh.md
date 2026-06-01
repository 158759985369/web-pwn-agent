# Web-Pwn Agent

`Web-Pwn Agent：一个面向授权安全分析的 LLM 工作流原型`

## 这个仓库是什么

这是一个 phase-1 原型仓库，用来展示一个“以工作流为中心”的漏洞分析辅助系统。

它关注一个核心问题：

`Web 侧发现有时应该继续触发系统侧或二进制侧分析。`

这个仓库的目标不是做成一个全自动攻击平台，而是把分析路径讲清楚：

- Web 侧到底观察到了什么；
- 为什么这个观察结果重要；
- 什么时候足以触发 `Web -> Pwn` 的过渡；
- 证据、产物和报告如何保持同步。

## 仅限授权使用

本项目只面向：

- 已授权 CTF 题目；
- 教学实验环境；
- 受控本地 Demo；
- 获批的研究沙箱。

不用于未授权的真实目标。

## 为什么 `Web -> Pwn` 很重要

很多训练场景并不会停留在“只有一个 Web 漏洞”。

一个 Web 问题可能进一步暴露：

- 由文件上传触发的本地解析器；
- 通过 SSRF 可达的内部原生服务；
- 通过 RCE 调用到的本地 shell 或守护进程；
- 泄露的构建产物、配置或源码，从而暴露更深层的二进制目标。

如果只做 Web 分析，可能会漏掉更深的利用链。
如果只做 Pwn 分析，可能又看不见这个二进制为什么会暴露出来。

这个原型就是把两边放在同一条可解释的工作流里。

## Phase 1 包含什么

- 项目级规则文件 `AGENTS.md`；
- Web Recon、桥接分析、Pwn Triage、验证和报告等工作流；
- 面向 Codex 的技能文件；
- `state.md`、writeup、报告、实验表等模板；
- 可运行的 Python 工具骨架；
- 用于说明思路的占位 Demo 场景；
- 用于答辩或论文描述的架构与评估文档。

## Phase 1 不包含什么

- 生产级编排器；
- 新模型训练；
- 全自动利用链执行；
- 一键启动的完整靶场；
- 与所有真实安全工具的深度集成。

## Codex 应该怎么使用这个仓库

1. 从一个已授权的目标开始。
2. 先用 [templates/state.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/templates/state.md) 创建工作中的 `state.md`。
3. 以 [workflows/web_to_pwn.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/workflows/web_to_pwn.md) 作为总流程。
4. 在每个阶段配合对应的 workflow 和 skill 文件。
5. 保存分析产物，并在每个关键步骤后更新状态。
6. 最后输出 writeup 或结构化漏洞报告。

## 仓库结构速览

- [AGENTS.md](/C:/Users/sliverhand/Desktop/web-pwn-agent/AGENTS.md)：项目级规则与安全边界
- [workflows/](/C:/Users/sliverhand/Desktop/web-pwn-agent/workflows)：阶段工作流
- [skills/](/C:/Users/sliverhand/Desktop/web-pwn-agent/skills)：Codex 行为指南
- [templates/](/C:/Users/sliverhand/Desktop/web-pwn-agent/templates)：状态与报告模板
- [tools/](/C:/Users/sliverhand/Desktop/web-pwn-agent/tools)：后续自动化扩展点
- [examples/](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples)：示例场景
- [docs/](/C:/Users/sliverhand/Desktop/web-pwn-agent/docs)：动机、架构、评估

## 如何运行这个原型

这个仓库目前主要是文档加 Python 骨架，但工具层已经可以运行。

示例命令：

```powershell
cd C:\Users\sliverhand\Desktop\web-pwn-agent
python -m compileall tools
python tools\web_tools.py https://demo.lab.local
python tools\pwn_tools.py .\sample.bin
python tools\report_generator.py
```

这些命令的作用是：

- 检查 `tools/` 下 Python 文件语法是否正确；
- 展示 Web 侧和 Pwn 侧的结构化输出格式；
- 演示未来真实集成点应该长什么样。

## 如何查看 Demo

打开 [examples/](/C:/Users/sliverhand/Desktop/web-pwn-agent/examples) 下各目录的 `README.md` 即可。

每个目录都会说明：

- 假设的 Web 发现是什么；
- 预期的桥接条件是什么；
- 应该收集哪些产物；
- `state.md` 应该如何演进。

## 后续如何扩展

Phase 2 可以继续演化为一个轻量编排系统，例如增加：

- 分阶段 Agent；
- 结构化 JSON 状态；
- 产物索引；
- 可回放实验日志；
- 用于评估的基准任务集。

当前结构刻意保持轻量，是为了让整个工作流逻辑一眼就能读懂。
