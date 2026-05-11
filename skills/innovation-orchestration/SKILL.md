---
name: innovation-orchestration
description: 创新迁移的多智能体编排技能。管理阶段门控、任务包分配、智能体调度和进度追踪。
---

# 创新迁移编排

负责整个创新迁移流程的编排和多智能体调度。

## 硬性门控

在开始任何迁移工作前，必须确保以下文件存在：

- `plan/project-overview.md`
- `plan/baseline-analysis.md`
- `plan/progress.md`

## 阶段检测

根据当前状态判断所处阶段：

| 阶段 | 触发条件 | 需要调用的技能 |
|------|---------|---------------|
| S1-理解 | baseline未分析 | `baseline-understanding` |
| S2-读取 | 待迁移模型未分析 | `target-model-reading` |
| S3-提案 | 无创新点方案 | `innovation-proposal` (3次) |
| S4-审查 | 有未审查的方案 | `innovation-review` |
| S5-提取 | 有通过审查的创新点 | `module-extraction` |
| S6-迁移 | 有已提取的模块 | `module-migration` |
| S7-验证 | 迁移完成未验证 | `migration-verification` |
| S8-实验 | 需要调参 | `result-analysis` + `parameter-tuning` |

记录当前阶段到 `plan/progress.md`。

## 任务包（Task Packet）

每个子任务创建任务包到 `plan/task-packets/`：

```markdown
## 任务包：[任务名称]
- 阶段：S[X]-[阶段名]
- 负责智能体：[智能体名称]
- 输入文件：
  - [文件路径]
- 输出文件：
  - [文件路径]
- 验证标准：
  - [标准1]
  - [标准2]
- 依赖任务：[前置任务]
```

## 多智能体调度

### 创新点提案阶段（并行）

生成N个创新点方案（默认N=3），使用并行智能体：

```
Agent 1 → innovation-proposal → plan/proposals/proposal-1.md
Agent 2 → innovation-proposal → plan/proposals/proposal-2.md
Agent 3 → innovation-proposal → plan/proposals/proposal-3.md
```

每个智能体独立分析，提出不同角度的创新点。

### 模块迁移阶段（串行）

对每个通过审查的创新点：

```
1. module-extraction → 提取模块
2. module-migration → 迁移模块
3. 用户确认
4. 下一个创新点
```

## 审查门控

每个阶段完成后执行两级审查：

**一级审查：规范检查**
- 输出文件是否存在
- 文件格式是否正确
- 必填字段是否完整

**二级审查：质量检查**
- 分析是否深入
- 创新点是否可行
- 代码是否兼容

## 能力使用审计

每个阶段结束记录到 `plan/progress.md`：

```markdown
### [阶段名称] 审计
- 调用技能：[技能列表]
- 输入文件：[文件列表]
- 输出文件：[文件列表]
- 智能体数量：[数量]
- 完成时间：[时间]
- 遗留问题：[问题列表]
```

## 常见失败模式

- 跳过baseline理解直接提案 → 必须先理解baseline
- 未审查就应用创新点 → 必须经过innovation-review
- 一次性迁移多个模块 → 每个模块独立迁移和验证
- 未记录任务包 → 所有任务必须有任务包
