---
name: module-migration
description: 将提取的模块迁移到baseline中，分三步骤：迁移、完整性审查、交付训练文件。最大限度保留原模块完整性（loss、参数、功能），确保训练流程通顺、梯度合理、可控启用。
---

# 模块迁移

将提取的模块集成到baseline模型中，通过三步骤确保迁移质量。

<CRITICAL>
三步骤流程：迁移 → 完整性审查 → 交付训练文件
关键约束：不能运行模型，只能理论推演和审查

完整性优先原则：
- 必须保留原模块的所有loss（包括辅助loss）
- 必须保留原模块的参数设置（不随意修改）
- 必须保留原模块的完整功能
- 任何简化都需要充分理由和审查批准
</CRITICAL>

## 迁移原则

1. **完整性优先**：最大限度保留原模块的loss、参数、功能
2. **流程通顺**：整体训练流程不报错
3. **任务符合**：符合baseline的训练流程和任务场景
4. **梯度合理**：梯度传播路径正确
5. **参数保持**：保持原模型参数，不随意修改
6. **可控启用**：通过参数控制是否启用创新

## 步骤1：迁移集成

### 1.1 备份baseline

```bash
cp -r baseline/ baseline_backup_$(date +%Y%m%d_%H%M%S)
```

### 1.2 集成模块文件

```python
# 在baseline模型文件中导入提取的模块
from extracted_modules.[模块名] import ExtractedModule

class BaselineModel(nn.Module):
    def __init__(self, use_innovation=False):
        super().__init__()
        self.use_innovation = use_innovation
        
        # 原有模块
        self.layer1 = ...
        self.layer2 = ...
        
        # 新增：创新模块（可选启用）
        if use_innovation:
            self.innovation_module = ExtractedModule(dim=512)
            # 如果需要适配层
            self.proj_in = nn.Linear(old_dim, new_dim)
            self.proj_out = nn.Linear(new_dim, old_dim)
```

### 1.3 集成到forward流程

```python
def forward(self, x):
    # 原有流程
    x = self.layer1(x)
    x = self.layer2(x)
    
    # 创新模块（可选）
    if self.use_innovation:
        # 维度适配
        x_adapted = self.proj_in(x)
        # 应用创新模块
        x_enhanced = self.innovation_module(x_adapted)
        # 恢复维度
        x_enhanced = self.proj_out(x_enhanced)
        # 融合（根据具体情况选择）
        x = x + x_enhanced  # 残差连接
        # 或 x = x_enhanced  # 替换
    
    # 继续原有流程
    x = self.layer3(x)
    return x
```

### 1.4 参数初始化

```python
def _init_innovation_params(self):
    """合理初始化创新模块参数"""
    if hasattr(self, 'innovation_module'):
        # 创新模块使用标准初始化
        for m in self.innovation_module.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)
        
        # 适配层使用零初始化（避免初期扰动）
        if hasattr(self, 'proj_out'):
            nn.init.zeros_(self.proj_out.weight)
            nn.init.zeros_(self.proj_out.bias)
```

### 1.5 Loss完整集成（必须执行）

<CRITICAL>
必须保留原模块的所有loss，包括主loss和所有辅助loss。
使用原模型的loss权重，不随意修改。
</CRITICAL>

```python
# 导入提取的loss模块
from extracted_modules.module_loss import ModuleLoss

class BaselineModel(nn.Module):
    def __init__(self, use_innovation=False):
        super().__init__()
        self.use_innovation = use_innovation
        
        # 原有模块
        self.layer1 = ...
        
        # 创新模块
        if use_innovation:
            self.innovation_module = ExtractedModule(dim=512)
            # 创新模块的loss（保留原模型的所有loss）
            self.innovation_loss = ModuleLoss(loss_weights={
                'main': 1.0,      # 保持原模型权重
                'aux1': 0.1,      # 保留辅助loss 1
                'aux2': 0.05      # 保留辅助loss 2
            })

def compute_loss(self, outputs, targets, use_innovation=False, **kwargs):
    """
    计算总loss，完整保留创新模块的所有loss
    """
    # Baseline的主loss
    baseline_loss = self.criterion(outputs['main'], targets)
    
    if not use_innovation:
        return baseline_loss, {'baseline': baseline_loss}
    
    # 创新模块的完整loss（保留所有组成部分）
    innovation_total_loss, innovation_loss_dict = self.innovation_loss(
        outputs['innovation'], 
        targets,
        aux_outputs=outputs.get('aux_outputs', None)  # 传递辅助输出
    )
    
    # 组合loss
    total_loss = baseline_loss + innovation_total_loss
    
    # 返回详细的loss字典（用于监控）
    loss_dict = {
        'total': total_loss,
        'baseline': baseline_loss,
        'innovation_total': innovation_total_loss,
        **{f'innovation_{k}': v for k, v in innovation_loss_dict.items()}
    }
    
    return total_loss, loss_dict
```

**Loss集成验证清单**：

```markdown
## Loss完整性检查

- [ ] 原模块的主loss已集成
- [ ] 原模块的辅助loss 1已集成
- [ ] 原模块的辅助loss 2已集成
- [ ] 所有loss权重保持原模型设置
- [ ] Loss计算所需的所有输出都已传递
- [ ] 返回了详细的loss字典用于监控
```

## 步骤2：完整性审查（强制执行）

<CRITICAL>
不能运行模型文件，只能进行理论推演和审查。
必须验证原模块的完整性是否得到保留。
</CRITICAL>

### 2.0 完整性审查（新增，优先执行）

在进行训练流程推演前，必须先审查完整性：

```markdown
## 模块完整性审查清单

### Loss完整性
- [ ] 原模块的主loss已完整迁移
- [ ] 原模块的所有辅助loss已完整迁移
- [ ] Loss权重保持原模型设置（未随意修改）
- [ ] Loss计算逻辑与原模块一致
- [ ] 所有loss所需的输出都已正确传递

**Loss完整性评分**：[已保留loss数量] / [原模块总loss数量]
- 100%：✅ 完整保留
- < 100%：❌ 不合格，必须补充缺失的loss

### 参数完整性
- [ ] 模块参数保持原模型设置
- [ ] 初始化方式与原模型一致
- [ ] 未随意修改参数值或结构
- [ ] 适配层参数设置合理（如需要）

**参数完整性评分**：
- 完全保持：✅ 合格
- 有修改：❌ 需要说明理由并重新审查

### 功能完整性
- [ ] 模块的所有功能都已保留
- [ ] 前向传播逻辑与原模块一致
- [ ] 所有必要的返回值都已保留
- [ ] 梯度传播路径完整

**功能完整性评分**：
- 完整保留：✅ 合格
- 有删减：❌ 需要说明理由并重新审查

### 完整性审查结论
- [ ] ✅ 通过完整性审查（所有项100%保留）
- [ ] ❌ 未通过完整性审查（需要补充）

**如果未通过，必须：**
1. 列出所有缺失项
2. 补充所有缺失内容
3. 重新提交完整性审查
4. 直到通过才能继续后续步骤
```

### 2.1 训练流程推演

```markdown
## 训练流程检查清单

### 数据流
- [ ] 数据加载：维度 [B, C, H, W]
- [ ] 预处理：正常
- [ ] 模型输入：维度匹配
- [ ] 创新模块输入：维度 [B, N, D]（经过适配）
- [ ] 创新模块输出：维度 [B, N, D]
- [ ] 适配层输出：维度恢复为 [B, C, H, W]
- [ ] 最终输出：维度 [B, num_classes]

### 梯度流推演
- [ ] 主干网络：梯度正常回传
- [ ] 创新模块：梯度正常回传
- [ ] 适配层：梯度正常回传
- [ ] 残差连接：梯度分流正常
- [ ] 无detach或stop_gradient操作
```

### 2.2 参数合理性审查

```markdown
## 参数审查

### 初始化
- 创新模块：Xavier初始化 ✓
- 适配层输出：零初始化 ✓（避免初期扰动）
- 理由：零初始化确保初期创新模块不影响baseline性能

### Loss权重
- 主loss权重：1.0
- 辅助loss权重：0.1
- 理由：辅助loss作为正则化，权重不宜过大
```

### 2.3 任务场景符合性

```markdown
## 场景符合性检查

### Baseline任务
- 任务类型：[如：多模态情感识别]
- 场景特点：[如：缺失模态]
- 评估指标：[如：F1-score]

### 创新模块适配
- 模块功能：[如：跨模态注意力]
- 是否符合场景：✓ 能够处理缺失模态
- 是否符合任务：✓ 增强特征表示
- 潜在冲突：无
```

### 2.4 理论推演报告

生成 `plan/migration-review.md`：

```markdown
# 迁移理论审查报告

## 训练流程推演
- 数据流：✓ 所有维度匹配
- 梯度流：✓ 无断流风险
- 结论：理论上可正常训练

## 参数合理性
- 初始化策略：✓ 合理
- Loss权重：✓ 合理
- 结论：参数设置无问题

## 任务场景符合性
- 场景匹配：✓
- 任务匹配：✓
- 结论：符合baseline任务需求

## 潜在风险
1. [风险1]：[描述]
   - 影响：[低/中/高]
   - 应对：[方案]

## 审查结论
- [ ] 通过审查，可以交付训练文件
- [ ] 需要修改：[具体问题]
```

## 步骤3：交付训练文件

### 3.0 代码审查（新增，强制执行）

<CRITICAL>
在交付训练脚本前，必须调用 migration-code-reviewer 审查代码。
审查不通过不允许交付。
</CRITICAL>

```markdown
调用技能：skills/migration-code-reviewer/

目的：全面审查迁移后的baseline代码
要求：
- 必须读取baseline所有文件
- 必须理解完整工作流程
- 必须识别所有潜在错误

输出：plan/migration-code-review-report.md

判定标准：
- ✅ 通过：无严重错误，可以交付
- ❌ 不通过：有严重错误，必须修复
```

**如果审查不通过：**
1. 查看审查报告中的"严重错误"列表
2. 逐个修复所有严重错误
3. 重新提交代码审查
4. 重复直到通过审查

**只有通过审查后才能继续步骤3.1。**

### 3.1 生成训练脚本

默认交付 `.sh` 文件，包含与baseline同等的实验参数设置。

```bash
#!/bin/bash
# train_with_innovation.sh
# 训练脚本 - 支持可选启用创新模块

# 基础参数（与baseline相同）
DATASET="path/to/dataset"
BATCH_SIZE=32
LEARNING_RATE=1e-4
EPOCHS=100
GPU_IDS="0,1,2,3"

# 创新模块控制参数（默认不启用）
USE_INNOVATION=false

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        --use-innovation)
            USE_INNOVATION=true
            shift
            ;;
        --batch-size)
            BATCH_SIZE="$2"
            shift 2
            ;;
        --lr)
            LEARNING_RATE="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# 运行训练
if [ "$USE_INNOVATION" = true ]; then
    echo "训练模式：启用创新模块"
    python train.py \
        --dataset $DATASET \
        --batch-size $BATCH_SIZE \
        --lr $LEARNING_RATE \
        --epochs $EPOCHS \
        --gpu-ids $GPU_IDS \
        --use-innovation
else
    echo "训练模式：baseline（不启用创新）"
    python train.py \
        --dataset $DATASET \
        --batch-size $BATCH_SIZE \
        --lr $LEARNING_RATE \
        --epochs $EPOCHS \
        --gpu-ids $GPU_IDS
fi
```

### 3.2 修改训练代码

```python
# train.py 中添加参数
import argparse

parser = argparse.ArgumentParser()
# 原有参数
parser.add_argument('--dataset', type=str, required=True)
parser.add_argument('--batch-size', type=int, default=32)
parser.add_argument('--lr', type=float, default=1e-4)
parser.add_argument('--epochs', type=int, default=100)
parser.add_argument('--gpu-ids', type=str, default='0')

# 创新模块控制参数
parser.add_argument('--use-innovation', action='store_true',
                    help='启用创新模块')

args = parser.parse_args()

# 创建模型
model = BaselineModel(use_innovation=args.use_innovation)
```

### 3.3 向后兼容性保证

```markdown
## 兼容性验证

### 不加参数运行（baseline模式）
```bash
bash train_with_innovation.sh
```
- 预期：与原baseline完全相同的行为
- 验证：use_innovation=False，创新模块不初始化

### 加参数运行（创新模式）
```bash
bash train_with_innovation.sh --use-innovation
```
- 预期：启用创新模块
- 验证：use_innovation=True，创新模块参与训练
```

## 输出文件

生成以下文件：

1. **训练脚本**：`train_with_innovation.sh`
2. **迁移日志**：`plan/migration-log.md`
3. **审查报告**：`plan/migration-review.md`
4. **使用说明**：`MIGRATION_README.md`

```markdown
# 迁移使用说明

## 快速开始

### Baseline模式（不启用创新）
```bash
bash train_with_innovation.sh
```

### 创新模式（启用创新）
```bash
bash train_with_innovation.sh --use-innovation
```

## 参数说明
- `--use-innovation`: 启用创新模块
- `--batch-size`: 批次大小（默认32）
- `--lr`: 学习率（默认1e-4）

## 注意事项
1. 首次运行建议使用baseline模式验证环境
2. 创新模式会增加约15%的训练时间
3. 建议先在小数据集上验证
```

## 验证标准

- ✓ 训练流程理论推演通过
- ✓ 梯度传播路径正确
- ✓ 参数初始化合理
- ✓ Loss贡献合理
- ✓ 生成了训练脚本
- ✓ 支持可选启用（--use-innovation）
- ✓ 不加参数时与baseline行为一致

## 迁移步骤

### 1. 备份baseline

```bash
# 创建备份
cp -r [baseline目录] [baseline目录]_backup_$(date +%Y%m%d)
```

### 2. 集成模块

**方式A：作为新文件添加**

```bash
# 复制提取的模块到baseline
cp -r extracted_modules/[模块名]/ baseline/modules/
```

**方式B：插入到现有文件**

```python
# 在baseline文件中添加
from modules.attention import SelfAttention

class BaselineModel(nn.Module):
    def __init__(self):
        super().__init__()
        # 原有代码
        self.layer3 = ...
        
        # 新增：注意力模块
        self.attention = SelfAttention(dim=512)
        
        self.layer4 = ...
```

### 3. 处理维度匹配

```python
# 添加适配层
self.proj_in = nn.Linear(old_dim, new_dim)
self.proj_out = nn.Linear(new_dim, old_dim)

# 在forward中使用
x = self.layer3(x)
x = self.proj_in(x)  # 维度适配
x = self.attention(x)  # 新模块
x = self.proj_out(x)  # 恢复维度
x = self.layer4(x)
```

### 4. 添加开关控制

```python
# 支持动态启用/禁用
class BaselineModel(nn.Module):
    def __init__(self, use_attention=True):
        self.use_attention = use_attention
        if use_attention:
            self.attention = SelfAttention(dim=512)
    
    def forward(self, x):
        x = self.layer3(x)
        if self.use_attention:
            x = self.attention(x)
        x = self.layer4(x)
        return x
```

### 5. 测试兼容性

```python
# 测试脚本
model = BaselineModel(use_attention=False)
x = torch.randn(2, 3, 224, 224)
out1 = model(x)  # 不使用新模块

model = BaselineModel(use_attention=True)
out2 = model(x)  # 使用新模块

print(f"输出形状一致: {out1.shape == out2.shape}")
```

## 输出文件

生成 `plan/migration-log.md`：

```markdown
# 迁移日志：[模块名]

## 迁移信息
- 迁移时间：[时间]
- 目标位置：[文件:行号]
- 迁移方式：[新文件/插入/替换]

## 代码修改
### 修改文件1：[路径]
- 行号：[行号]
- 修改类型：[添加/修改/删除]
- 修改内容：
```python
# 修改前
[原代码]

# 修改后
[新代码]
```

## 兼容性处理
1. 维度适配：[描述]
2. 参数初始化：[描述]
3. 开关控制：[描述]

## 测试结果
- 不启用新模块：✓ 输出正常
- 启用新模块：✓ 输出正常
- 形状一致性：✓
```

## 验证标准

- ✓ baseline能正常运行（不启用新模块）
- ✓ 新模块能正常工作（启用时）
- ✓ 输出维度保持一致
- ✓ 有完整的迁移日志
