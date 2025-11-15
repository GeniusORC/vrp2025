# VTCA2025项目使用指南

## 🚀 快速开始

### 1. 环境准备

```bash
# 安装Python依赖
pip install -r requirements.txt

# 检查LaTeX安装（用于编译论文）
pdflatex --version
```

### 2. 快速测试

```bash
# 运行快速测试，验证所有组件是否正常
python quick_test.py
```

### 3. 运行演示

```bash
# 运行完整演示，展示所有算法对比
python run_demo.py
```

### 4. 编译论文

```bash
# 自动编译LaTeX论文为PDF
python compile_paper.py
```

## 📊 详细使用说明

### 算法测试

#### 单个算法测试

```python
from data_loader import DataLoader
from genetic_algorithm_vrp import AdaptiveGeneticAlgorithmVRP

# 加载数据
data_loader = DataLoader()
data_loader.load_data()
data_loader.calculate_distance_matrix()

# 运行自适应遗传算法
aga = AdaptiveGeneticAlgorithmVRP(data_loader, population_size=50, max_generations=200)
solution, solve_time = aga.solve()

print(f"车辆数: {solution['num_vehicles']}")
print(f"求解时间: {solve_time:.2f}秒")
```

#### 算法对比测试

```python
from experiment_runner import ExperimentRunner

# 创建实验运行器
runner = ExperimentRunner()

# 加载数据集
runner.load_datasets()

# 运行所有算法对比实验
runner.run_all_experiments(num_runs=3)
```

### 数据生成

#### 生成标准测试集

```python
from data_generator import VRPDataGenerator

generator = VRPDataGenerator()

# 生成所有标准数据集
generator.generate_all_datasets()

# 生成极端测试案例
generator.generate_extreme_datasets()
```

#### 生成自定义数据集

```python
# 生成指定规模的数据集
nodes_df, times_data = generator.generate_dataset(
    total_nodes=30,      # 总节点数
    dataset_name="test", # 数据集名称
    seed=42             # 随机种子
)
```

### 结果分析

#### 生成性能对比图表

```python
from result_analyzer import ResultAnalyzer

analyzer = ResultAnalyzer()
analyzer.load_results()
analyzer.plot_performance_comparison()
```

#### 统计分析

```python
# 执行完整的统计分析
analyzer.run_full_analysis()

# 这将生成：
# - figures/ 目录下的所有图表
# - paper_tables/ 目录下的论文表格
# - 统计检验结果
```

### 论文相关

#### 编译论文

```bash
# 方法1：使用编译脚本
python compile_paper.py

# 方法2：手动编译
pdflatex paper_vtca2025.tex
bibtex paper_vtca2025
pdflatex paper_vtca2025.tex
pdflatex paper_vtca2025.tex
```

#### 论文结构

```
paper_vtca2025.tex
├── Abstract (摘要)
├── Introduction (引言)
├── Literature Review (文献综述)
├── Problem Formulation (问题建模)
├── Proposed Algorithm (算法设计)
├── Experimental Results (实验结果)
└── Conclusion (结论)
```

## 🔧 高级功能

### 参数调优

#### 遗传算法参数

```python
aga = AdaptiveGeneticAlgorithmVRP(
    data_loader=data_loader,
    population_size=100,    # 种群大小
    max_generations=500,    # 最大代数
    # 其他参数会自动调整
)
```

#### 粒子群算法参数

```python
ipso = ImprovedParticleSwarmVRP(
    data_loader=data_loader,
    swarm_size=50,          # 粒子群大小
    max_iterations=300,     # 最大迭代次数
)
```

### 自定义实验

#### 创建自定义实验

```python
from experiment_runner import ExperimentRunner

runner = ExperimentRunner()

# 只运行特定算法
runner.algorithms = {
    'AGA': AdaptiveGeneticAlgorithmVRP,
    'IPSO': ImprovedParticleSwarmVRP
}

# 运行实验
runner.run_all_experiments(num_runs=5)
```

#### 参数敏感性分析

```python
# 运行参数敏感性分析
runner.run_parameter_sensitivity_analysis()
```

### 可视化定制

#### 自定义图表

```python
from result_analyzer import ResultAnalyzer

analyzer = ResultAnalyzer()
analyzer.load_results()

# 生成特定图表
analyzer._plot_vehicle_comparison()
analyzer._plot_solve_time_comparison()
analyzer._plot_convergence_analysis()
```

#### 路线可视化

```python
from visualizer import RouteVisualizer

visualizer = RouteVisualizer(data_loader)
visualizer.visualize_routes(solution)
```

## 📁 文件说明

### 核心算法文件

| 文件 | 描述 | 主要类 |
|------|------|--------|
| `genetic_algorithm_vrp.py` | 自适应遗传算法 | `AdaptiveGeneticAlgorithmVRP` |
| `particle_swarm_vrp.py` | 改进粒子群算法 | `ImprovedParticleSwarmVRP` |
| `hybrid_algorithm_vrp.py` | 混合遗传-模拟退火 | `HybridGASAVRP` |
| `improved_vrp_solver.py` | 改进贪心算法 | `ImprovedVRPSolver` |
| `advanced_vrp_solver.py` | OR-Tools求解器 | `AdvancedVRPSolver` |

### 实验框架文件

| 文件 | 描述 | 主要类 |
|------|------|--------|
| `data_generator.py` | 测试数据生成器 | `VRPDataGenerator` |
| `experiment_runner.py` | 实验运行框架 | `ExperimentRunner` |
| `result_analyzer.py` | 结果分析模块 | `ResultAnalyzer` |
| `data_loader.py` | 数据加载模块 | `DataLoader` |

### 工具脚本

| 文件 | 描述 | 用途 |
|------|------|------|
| `quick_test.py` | 快速测试脚本 | 验证项目组件 |
| `run_demo.py` | 演示脚本 | 展示算法对比 |
| `compile_paper.py` | 论文编译脚本 | 自动编译LaTeX |

## 🐛 常见问题

### Q1: 导入模块失败

**问题**: `ModuleNotFoundError: No module named 'xxx'`

**解决方案**:
```bash
# 确保在项目根目录运行
cd /path/to/vrpV12

# 检查Python路径
python -c "import sys; print(sys.path)"

# 安装缺失的依赖
pip install -r requirements.txt
```

### Q2: LaTeX编译失败

**问题**: `pdflatex: command not found`

**解决方案**:
- Windows: 安装 MiKTeX 或 TeX Live
- macOS: 安装 MacTeX
- Linux: `sudo apt-get install texlive-full`

### Q3: 内存不足

**问题**: 大规模数据集运行时内存不足

**解决方案**:
```python
# 减少算法参数
aga = AdaptiveGeneticAlgorithmVRP(
    data_loader, 
    population_size=30,  # 减少种群大小
    max_generations=100  # 减少最大代数
)
```

### Q4: 求解时间过长

**问题**: 算法运行时间过长

**解决方案**:
```python
# 使用较小的参数
aga = AdaptiveGeneticAlgorithmVRP(
    data_loader,
    population_size=20,
    max_generations=50
)
```

### Q5: 结果可视化失败

**问题**: 图表生成失败

**解决方案**:
```bash
# 安装matplotlib后端
pip install matplotlib
pip install seaborn

# 检查显示环境
python -c "import matplotlib; print(matplotlib.get_backend())"
```

## 📞 技术支持

如果遇到问题，请：

1. 首先运行 `python quick_test.py` 进行诊断
2. 查看错误日志和堆栈跟踪
3. 检查依赖包版本是否兼容
4. 参考本指南的常见问题部分

## 🎯 最佳实践

### 1. 实验设计

- 使用固定随机种子确保结果可重现
- 多次运行取平均值提高结果可靠性
- 从小规模数据集开始测试

### 2. 参数调优

- 先使用默认参数测试
- 根据问题规模调整参数
- 记录参数设置便于复现

### 3. 结果分析

- 使用多种评估指标
- 进行统计显著性检验
- 可视化结果便于理解

### 4. 论文撰写

- 定期编译检查格式
- 备份重要版本
- 检查参考文献格式
