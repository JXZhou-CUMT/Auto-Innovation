# Innovation VibeCoding

自动化科研创新迁移系统 - 将科研工作者从繁琐的模型迁移和调参工作中解放出来。

## 功能特性

- **智能理解**：深入分析baseline和待迁移模型
- **创新提案**：自动生成多个创新迁移方案
- **严格审查**：多维度评估方案可行性
- **模块化迁移**：安全、可控的模块提取和集成
- **自动验证**：全面的功能和性能测试
- **智能调参**：基于实验数据的参数优化建议

## 工作流程

```
阶段1：项目理解
  └─ baseline-understanding

阶段2：创新迁移
  ├─ target-model-reading
  ├─ innovation-proposal (×3并行)
  ├─ innovation-review
  ├─ module-extraction
  ├─ module-migration
  └─ migration-verification

阶段3：调参改进
  ├─ result-analysis
  └─ parameter-tuning
```

## 快速开始

1. 确保项目根目录有baseline模型代码
2. 准备待迁移模型代码或论文
3. 告诉AI："我想将[待迁移模型]的[创新点]迁移到我的[baseline模型]中"
4. 按照引导提供必要信息
5. 系统会自动完成分析、提案、审查、迁移、验证全流程

## 目录结构

```
innovation-vibecoding/
├── SKILL.md                    # 主技能入口
├── skills/                     # 子技能目录
│   ├── using-innovation/       # 入口路由
│   ├── innovation-orchestration/ # 编排
│   ├── baseline-understanding/ # baseline理解
│   ├── target-model-reading/   # 待迁移模型读取
│   ├── innovation-proposal/    # 创新点提案
│   ├── innovation-review/      # 创新点审查
│   ├── module-extraction/      # 模块提取
│   ├── module-migration/       # 模块迁移
│   ├── migration-verification/ # 迁移验证
│   ├── result-analysis/        # 结果分析
│   └── parameter-tuning/       # 参数调优
└── plan-template/              # 项目模板
    ├── project-overview.md
    ├── progress.md
    └── notes.md
```

## 使用示例

**场景1：迁移注意力机制**
```
用户：我想把Transformer的自注意力机制迁移到我的ResNet中
AI：好的，我会帮你完成。请提供：
    1. ResNet代码路径
    2. Transformer代码路径（或论文链接）
```

**场景2：调参优化**
```
用户：模型训练完了，但是过拟合了，帮我分析一下
AI：我会分析训练日志并提供调参建议。请提供：
    1. 训练日志路径
    2. baseline结果（如果有）
```

## 核心原则

- **理解优于盲目**：深入理解后再行动
- **审查优于冒进**：每个创新点必须审查
- **模块化优于整体**：以模块为单位迁移
- **证据优于猜测**：基于数据做决策

## 版本信息

- 版本：1.0.0
- 创建日期：2026-05-09
- 适用平台：Claude Code, Cursor, 其他支持Agent Skills的平台

## 许可证

[根据需要添加许可证信息]
