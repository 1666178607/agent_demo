# PR Review Agent Demo

一个轻量级代码审查 Agent 示例，用于展示 AI / Agent 工作流中的任务拆解、代码扫描、风险识别和报告生成。

## 功能

- 扫描指定目录下的源代码文件
- 识别潜在敏感信息、TODO、长文件、缺少测试等风险
- 按 Planner、Scanner、Reviewer、Reporter 四个角色组织工作流
- 输出可提交给 PR 或申请材料的 Markdown 审查报告

## 运行

```bash
python agent_demo/pr_review_agent.py .
```

指定输出文件：

```bash
python agent_demo/pr_review_agent.py . --output review-report.md
```

## 示例用途

这个 Demo 可以作为申请材料中的 GitHub 证明项目，说明你不仅使用 AI 工具写代码，也理解如何把 Agent 工作流拆解成可执行、可验证、可复用的工程流程。
