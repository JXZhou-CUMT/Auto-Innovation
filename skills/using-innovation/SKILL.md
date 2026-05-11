---
name: using-innovation
description: 创新迁移系统的入口路由技能。检测当前阶段，验证前置条件，路由到对应的子技能。
---

# 入口路由技能

本技能是innovation-vibecoding系统的入口点，负责：
- 阶段检测
- 前置条件验证
- 流程路由
- 规则强制执行

## 执行流程

### 1. 检测用户意图和已有进度

**首先询问用户**：

```
我会帮你完成创新迁移。请告诉我：
1. 你是否已有明确的创新思路？
   - 如果有，请描述你的想法
   - 如果没有，我会帮你分析和提出方案
   
2. 当前进度如何？
   - 是否已理解baseline？
   - 是否已确定待迁移模块？
   - 是否已完成部分工作？
```

**根据用户回答调整流程**：

| 用户情况 | 跳过的阶段 | 从哪里开始 |
|---------|-----------|-----------|
| 已有创新思路 | 跳过创新点提案和审查 | 直接进入模块提取 |
| 已理解baseline | 跳过baseline理解 | 从待迁移模型读取开始 |
| 已提取模块 | 跳过前面所有 | 直接进入模块迁移 |
| 完全新任务 | 不跳过 | 完整流程 |

### 2. 检测任务类型

根据用户请求判断任务类型：

| 用户请求特征 | 任务类型 | 下一步 |
|------------|---------|--------|
| 提到"理解baseline"、"分析模型" | 项目理解 | baseline-understanding |
| 提到"迁移"、"创新点"、"改进模型" | 创新迁移 | innovation-orchestration |
| 提到"调参"、"实验结果"、"日志分析" | 调参改进 | innovation-orchestration |
| 不明确 | 询问用户 | 等待用户明确 |

### 2. 检查plan/目录

```bash
if [ ! -d "plan/" ]; then
    echo "plan/目录不存在，需要初始化项目"
    # 创建plan/目录和必要文件
fi
```

必须存在的文件：
- `plan/project-overview.md` - 项目概览
- `plan/progress.md` - 进度记录

### 3. 阶段门控检查

**进入创新迁移阶段前**：
- ✓ baseline理解已完成
- ✓ `plan/baseline-analysis.md` 存在且非空
- ✓ 待迁移模型路径已指定

**进入调参改进阶段前**：
- ✓ 模型迁移已完成
- ✓ 实验已运行
- ✓ 结果文件路径已指定

### 4. 路由决策

根据阶段和任务类型，调用对应技能：

```
阶段1：项目理解
  → skills/baseline-understanding/

阶段2：创新迁移（复杂流程）
  → skills/innovation-orchestration/
     → 内部调度多个子智能体

阶段3：调参改进
  → skills/innovation-orchestration/
     → 调度result-analysis和parameter-tuning
```

## 强制规则

<CRITICAL>
1. 不允许跳过baseline理解直接进入迁移
2. 不允许在没有plan/目录的情况下开始工作
3. 每个阶段必须记录到progress.md
4. 用户确认后才能进入下一阶段
</CRITICAL>

## 初始化项目

如果是首次使用，创建项目结构：

```bash
mkdir -p plan/task-packets
touch plan/project-overview.md
touch plan/progress.md
```

在`project-overview.md`中记录：
- baseline模型路径
- 待迁移模型路径
- 项目目标
- 开始时间

## 示例对话

**用户**: "我想把Transformer的注意力机制迁移到我的CNN模型中"

**路由逻辑**:
1. 检测到"迁移"关键词 → 创新迁移任务
2. 检查plan/目录 → 不存在，需要初始化
3. 检查baseline理解 → 未完成
4. **决策**: 先初始化项目，然后进入baseline理解阶段

**响应**: "我会帮你完成这个迁移任务。首先需要：
1. 初始化项目结构
2. 理解你的CNN baseline模型
3. 分析Transformer注意力机制
4. 提出迁移方案

请提供：
- baseline CNN模型的路径
- Transformer模型的路径（如果有本地代码）"
