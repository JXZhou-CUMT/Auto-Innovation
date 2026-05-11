---
name: migration-verification
description: 验证迁移后模型的完整性和正确性。只进行理论验证和代码检查，不运行模型训练。
---

# 迁移验证

验证迁移后的模型，确保没有引入问题。

<CRITICAL>
只进行理论验证、代码检查、语法检查。
不运行模型训练，不执行train.py。
</CRITICAL>

## 验证维度

### 1. 代码完整性（静态检查）
- 语法检查
- 导入检查
- 依赖完整性

### 2. 理论正确性（推演验证）
- 维度匹配推演
- 梯度流推演
- 参数初始化检查

### 3. 训练脚本检查
- 脚本语法正确
- 参数配置合理
- 可选启用机制正确

## 验证步骤

### 1. 静态检查

```bash
# 语法检查
python -m py_compile baseline/*.py

# 导入检查
python -c "from baseline.model import BaselineModel; print('✓ 导入成功')"

# 依赖检查
pip check
```

### 2. 功能测试

```python
# test_migration.py
import torch
from baseline.model import BaselineModel

def test_forward():
    """测试前向传播"""
    model = BaselineModel(use_attention=True)
    x = torch.randn(2, 3, 224, 224)
    
    try:
        out = model(x)
        assert out.shape == (2, 1000), f"输出形状错误: {out.shape}"
        print("✓ 前向传播正常")
        return True
    except Exception as e:
        print(f"✗ 前向传播失败: {e}")
        return False

def test_backward():
    """测试反向传播"""
    model = BaselineModel(use_attention=True)
    x = torch.randn(2, 3, 224, 224)
    
    try:
        out = model(x)
        loss = out.sum()
        loss.backward()
        
        # 检查梯度
        has_grad = all(p.grad is not None for p in model.parameters())
        assert has_grad, "部分参数没有梯度"
        print("✓ 反向传播正常")
        return True
    except Exception as e:
        print(f"✗ 反向传播失败: {e}")
        return False

def test_compatibility():
    """测试向后兼容性"""
    model_old = BaselineModel(use_attention=False)
    model_new = BaselineModel(use_attention=True)
    x = torch.randn(2, 3, 224, 224)
    
    try:
        out_old = model_old(x)
        out_new = model_new(x)
        
        assert out_old.shape == out_new.shape, "输出形状不一致"
        print("✓ 向后兼容性正常")
        return True
    except Exception as e:
        print(f"✗ 兼容性测试失败: {e}")
        return False

if __name__ == "__main__":
    results = {
        "前向传播": test_forward(),
        "反向传播": test_backward(),
        "向后兼容": test_compatibility()
    }
    
    print("\n验证结果:")
    for name, passed in results.items():
        status = "✓" if passed else "✗"
        print(f"{status} {name}")
    
    if all(results.values()):
        print("\n✓ 所有验证通过")
    else:
        print("\n✗ 部分验证失败")
```

### 3. 性能测试

```python
# benchmark.py
import torch
import time
from baseline.model import BaselineModel

def benchmark_speed():
    """测试推理速度"""
    model = BaselineModel(use_attention=True).eval()
    x = torch.randn(1, 3, 224, 224)
    
    # 预热
    for _ in range(10):
        _ = model(x)
    
    # 测试
    times = []
    for _ in range(100):
        start = time.time()
        with torch.no_grad():
            _ = model(x)
        times.append(time.time() - start)
    
    avg_time = sum(times) / len(times)
    print(f"平均推理时间: {avg_time*1000:.2f}ms")
    return avg_time

def benchmark_memory():
    """测试内存占用"""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    mem_before = process.memory_info().rss / 1024 / 1024  # MB
    
    model = BaselineModel(use_attention=True)
    x = torch.randn(8, 3, 224, 224)
    _ = model(x)
    
    mem_after = process.memory_info().rss / 1024 / 1024  # MB
    mem_used = mem_after - mem_before
    
    print(f"内存占用: {mem_used:.2f}MB")
    return mem_used
```

## 输出文件

生成 `plan/verification-report.md`：

```markdown
# 迁移验证报告

## 验证时间
[时间]

## 静态检查
- 语法检查: ✓/✗
- 导入检查: ✓/✗
- 依赖检查: ✓/✗

## 功能测试
- 前向传播: ✓/✗
- 反向传播: ✓/✗
- 向后兼容: ✓/✗

## 性能基准
- 推理速度: [X]ms
- 内存占用: [X]MB
- 与baseline对比: [+/-X%]

## 问题清单
1. [问题1]: [描述]
2. [问题2]: [描述]

## 结论
- [ ] 通过验证，可以进入训练阶段
- [ ] 部分问题，需要修复
- [ ] 严重问题，需要回滚
```

## 验证标准

- ✓ 所有功能测试通过
- ✓ 性能下降 < 20%
- ✓ 无严重错误或警告
- ✓ 生成了完整的验证报告
