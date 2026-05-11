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

if __name__ == '__main__':
    # 使用示例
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
