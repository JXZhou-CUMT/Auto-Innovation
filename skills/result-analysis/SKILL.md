---
name: result-analysis
description: 读取实验结果，记录到结构化CSV表格，与baseline对比分析。支持复杂表头（数据集-missing_rate-指标）和参数简记。先询问用户日志位置、格式和指标需求，再执行数据提取和记录。
allowed-tools: Read Write Bash AskUserQuestion
---

# 实验结果分析

读取和分析实验结果，建立结构化的实验记录表格。

<CRITICAL>
先询问再做原则：
- 必须先询问用户日志文件位置和格式
- 必须先了解日志结构
- 必须先确认需要记录的指标
- 不允许假设日志格式和指标
</CRITICAL>

## 分析目标

1. **结构化记录**：将实验结果记录到CSV表格（论文指标+其他指标）
2. **对比分析**：与baseline比较关键指标
3. **参数追踪**：记录实验参数配置
4. **趋势分析**：识别性能变化趋势

## 执行步骤

### 步骤0：询问用户需求（强制执行）

<CRITICAL>
在开始分析前，必须先询问用户以下信息。
</CRITICAL>

**询问清单**：

1. **日志文件位置**
   ```
   问：请提供实验日志文件的路径
   例如：logs/exp_20260509_143022.log
   或者：请告诉我日志文件通常存放在哪个目录？
   ```

2. **日志文件格式**
   ```
   问：请提供一个示例日志文件，让我了解日志结构
   或者：日志文件是什么格式？（txt/log/json）
   ```

3. **实验场景**
   ```
   问：你的实验场景是什么？
   例如：测试不同missing rate下的模型表现
   ```

4. **需要记录的论文指标**
   ```
   问：需要记录哪些论文指标？
   例如：ACC, F1, Precision, Recall
   
   问：这些指标是按什么维度记录的？
   例如：按数据集（IEMOCAP, CMU-MOSI）和missing rate（0.1-0.7）
   ```

5. **需要记录的其他指标**
   ```
   问：除了论文指标，还需要记录哪些辅助调参的指标？
   例如：训练loss, 验证loss, 学习率变化, 梯度范数等
   ```

6. **数据集信息**
   ```
   问：实验使用了哪些数据集？
   例如：IEMOCAP, CMU-MOSI, CMU-MOSEI
   ```

7. **Missing Rate范围**
   ```
   问：测试了哪些missing rate？
   例如：0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7
   ```

### 步骤1：理解日志结构

用户提供示例日志文件后，读取并分析：

```python
# 读取示例日志
with open('logs/example.log', 'r') as f:
    sample_lines = f.readlines()[:50]  # 读取前50行

# 分析日志结构
print("日志结构分析：")
for i, line in enumerate(sample_lines):
    print(f"{i+1}: {line.strip()}")
```

**向用户确认**：
```
问：我看到日志中有以下格式的内容：
[示例行1]
[示例行2]
[示例行3]

请确认：
1. 实验指标通常在哪种格式的行中？
2. 数据集信息在哪里？
3. Missing rate信息在哪里？
```

### 步骤2：创建Python工具

创建两个独立的Python工具文件：

#### 工具1：提取日志内容 (`extract_log.py`)

```python
"""
extract_log.py - 从日志文件中提取实验结果
"""
import re
from pathlib import Path
from typing import Dict, List, Any

def extract_results_from_log(
    log_file: str,
    dataset_pattern: str = r'Dataset:\s*(\w+)',
    mr_pattern: str = r'MR=([\d.]+)',
    metric_patterns: Dict[str, str] = None
) -> Dict[str, Any]:
    """
    从日志文件中提取实验结果
    
    Args:
        log_file: 日志文件路径
        dataset_pattern: 数据集匹配正则表达式
        mr_pattern: Missing Rate匹配正则表达式
        metric_patterns: 指标匹配正则表达式字典
            例如: {'ACC': r'ACC=([\d.]+)', 'F1': r'F1=([\d.]+)'}
    
    Returns:
        results: {
            'exp_name': str,
            'dataset': str,
            'paper_metrics': {  # 论文指标
                (dataset, mr): {'ACC': 0.85, 'F1': 0.83, ...}
            },
            'other_metrics': {  # 其他指标
                'train_loss': [...],
                'val_loss': [...],
                ...
            },
            'params': {...}  # 参数配置
        }
    """
    if metric_patterns is None:
        metric_patterns = {
            'ACC': r'ACC=([\d.]+)',
            'F1': r'F1=([\d.]+)'
        }
    
    results = {
        'exp_name': Path(log_file).stem,
        'dataset': None,
        'paper_metrics': {},
        'other_metrics': {
            'train_loss': [],
            'val_loss': [],
            'learning_rate': []
        },
        'params': {}
    }
    
    current_dataset = None
    current_mr = None
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            # 提取数据集
            dataset_match = re.search(dataset_pattern, line)
            if dataset_match:
                current_dataset = dataset_match.group(1)
                if results['dataset'] is None:
                    results['dataset'] = current_dataset
            
            # 提取Missing Rate
            mr_match = re.search(mr_pattern, line)
            if mr_match:
                current_mr = float(mr_match.group(1))
            
            # 提取论文指标
            if current_dataset and current_mr is not None:
                key = (current_dataset, current_mr)
                if key not in results['paper_metrics']:
                    results['paper_metrics'][key] = {}
                
                for metric_name, pattern in metric_patterns.items():
                    match = re.search(pattern, line)
                    if match:
                        results['paper_metrics'][key][metric_name] = float(match.group(1))
            
            # 提取其他指标（辅助调参用）
            train_loss_match = re.search(r'train_loss=([\d.]+)', line)
            if train_loss_match:
                results['other_metrics']['train_loss'].append(float(train_loss_match.group(1)))
            
            val_loss_match = re.search(r'val_loss=([\d.]+)', line)
            if val_loss_match:
                results['other_metrics']['val_loss'].append(float(val_loss_match.group(1)))
            
            lr_match = re.search(r'lr=([\d.e-]+)', line)
            if lr_match:
                results['other_metrics']['learning_rate'].append(float(lr_match.group(1)))
    
    return results

# 使用示例
if __name__ == '__main__':
    results = extract_results_from_log(
        'logs/exp_001.log',
        metric_patterns={
            'ACC': r'ACC=([\d.]+)',
            'F1': r'F1=([\d.]+)',
            'Precision': r'Precision=([\d.]+)',
            'Recall': r'Recall=([\d.]+)'
        }
    )
    print(f"提取完成：{len(results['paper_metrics'])} 条论文指标记录")
```



```bash
# 查找最新的实验日志
find logs/ -name "*.log" -type f -printf '%T@ %p\n' | sort -n | tail -1

# 或使用用户指定的日志
LOG_FILE="logs/exp_20260509_143022.log"
```

### 2. 创建实验记录表格

<thinking>
用户要求的表头结构很复杂，是三级表头：
- 第一级：数据集
- 第二级：missing_rate（0.1-0.7）
- 第三级：指标（ACC, F1等）
- 最后：平均值

我需要设计一个CSV结构来表示这个复杂表头。
</thinking>

**CSV表格结构**：`plan/experiment_results.csv`

```csv
实验名称,数据集,MR=0.1_ACC,MR=0.1_F1,MR=0.2_ACC,MR=0.2_F1,MR=0.3_ACC,MR=0.3_F1,MR=0.4_ACC,MR=0.4_F1,MR=0.5_ACC,MR=0.5_F1,MR=0.6_ACC,MR=0.6_F1,MR=0.7_ACC,MR=0.7_F1,AVG_ACC,AVG_F1,参数配置
baseline,IEMOCAP,0.85,0.83,0.82,0.80,0.79,0.77,0.76,0.74,0.73,0.71,0.70,0.68,0.67,0.65,0.76,0.74,lr=1e-4;bs=32;ep=100
exp_001,IEMOCAP,0.87,0.85,0.84,0.82,0.81,0.79,0.78,0.76,0.75,0.73,0.72,0.70,0.69,0.67,0.78,0.76,lr=1e-4;bs=32;ep=100;inn=T
```

**说明**：
- MR = Missing Rate（缺失率）
- 参数配置使用简记：lr=学习率, bs=批次大小, ep=轮数, inn=创新模块启用

### 3. 解析实验日志

```python
# parse_results.py
import re
import csv
from pathlib import Path

def parse_experiment_log(log_file):
    """解析实验日志，提取结果"""
    results = {
        'exp_name': Path(log_file).stem,
        'dataset': None,
        'metrics': {}  # {missing_rate: {metric: value}}
    }
    
    with open(log_file, 'r') as f:
        for line in f:
            # 提取数据集
            if 'Dataset:' in line:
                results['dataset'] = line.split(':')[1].strip()
            
            # 提取指标（示例格式：MR=0.3 ACC=0.81 F1=0.79）
            match = re.search(r'MR=([\d.]+)\s+ACC=([\d.]+)\s+F1=([\d.]+)', line)
            if match:
                mr = float(match.group(1))
                acc = float(match.group(2))
                f1 = float(match.group(3))
                results['metrics'][mr] = {'ACC': acc, 'F1': f1}
    
    return results

def calculate_averages(metrics):
    """计算平均值"""
    avg_metrics = {}
    for metric_name in ['ACC', 'F1']:
        values = [m[metric_name] for m in metrics.values()]
        avg_metrics[metric_name] = sum(values) / len(values)
    return avg_metrics

def format_params(params_dict):
    """格式化参数为简记"""
    # 参数简记映射
    abbr_map = {
        'learning_rate': 'lr',
        'batch_size': 'bs',
        'epochs': 'ep',
        'use_innovation': 'inn',
        'dropout': 'dp',
        'weight_decay': 'wd'
    }
    
    parts = []
    for key, value in params_dict.items():
        abbr = abbr_map.get(key, key[:3])
        if isinstance(value, bool):
            value = 'T' if value else 'F'
        parts.append(f"{abbr}={value}")
    
    return ';'.join(parts)
```

### 3. 记录到CSV表格

```python
def append_to_csv(results, params, csv_file='plan/experiment_results.csv'):
    """追加实验结果到CSV"""
    import csv
    from pathlib import Path
    
    # 如果文件不存在，创建表头
    if not Path(csv_file).exists():
        with open(csv_file, 'w', newline='') as f:
            writer = csv.writer(f)
            # 表头
            header = ['实验名称', '数据集']
            # Missing Rate 0.1-0.7
            for mr in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]:
                header.extend([f'MR={mr}_ACC', f'MR={mr}_F1'])
            header.extend(['AVG_ACC', 'AVG_F1', '参数配置'])
            writer.writerow(header)
    
    # 准备数据行
    row = [results['exp_name'], results['dataset']]
    
    # 添加各missing_rate的指标
    for mr in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]:
        if mr in results['metrics']:
            row.append(results['metrics'][mr]['ACC'])
            row.append(results['metrics'][mr]['F1'])
        else:
            row.extend(['', ''])  # 缺失数据
    
    # 添加平均值
    avg = calculate_averages(results['metrics'])
    row.extend([avg['ACC'], avg['F1']])
    
    # 添加参数配置
    row.append(format_params(params))
    
    # 写入CSV
    with open(csv_file, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(row)
    
    print(f"✓ 结果已记录到 {csv_file}")
```

### 4. 参数简记说明

生成 `plan/param_abbreviations.md`：

```markdown
# 参数简记说明

## 简记映射
- lr = learning_rate (学习率)
- bs = batch_size (批次大小)
- ep = epochs (训练轮数)
- inn = use_innovation (是否启用创新模块)
- dp = dropout (dropout率)
- wd = weight_decay (权重衰减)
- opt = optimizer (优化器类型)
- sch = scheduler (学习率调度器)

## 布尔值表示
- T = True (启用)
- F = False (不启用)

## 示例
`lr=1e-4;bs=32;ep=100;inn=T;dp=0.3`
表示：学习率1e-4，批次32，训练100轮，启用创新模块，dropout=0.3
```

## 输出文件

- `plan/experiment_results.csv` - 实验结果表格
- `plan/param_abbreviations.md` - 参数简记说明
- `plan/result-analysis.md` - 分析报告

## 验证标准

- ✓ 成功解析实验日志
- ✓ 记录到CSV表格（含复杂表头）
- ✓ 计算了平均值
- ✓ 参数使用简记格式
- ✓ 生成了参数简记说明

### 3. 对比baseline

```python
def compare_with_baseline(new_results, baseline_results):
    """对比分析"""
    comparison = {}
    
    # 最终性能
    new_acc = new_results['accuracy'][-1]
    base_acc = baseline_results['accuracy'][-1]
    comparison['accuracy_delta'] = new_acc - base_acc
    comparison['accuracy_improvement'] = (new_acc - base_acc) / base_acc * 100
    
    # 收敛速度
    new_converge = find_convergence_epoch(new_results)
    base_converge = find_convergence_epoch(baseline_results)
    comparison['convergence_speedup'] = base_converge - new_converge
    
    return comparison
```

### 4. 生成对比图表

```python
import matplotlib.pyplot as plt

def plot_comparison(new_results, baseline_results):
    """绘制对比图"""
    plt.figure(figsize=(12, 4))
    
    # 损失曲线
    plt.subplot(1, 2, 1)
    plt.plot(new_results['epochs'], new_results['train_loss'], label='New Model')
    plt.plot(baseline_results['epochs'], baseline_results['train_loss'], label='Baseline')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    plt.title('Training Loss')
    
    # 准确率曲线
    plt.subplot(1, 2, 2)
    plt.plot(new_results['epochs'], new_results['accuracy'], label='New Model')
    plt.plot(baseline_results['epochs'], baseline_results['accuracy'], label='Baseline')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend()
    plt.title('Accuracy')
    
    plt.tight_layout()
    plt.savefig('plan/results_comparison.png')
```

## 输出文件

生成 `plan/result-analysis.md`：

```markdown
# 实验结果分析

## 数据来源
- 新模型日志：[路径]
- Baseline日志：[路径]
- 训练轮数：[轮数]

## 性能对比

| 指标 | Baseline | 新模型 | 变化 |
|------|---------|--------|------|
| 最终准确率 | 85.2% | 87.5% | +2.3% |
| 最终损失 | 0.45 | 0.38 | -15.6% |
| 收敛轮数 | 80 | 65 | -15轮 |

## 训练曲线

![对比图](results_comparison.png)

## 关键发现

### 优势
1. 准确率提升2.3%，符合预期
2. 收敛速度加快，提前15轮达到最优
3. 训练过程稳定，无异常波动

### 问题
1. 训练时间增加约20%
2. 内存占用增加300MB

## 结论
- [ ] 效果显著，建议采用
- [ ] 效果一般，需要调参
- [ ] 效果不佳，建议放弃
```

## 验证标准

- ✓ 成功解析了实验数据
- ✓ 与baseline进行了对比
- ✓ 生成了可视化图表
- ✓ 给出了明确的结论
