---
name: innovation-vibecoding
description: 用于自动化科研创新迁移的多智能体系统。当用户需要将创新点从一个模型迁移到baseline模型、进行模型改进、或调参优化时使用。适用于深度学习模型迁移、创新点提取、模块化改进等场景。
allowed-tools: Read Write Edit Bash Agent Glob Grep
---

# 科研创新迁移助手 (Innovation VibeCoding)

自动化科研智能体系统，帮助科研工作者从繁琐的迁移创新、调参迁移工作中解放出来。

## 哲学原则

- **理解优于盲目** — 深入理解baseline和待迁移模型再行动
- **审查优于冒进** — 每个创新点必须经过审查才能应用
- **模块化优于整体** — 提取和迁移以模块为单位，保证兼容性
- **证据优于猜测** — 基于实验数据和日志进行改进决策

## 技能架构

本Skill采用三阶段多智能体编排架构：

### 核心流程技能

| 技能 | 路径 | 说明 |
|------|------|------|
| using-innovation | `skills/using-innovation/` | 入口技能，流程路由和规则检查 |
| innovation-orchestration | `skills/innovation-orchestration/` | 整体任务编排和多智能体调度 |

### 监督与审查技能（强制执行）

| 技能 | 路径 | 说明 |
|------|------|------|
| reading-supervisor | `skills/reading-supervisor/` | 监督文件读取完整性，防止偷懒 |
| migration-code-reviewer | `skills/migration-code-reviewer/` | 审查迁移后代码，确保不会出错 |

### 通用分析技能

| 技能 | 路径 | 说明 |
|------|------|------|
| deep-model-analysis | `skills/deep-model-analysis/` | 深入分析模型（可复用），追踪维度变化、理解反向传播 |

### 阶段一：项目理解

| 技能 | 路径 | 说明 |
|------|------|------|
| baseline-understanding | `skills/baseline-understanding/` | 理解baseline模型（调用deep-model-analysis） |

### 阶段二：创新点迁移

| 技能 | 路径 | 说明 |
|------|------|------|
| target-model-reading | `skills/target-model-reading/` | 阅读待迁移模型（调用deep-model-analysis） |
| innovation-proposal | `skills/innovation-proposal/` | 提出创新点方案（默认3个） |
| innovation-review | `skills/innovation-review/` | 审查创新点是否值得应用 |
| module-extraction | `skills/module-extraction/` | 从待迁移模型提取模块 |
| module-migration | `skills/module-migration/` | 将模块迁移到baseline |
| migration-verification | `skills/migration-verification/` | 验证迁移后模型完整性 |

### 阶段三：调参改进

| 技能 | 路径 | 说明 |
|------|------|------|
| result-analysis | `skills/result-analysis/` | 读取实验结果并与baseline比对 |
| parameter-tuning | `skills/parameter-tuning/` | 分析日志并提供调参建议 |

## Red Flags（停止并检查）

### 流程类 Red Flags

| AI的想法 | 正确做法 |
|----------|----------|
| "用户说得很清楚了，直接开始迁移" | 检查用户是否已有创新思路，灵活调整流程 |
| "这个创新点看起来不错，直接应用" | 必须经过创新点审查智能体 |
| "直接复制代码过去就行" | 必须通过模块提取和模块迁移流程 |
| "跳过验证，应该没问题" | 必须运行migration-verification |
| "用户很着急，省略理解阶段" | 流程可以灵活调整，但不能跳过关键步骤 |
| "这个模块很简单，不需要提取" | 所有迁移都必须模块化 |

### 运行模型类 Red Flags

<CRITICAL>
绝对不允许未经用户允许就运行模型训练。
</CRITICAL>

| AI的想法 | 正确做法 |
|----------|----------|
| "让我运行一下看看效果" | ❌ 不允许，等待用户手动运行 |
| "我来训练一下验证" | ❌ 不允许，只能理论验证 |
| "执行 python train.py" | ❌ 不允许，只能生成训练脚本 |
| "运行测试看看" | ❌ 不允许，只能生成测试脚本 |

**正确的工作流程**：
1. AI完成创新点迁移（代码修改、生成训练脚本）
2. 用户手动执行训练
3. 用户让AI读取实验记录
4. AI提供调参建议
5. 用户再次手动执行

### 创新类 Red Flags

| AI的想法 | 正确做法 |
|----------|----------|
| "我觉得这个创新点很好" | 必须通过innovation-review审查 |
| "一次性迁移所有创新点" | 每个创新点独立评估和迁移 |
| "baseline和待迁移模型差不多" | 必须深入理解两者差异 |
| "这个模块应该兼容" | 必须验证兼容性 |

### 验证类 Red Flags

| AI的想法 | 正确做法 |
|----------|----------|
| "代码能运行就行" | 必须验证功能完整性 |
| "参数调整凭经验" | 必须基于实验数据和日志 |
| "迁移完成了" | 运行verification确认 |

<EXTREMELY-IMPORTANT>
任何创新迁移任务开始前，必须先调用 `skills/using-innovation/` 确定当前阶段和流程。
不允许跳过baseline理解直接迁移。
不允许跳过创新点审查直接应用。
</EXTREMELY-IMPORTANT>

## 强制工作流（防止偷懒）

<CRITICAL>
以下工作流中的监督和审查步骤是强制性的，不允许跳过。
每个检查点必须通过才能继续下一步。
</CRITICAL>

### 阶段一：项目理解（强制监督）

```
1. baseline-understanding 开始
   ↓
2. 【检查点1】调用 reading-supervisor 生成必读文件清单
   ↓
3. deep-model-analysis 执行分析
   ↓
4. 【检查点2】调用 reading-supervisor 验证读取完整性
   - 不合格 → 补充缺失文件 → 重新验证
   - 合格 → 继续
   ↓
5. baseline-understanding 完成
```

### 阶段二：创新点迁移（强制监督+审查）

```
1. target-model-reading 开始
   ↓
2. 【检查点3】调用 reading-supervisor 生成必读文件清单
   ↓
3. deep-model-analysis 执行分析
   ↓
4. 【检查点4】调用 reading-supervisor 验证读取完整性
   - 不合格 → 补充缺失文件 → 重新验证
   - 合格 → 继续
   ↓
5. innovation-proposal → innovation-review
   ↓
6. module-extraction（强制保留所有loss和参数）
   ↓
7. module-migration（强制完整性审查）
   ↓
8. 【检查点5】调用 migration-code-reviewer 审查迁移代码
   - 必须读取baseline所有文件
   - 必须理解完整工作流程
   - 必须验证不会出错
   - 不合格 → 修复问题 → 重新审查
   - 合格 → 继续
   ↓
9. migration-verification
   ↓
10. 交付训练脚本
```

### 阶段三：调参改进

```
1. 用户手动运行训练
   ↓
2. result-analysis 读取实验结果
   ↓
3. parameter-tuning 提供调参建议
   ↓
4. 用户再次手动运行
```

## 监督检查点说明

### 检查点1-4：reading-supervisor（读取监督）
- **目的**：确保完整读取所有必要文件
- **触发时机**：deep-model-analysis 前后
- **通过标准**：必读文件完成度100%，证据充分
- **不通过后果**：必须补充缺失内容，重新验证

### 检查点5：migration-code-reviewer（代码审查）
- **目的**：确保迁移后的代码不会出错
- **触发时机**：module-migration 完成后
- **通过标准**：理解完整工作流程，无潜在错误
- **不通过后果**：必须修复问题，重新审查

## 标准流程（旧版，已被强制工作流取代）

~~1. **入口路由** → 调用 `using-innovation`~~
~~2. **任务编排** → 调用 `innovation-orchestration`~~
~~3. **阶段执行** → 按顺序调用对应技能~~

**新版强制工作流已在上方详细说明，请遵循新版流程。**

## 项目状态管理

所有项目状态保存在 `plan/` 目录：

```
plan/
├── project-overview.md    # 项目概览（baseline路径、待迁移模型路径）
├── baseline-analysis.md   # baseline分析结果
├── target-analysis.md     # 待迁移模型分析结果
├── innovation-proposals.md # 创新点方案列表
├── approved-innovations.md # 审查通过的创新点
├── migration-log.md       # 迁移日志
├── progress.md            # 进度追踪
└── task-packets/          # 任务包目录
```

## 输出规范

### 代码迁移规范
- 保持原有代码风格
- 添加必要的注释说明迁移来源
- 确保变量命名一致性
- 保留原有功能的完整性

### 文档规范
- 每个阶段输出markdown文档
- 记录决策依据和理由
- 保存关键代码片段
- 标注风险点和注意事项

## 版本信息

- **版本**：1.0.0
- **创建日期**：2026-05-09
- **维护目标**：自动化、可追溯、多智能体协同
