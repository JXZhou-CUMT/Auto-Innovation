---
name: deep-model-analysis
description: 深入分析模型的完整工作流程，追踪特征维度变化，理解反向传播和loss机制。可复用于baseline和待迁移模型分析。强制完整读取所有文件，由reading-supervisor监督。
allowed-tools: Read Grep Glob Agent
---

# 深入模型分析（通用）

对模型进行全方位深入分析，为创新迁移打下坚实基础。

<CRITICAL>
本技能必须完整读取所有必要文件，不允许偷懒。
每个文件读取后必须记录证据（内容摘要）。
由 reading-supervisor 监督执行，不合格必须重做。
</CRITICAL>

## 分析目标

1. **完整代码流程**：从数据加载到输出的每一步，必须读取所有相关文件
2. **特征维度追踪**：每层的输入输出维度变化，必须完整追踪
3. **反向传播机制**：梯度流、参数更新、loss计算，必须深入分析
4. **应用场景理解**：通过论文理解模型背景和任务
5. **潜在问题识别**：维度不匹配、梯度消失、任务不匹配等

## 完整性保证机制

### 零容忍偷懒原则
- ❌ 不允许："大致看了一下"
- ❌ 不允许："主要文件已读取"
- ❌ 不允许："核心代码已理解"
- ✅ 必须：逐文件完整读取并记录证据

## 执行步骤

### 步骤0：生成必读文件清单（新增，强制执行）

<CRITICAL>
在开始分析前，必须先调用 reading-supervisor 生成必读文件清单。
</CRITICAL>

```markdown
调用技能：skills/reading-supervisor/

目的：生成必读文件清单
输出：plan/required-files-checklist.md

清单内容：
- 核心文件（必须全部读取）
- 重要文件（必须全部读取）
- 辅助文件（建议读取）
```

**在继续后续步骤前，必须确认清单已生成。**

### 1. 论文阅读与项目背景理解（如果有）

<CRITICAL>
如果项目提供了论文PDF，必须完整读取，不允许跳过。
读取后必须记录关键信息作为证据。
</CRITICAL>

```markdown
## 调用PDF读取技能
如果项目提供了论文PDF，调用 `pdf` 技能读取：

### 关键信息提取

#### 任务背景
- 任务类型：[图像分类/目标检测/多模态情感识别/...]
- 应用场景：[具体场景，如：缺失模态情况下的情感识别]
- 任务特点：[如：处理缺失信息、长尾分布、小样本等]

#### 数据集信息
- 数据集名称：[如：CMU-MOSEI, IEMOCAP]
- 数据特点：[如：包含视觉、音频、文本三模态]
- 数据规模：[样本数量]
- 缺失情况：[如：30%样本存在模态缺失]
- 类别分布：[如：7类情感，类别不平衡]

#### 分类目标
- 分类任务：[二分类/多分类/多标签]
- 类别定义：[具体类别，如：积极/消极/中性]
- 输出形式：[softmax概率/sigmoid/回归值]

#### 评估指标
- 主要指标：[Accuracy/F1/mAP/...]
- 次要指标：[Precision/Recall/...]
- 特殊指标：[如：缺失模态下的性能]
- 对比基准：[baseline性能]

#### 核心创新点
- 创新点1：[描述]
- 创新点2：[描述]
- 技术本质：[去除学术包装后的本质，如：本质是通过跨模态注意力补偿缺失信息]

#### 模型架构
- 架构图：[描述或截图]
- 特殊设计：[如：缺失模态处理模块]
```

### 2. 完整代码流程分析

**2.1 定位关键文件**

```bash
# 查找入口文件
find . -name "train*.py" -o -name "main*.py" -o -name "run*.py"

# 查找模型定义
find . -name "model*.py" -o -name "network*.py" -o -name "*net.py"

# 查找数据加载
find . -name "data*.py" -o -name "dataset*.py" -o -name "loader*.py"
```

**2.2 数据流追踪**

从数据加载开始，逐步追踪：

```python
# 示例追踪记录
数据加载 → 预处理 → 模型输入 → 特征提取 → 输出 → Loss计算

# 详细记录每一步
1. DataLoader
   - 输入：原始数据路径
   - 输出：batch数据
   - 维度：[B, C, H, W] 或 [B, T, D]
   
2. 预处理
   - 输入维度：[B, C, H, W]
   - 操作：resize, normalize
   - 输出维度：[B, C, 224, 224]
```

### 3. 特征维度完整追踪

<thinking>
这是用户强调的重点，需要详细说明如何追踪每一步的维度变化。
</thinking>

**创建维度追踪表**：

```markdown
## 特征维度追踪表

| 步骤 | 模块/层 | 输入维度 | 输出维度 | 操作 | 文件位置 |
|------|---------|---------|---------|------|---------|
| 1 | DataLoader | - | [32, 3, 224, 224] | 数据加载 | data.py:45 |
| 2 | Conv1 | [32, 3, 224, 224] | [32, 64, 112, 112] | 7x7 conv, stride=2 | model.py:78 |
| 3 | MaxPool | [32, 64, 112, 112] | [32, 64, 56, 56] | 3x3 pool | model.py:82 |
| 4 | Layer1 | [32, 64, 56, 56] | [32, 256, 56, 56] | ResBlock×3 | model.py:90 |
| 5 | Layer2 | [32, 256, 56, 56] | [32, 512, 28, 28] | ResBlock×4 | model.py:95 |
| ... | ... | ... | ... | ... | ... |
| N | FC | [32, 2048] | [32, 1000] | 全连接 | model.py:150 |
```

**验证维度追踪**：

```python
# 创建维度验证脚本
import torch
from model import Model

model = Model()
x = torch.randn(1, 3, 224, 224)

# 逐层打印维度
print(f"输入: {x.shape}")

# 如果模型支持，hook每一层
def print_shape(name):
    def hook(module, input, output):
        print(f"{name}: {input[0].shape} → {output.shape}")
    return hook

# 注册hooks
for name, module in model.named_modules():
    module.register_forward_hook(print_shape(name))

output = model(x)
print(f"输出: {output.shape}")
```

### 4. 反向传播深入分析

**4.1 Loss函数分析**

```python
# 定位loss计算
grep -rn "loss\s*=" --include="*.py"

# 分析loss组成
## Loss类型
- 主loss：[CrossEntropyLoss/MSELoss/...]
- 辅助loss：[如有]
- loss权重：[各部分权重]

## Loss计算位置
- 文件：train.py:234
- 输入：predictions [B, C], targets [B]
- 输出：scalar loss
```

**4.2 梯度流分析**

```python
# 检查梯度流
def check_gradients(model):
    """检查哪些参数有梯度"""
    for name, param in model.named_parameters():
        if param.grad is not None:
            grad_norm = param.grad.norm().item()
            print(f"{name}: grad_norm={grad_norm:.6f}")
        else:
            print(f"{name}: NO GRADIENT")

# 识别潜在问题
- 梯度消失：某些层grad_norm < 1e-7
- 梯度爆炸：某些层grad_norm > 100
- 梯度断流：某些参数没有梯度
```

**4.3 参数更新机制**

```python
# 分析优化器配置
## 优化器类型
- 类型：Adam/SGD/AdamW
- 学习率：1e-4
- 权重衰减：1e-5
- 其他参数：[如momentum]

## 参数分组
- backbone：lr=1e-4
- head：lr=1e-3
- 冻结层：[如有]
```

### 5. 潜在问题识别

**5.1 维度匹配问题**

```markdown
## 关键维度点
1. 模型输入接口：[B, 3, 224, 224]
   - 可扩展性：是否支持其他输入尺寸
   
2. 特征提取输出：[B, 2048, 7, 7]
   - 迁移插入点：可在此处插入新模块
   
3. 分类器输入：[B, 2048]
   - 维度要求：新模块输出必须匹配
```

**5.2 任务匹配性分析**

```markdown
## 任务类型
- 当前任务：[图像分类/目标检测/...]
- 输入模态：[单模态/多模态]
- 特殊场景：[如：缺失模态处理]

## 迁移兼容性
- 待迁移创新是否适用于此任务
- 是否需要任务适配
```

**5.3 训练稳定性分析**

```markdown
## 稳定性指标
- 是否使用BatchNorm/LayerNorm
- 是否有残差连接
- 激活函数类型
- 初始化方法
```

## 输出文件

生成 `plan/[model-name]-deep-analysis.md`：

```markdown
# [模型名称] 深入分析

## 论文理解（如有）
- 论文标题：[标题]
- 应用场景：[场景描述]
- 核心创新：[创新点列表]
- 特殊设计：[特殊设计说明]

## 完整代码流程
[流程图或文字描述]

## 特征维度追踪表
[完整的维度追踪表]

## 反向传播机制
### Loss函数
[详细说明]

### 梯度流
[分析结果]

### 参数更新
[优化器配置]

## 潜在问题
1. [问题1]：[描述和影响]
2. [问题2]：[描述和影响]

## 迁移关键点
1. **输入接口**：[维度和格式]
2. **可插入位置**：[位置列表及维度要求]
3. **输出接口**：[维度和格式]
4. **注意事项**：[特殊要求]
```

### 6. 完整性监督验证（新增，强制执行）

<CRITICAL>
分析完成后，必须调用 reading-supervisor 验证读取完整性。
如果验证不合格，必须补充缺失内容并重新验证。
</CRITICAL>

```markdown
调用技能：skills/reading-supervisor/

目的：验证读取完整性
输入：plan/required-files-checklist.md（步骤0生成的清单）
输出：plan/reading-supervision-report.md

验证内容：
1. 所有必读文件是否已读取
2. 每个文件是否有充分的读取证据
3. 是否遗漏关键内容

判定标准：
- 合格：必读文件完成度 100%，证据充分
- 不合格：必读文件完成度 < 100%，或证据不足
```

**如果验证不合格：**
1. 查看监督报告中的"缺失内容识别"
2. 补充读取所有缺失文件
3. 更新分析报告
4. 重新提交监督验证
5. 直到验证合格才能继续后续流程

## 文件读取证据要求

每个读取的文件必须记录以下证据：

### 模型文件证据
- 主要类名和继承关系
- 关键方法列表（至少3个）
- 输入输出维度
- 特殊设计说明

### 训练文件证据
- 训练循环结构描述
- Loss计算位置（文件:行号）
- 优化器配置详情
- 学习率调度策略

### 数据文件证据
- 数据集类名
- 数据预处理步骤
- 返回数据格式和维度
- 特殊处理逻辑

### Loss文件证据
- Loss类名和类型
- Loss组成（主loss + 辅助loss）
- 各部分权重
- 计算逻辑说明

## 验证标准

- ✓ **步骤0完成**：生成了必读文件清单
- ✓ 完整追踪了数据流的每一步
- ✓ 记录了所有关键层的维度变化
- ✓ 理解了loss计算和梯度流
- ✓ 识别了至少3个可插入位置
- ✓ 标注了潜在的兼容性问题
- ✓ **步骤6完成**：通过了reading-supervisor的完整性验证
- ✓ **所有文件都有充分的读取证据**
