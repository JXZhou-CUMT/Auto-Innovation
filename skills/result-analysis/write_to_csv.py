"""
write_to_csv.py - 将实验结果写入CSV文件
"""
import csv
from pathlib import Path
from typing import Dict, List, Any

def write_paper_metrics_to_csv(
    results: Dict[str, Any],
    datasets: List[str],
    missing_rates: List[float],
    metrics: List[str],
    csv_file: str = 'plan/paper_metrics.csv',
    method_name: str = None
):
    """
    将论文指标写入CSV（按数据集和missing rate组织）

    CSV结构示例：
    Method,Dataset,MR=0.1_ACC,MR=0.1_F1,MR=0.2_ACC,MR=0.2_F1,...,AVG_ACC,AVG_F1
    """
    # 创建表头
    header = ['Method', 'Dataset']
    for mr in missing_rates:
        for metric in metrics:
            header.append(f'MR={mr}_{metric}')
    # 添加平均值列
    for metric in metrics:
        header.append(f'AVG_{metric}')

    # 如果文件不存在，创建并写入表头
    file_exists = Path(csv_file).exists()
    if not file_exists:
        Path(csv_file).parent.mkdir(parents=True, exist_ok=True)
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(header)

    # 按数据集组织数据
    for dataset in datasets:
        row = [method_name or results['exp_name'], dataset]

        # 收集该数据集下所有missing rate的指标
        metric_values = {m: [] for m in metrics}

        for mr in missing_rates:
            key = (dataset, mr)
            if key in results['paper_metrics']:
                for metric in metrics:
                    value = results['paper_metrics'][key].get(metric, '')
                    row.append(value)
                    if value != '':
                        metric_values[metric].append(value)
            else:
                # 缺失数据
                row.extend([''] * len(metrics))

        # 计算并添加平均值
        for metric in metrics:
            if metric_values[metric]:
                avg = sum(metric_values[metric]) / len(metric_values[metric])
                row.append(f'{avg:.2f}')
            else:
                row.append('')

        # 写入数据行
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

    print(f"✓ 论文指标已记录到 {csv_file}")

def write_other_metrics_to_csv(
    results: Dict[str, Any],
    csv_file: str = 'plan/other_metrics.csv'
):
    """
    将其他指标（辅助调参用）写入CSV

    CSV结构：
    Epoch,Train_Loss,Val_Loss,Learning_Rate,...
    """
    other_metrics = results['other_metrics']

    # 确定最大长度（以epoch数为准）
    max_len = max(len(v) for v in other_metrics.values() if isinstance(v, list))

    # 创建表头
    header = ['Epoch'] + list(other_metrics.keys())

    # 写入CSV
    Path(csv_file).parent.mkdir(parents=True, exist_ok=True)
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(header)

        for i in range(max_len):
            row = [i + 1]  # Epoch从1开始
            for metric_name, values in other_metrics.items():
                if isinstance(values, list) and i < len(values):
                    row.append(values[i])
                else:
                    row.append('')
            writer.writerow(row)

    print(f"✓ 其他指标已记录到 {csv_file}")

if __name__ == '__main__':
    # 使用示例
    from extract_log import extract_results_from_log

    # 提取结果
    results = extract_results_from_log('logs/exp_001.log')

    # 写入论文指标
    write_paper_metrics_to_csv(
        results,
        datasets=['IEMOCAP', 'CMU-MOSI'],
        missing_rates=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
        metrics=['ACC', 'F1'],
        method_name='ASOTA'
    )

    # 写入其他指标
    write_other_metrics_to_csv(results)
