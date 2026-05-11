---
name: module-extraction
description: 从待迁移模型中提取独立的、即插即用的模块。保证梯度连续、loss完整、能力最大化保留。默认保留所有loss和参数，除非有充分理由删除。
---

# 模块提取

从待迁移模型中提取创新模块，确保提取后的模块独立、完整、即插即用。

<CRITICAL>
提取目标：生成独立的.py文件，让baseline最小限度地应用创新。
核心约束：梯度不能断、loss尽可能不丢、最大限度保证能力。

最大化完整性原则：
- 默认保留所有loss（包括辅助loss）
- 默认保留所有参数（不修改原模型参数）
- 默认保留所有返回值（除非明确无用）
- 删除任何内容都需要充分理由和审查
</CRITICAL>

## 提取原则

1. **独立性**：提取为独立的.py文件，可直接导入
2. **完整性优先**：保留模块的完整功能，最小化改动
3. **即插即用**：下一步只需对齐输入输出即可使用
4. **能力最大化保留**：梯度连续、loss完整、参数不变、创新性不损失

## 完整性保留标准

### Loss保留原则
- ✅ **默认保留**：所有与模块相关的loss都应保留
- ❌ **禁止删除**：不允许以"简化"为由删除loss
- ⚠️ **删除条件**：只有在以下情况才考虑删除：
  1. Loss与baseline任务完全不兼容（需详细说明）
  2. Loss会导致训练不稳定（需提供证据）
  3. Loss计算成本过高且可证明对性能无贡献

### 参数保留原则
- ✅ **默认保留**：保持原模型的所有参数设置
- ❌ **禁止修改**：不允许随意修改参数值、初始化方式
- ⚠️ **修改条件**：只有在以下情况才考虑修改：
  1. 参数与baseline维度不兼容（需添加适配层）
  2. 参数会导致数值不稳定（需提供证据）

### 返回值保留原则
- ✅ **默认保留**：保留所有返回值
- ⚠️ **删除条件**：只有明确无用的返回值才删除（如：仅用于可视化的注意力权重）

## 提取步骤

### 1. 分析模块在整体中的作用

<thinking>
用户强调要考虑模块在整体模型中的作用，包括loss、输入输出、返回值等。这是关键的分析步骤。
</thinking>

```markdown
## 模块角色分析

### 功能定位
- 模块名称：[如：SelfAttention]
- 在原模型中的位置：[如：encoder第3层]
- 主要功能：[如：捕获长距离依赖]

### 输入输出分析
- 输入：[维度和含义]
- 输出：[维度和含义]
- 返回值数量：[单个/多个]
- 多余返回值：
  - [返回值1]：作用是[描述]，是否必需：[是/否]
  - [返回值2]：作用是[描述]，是否必需：[是/否]

### Loss相关性
- 是否有专用loss：[是/否]
- Loss类型：[如：辅助loss、对比loss]
- Loss作用：[如：正则化、特征对齐]
- 是否必须剥离：[是/否]
- 不剥离的影响：[描述]

### 梯度流分析
- 梯度路径：[描述梯度如何流经此模块]
- 关键梯度连接：[哪些连接不能断]
- 潜在断点：[可能导致梯度断流的地方]
```

### 2. 提取核心模块

**创建独立文件**：`extracted_modules/[模块名].py`

```python
"""
[模块名] - 从[原模型]提取
原始位置：[文件路径:行号]
提取时间：[时间]
"""

import torch
import torch.nn as nn
# 只保留必要的依赖

class ExtractedModule(nn.Module):
    """
    [模块功能描述]
    
    Args:
        [参数说明]
    
    Input:
        x: [维度说明]
    
    Output:
        out: [维度说明]
        [其他返回值]: [说明]（如果必需）
    """
    def __init__(self, ...):
        super().__init__()
        # 保留原始结构，最小改动
        
    def forward(self, x):
        # 保持梯度连续
        # 返回必要的值
        return out
```

### 3. 返回值处理决策

```markdown
## 返回值评估

### 原始返回值
1. 主输出：[维度] - 必需
2. 注意力权重：[维度] - 作用：可视化
   - 对baseline是否必需：否
   - 删除影响：无功能影响
   - 决策：删除
3. 中间特征：[维度] - 作用：辅助loss计算
   - 对baseline是否必需：取决于是否保留辅助loss
   - 删除影响：可能降低性能
   - 决策：保留（如果保留loss）

### 精简后返回值
- 主输出：[维度]
- [保留的返回值]：[维度]（如果必需）
```

### 4. Loss处理决策（强制完整性审查）

<CRITICAL>
默认立场：保留所有loss
删除任何loss都需要经过严格审查和充分论证
</CRITICAL>

```markdown
## Loss完整性评估

### 原模型Loss结构（必须完整列出）
- 主loss：[类型] - 权重：[值] - 作用：[描述]
- 辅助loss 1：[类型] - 权重：[值] - 作用：[描述]
- 辅助loss 2：[类型] - 权重：[值] - 作用：[描述]
- 模块专用loss：[类型] - 权重：[值] - 作用：[描述]

### 保留决策（默认：全部保留）

#### Loss 1：主loss
- **决策**：✅ 保留（必须）
- 理由：核心训练目标
- 实现方式：在extracted_modules/[模块名]_loss.py中实现

#### Loss 2：辅助loss（例如：对比学习loss）
- **决策**：✅ 保留（默认）
- 理由：原模型使用此loss提升性能，删除可能降低效果
- 实现方式：在extracted_modules/[模块名]_loss.py中实现
- 集成方式：在baseline训练循环中添加此loss项

#### Loss 3：正则化loss
- **决策**：✅ 保留（默认）
- 理由：防止过拟合，保持原模型训练稳定性
- 实现方式：在extracted_modules/[模块名]_loss.py中实现

### 删除审查（仅在必要时）

如果考虑删除某个loss，必须填写以下审查表：

#### 删除审查表：[Loss名称]
- **删除理由**：[必须详细说明]
- **与baseline任务的不兼容性**：[具体说明]
- **删除后的性能影响评估**：[预期影响]
- **是否有替代方案**：[是/否，如有请说明]
- **删除风险等级**：[低/中/高]
- **审查结论**：
  - [ ] ✅ 批准删除（风险可控）
  - [ ] ❌ 拒绝删除（必须保留）
  - [ ] ⚠️ 条件删除（需进一步验证）

### 保留实现方案（推荐）

创建独立的loss文件：`extracted_modules/[模块名]_loss.py`

```python
"""
[模块名] Loss函数
从[原模型]提取，保持原始实现
"""

import torch
import torch.nn as nn

class ModuleLoss(nn.Module):
    """
    完整保留原模型的loss计算
    
    包含：
    - 主loss：[描述]
    - 辅助loss：[描述]
    """
    def __init__(self, loss_weights=None):
        super().__init__()
        # 保持原模型的loss权重
        self.loss_weights = loss_weights or {
            'main': 1.0,
            'aux1': 0.1,
            'aux2': 0.05
        }
        
    def forward(self, outputs, targets, **kwargs):
        """
        计算总loss
        
        Returns:
            total_loss: 总loss
            loss_dict: 各部分loss的字典（用于监控）
        """
        losses = {}
        
        # 主loss（必须保留）
        losses['main'] = self.compute_main_loss(outputs, targets)
        
        # 辅助loss（默认保留）
        if 'aux_outputs' in kwargs:
            losses['aux1'] = self.compute_aux_loss(kwargs['aux_outputs'])
        
        # 计算加权总loss
        total_loss = sum(
            self.loss_weights[k] * v 
            for k, v in losses.items()
        )
        
        return total_loss, losses
```

### 集成说明

在baseline的训练循环中集成：

```python
from extracted_modules.module_loss import ModuleLoss

# 初始化loss（保持原模型权重）
module_loss_fn = ModuleLoss(loss_weights={
    'main': 1.0,
    'aux1': 0.1,  # 保留辅助loss
    'aux2': 0.05
})

# 训练循环中
outputs = model(inputs)
total_loss, loss_dict = module_loss_fn(outputs, targets)

# 监控各部分loss
for k, v in loss_dict.items():
    print(f"{k}_loss: {v.item()}")
```
```

### 5. 梯度连续性保证

```python
# 在提取的模块中确保梯度连续

class ExtractedModule(nn.Module):
    def forward(self, x):
        # ✓ 使用in-place操作时要小心
        # ✗ 避免：x = x.detach()  # 会断梯度
        
        # ✓ 保持计算图连续
        out = self.layer1(x)
        out = self.layer2(out)  # 梯度可以回传
        
        # ✓ 如果需要分支，确保所有分支都参与梯度
        if self.use_residual:
            out = out + x  # 残差连接保持梯度
        
        return out
```

### 2. 追踪依赖

```bash
# 查找模块的所有导入
grep -n "^import\|^from" [目标文件]

# 查找类/函数的调用
grep -rn "[函数名]" --include="*.py"
```

### 3. 提取代码

创建 `extracted_modules/[模块名]/` 目录：

```
extracted_modules/
└── attention_module/
    ├── attention.py      # 主模块
    ├── utils.py          # 工具函数
    ├── __init__.py       # 包初始化
    └── README.md         # 说明文档
```

### 4. 处理依赖

**内部依赖**：一起提取
**外部依赖**：记录到requirements中

```python
# 在提取的代码中添加注释
# 原始位置：vit/attention.py:45-89
# 依赖：torch, einops
# 提取时间：2026-05-09
```

### 5. 独立性测试

```python
# 创建测试脚本
# extracted_modules/attention_module/test.py

import torch
from attention import SelfAttention

# 测试模块是否能独立运行
x = torch.randn(2, 196, 768)
attn = SelfAttention(dim=768)
out = attn(x)
print(f"输入形状: {x.shape}")
print(f"输出形状: {out.shape}")
print("✓ 模块提取成功，可独立运行")
```

## 输出文件

生成 `plan/extraction-log.md`：

```markdown
# 模块提取日志

## 提取模块：[模块名]

### 提取内容
- 主文件：extracted_modules/[模块名]/[文件名]
- 代码行数：[行数]
- 依赖库：[列表]

### 原始位置
- 源模型：[模型名]
- 源文件：[路径]
- 源代码行：[起始-结束]

### 修改记录
1. [修改1]：[原因]
2. [修改2]：[原因]

### 测试结果
- 独立运行：✓/✗
- 输入输出：[描述]
```

## 验证标准

- ✓ 提取的代码能独立运行
- ✓ 所有依赖都已识别
- ✓ 添加了来源注释
- ✓ 通过了独立性测试
