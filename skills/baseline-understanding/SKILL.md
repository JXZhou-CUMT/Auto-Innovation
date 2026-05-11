---
name: baseline-understanding
description: 深入理解baseline模型的完整工作流程，追踪特征维度变化，理解反向传播机制。调用deep-model-analysis进行全面分析。
---

# Baseline模型理解

深入分析baseline模型，为后续创新迁移打下坚实基础。

## 核心策略

**复用深入分析技能**：调用 `deep-model-analysis` 技能进行全面分析。

## 执行流程

### 1. 调用深入分析

```markdown
调用技能：skills/deep-model-analysis/

输入参数：
- 模型路径：[baseline路径]
- 分析目标：baseline模型
- 输出文件：plan/baseline-deep-analysis.md
```

### 2. 补充baseline特定分析

在深入分析基础上，额外关注：

**可扩展点识别**（迁移插入位置）：

```markdown
## 可扩展点评估

### 位置1：特征提取后
- 文件：model.py:156
- 当前维度：[B, 2048, 7, 7]
- 适合迁移：注意力模块、特征增强
- 插入方式：串联/并联
- 风险评估：低
- 理由：此处特征已充分提取，适合增强

### 位置2：残差块之间（扩展）
- 文件：model.py:120
- 当前维度：[B, 512, 28, 28]
- 适合迁移：多尺度特征融合
- 插入方式：并联
- 风险评估：中
- 理由：需要处理维度匹配

### 位置3：特定模块（替换）
- 原模块：标准卷积块
- 文件：model.py:85-95
- 功能：特征提取
- 输入维度：[B, 256, 56, 56]
- 输出维度：[B, 512, 28, 28]
- 适合替换为：深度可分离卷积、动态卷积等
- 替换要求：保持输入输出维度一致
- 风险评估：中
- 理由：替换后需验证性能不下降
```

### 3. 整合分析结果

生成 `plan/baseline-analysis.md`：

```markdown
# Baseline模型分析

## 基本信息
[从deep-analysis提取]

## 完整工作流程
[从deep-analysis提取]

## 特征维度追踪
[从deep-analysis提取完整维度表]

## 反向传播机制
[从deep-analysis提取]

## 可扩展点（迁移专用）
[补充的可扩展点分析]

## 迁移准备清单
- ✓ 理解了完整数据流
- ✓ 掌握了所有维度变化
- ✓ 识别了可插入位置
- ✓ 了解了训练机制
```

## 输出文件

- `plan/baseline-deep-analysis.md` - 深入分析结果（由deep-model-analysis生成）
- `plan/baseline-analysis.md` - 整合后的分析报告（包含可扩展点）

## 验证标准

- ✓ 完成了deep-model-analysis的所有检查项
- ✓ 识别了至少3个可扩展点
- ✓ 每个可扩展点都有维度标注
- ✓ 评估了插入风险
