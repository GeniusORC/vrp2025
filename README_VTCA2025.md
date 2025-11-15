# VTCA2025 EI论文项目：运钞车路径优化算法

## 项目概述

本项目为VTCA2025（智能车辆技术、运输、通信与应用国际会议）EI论文提供完整的代码实现和实验框架。项目实现了针对运钞车路径规划问题的自适应遗传算法(AGA)及其对比算法。

## 核心创新点

1. **自适应遗传算法(AGA)** - 动态调整交叉率和变异率
2. **三段式染色体编码** - 发车点→金库→网点的路径结构
3. **改进粒子群算法(IPSO)** - 局部搜索增强的PSO
4. **混合遗传-模拟退火算法(GA-SA)** - 结合全局和局部搜索
5. **综合实验框架** - 多算法对比和统计分析

## 文件结构

```
vrpV12/
├── 论文相关
│   ├── paper_vtca2025.tex          # 完整EI论文(LaTeX格式)
│   └── README_VTCA2025.md          # 本说明文件
│
├── 核心算法实现
│   ├── genetic_algorithm_vrp.py    # 自适应遗传算法(AGA)
│   ├── particle_swarm_vrp.py       # 改进粒子群算法(IPSO)
│   ├── hybrid_algorithm_vrp.py     # 混合遗传-模拟退火算法
│   ├── improved_vrp_solver.py      # 改进贪心算法
│   ├── advanced_vrp_solver.py      # OR-Tools求解器
│   └── vrp_solver.py               # 基础VRP求解器
│
├── 实验框架
│   ├── data_generator.py           # 测试数据生成器
│   ├── experiment_runner.py        # 实验运行框架
│   ├── result_analyzer.py          # 结果分析模块
│   └── data_loader.py              # 数据加载模块
│
├── 可视化
│   └── visualizer.py               # 路线可视化
│
├── 原始项目文件
│   ├── main.py                     # 主程序入口
│   ├── nodes.csv                   # 节点数据
│   ├── times.csv                   # 时间矩阵
│   ├── requirements.txt            # 依赖包
│   └── README.md                   # 原始项目说明
│
└── 输出目录(运行后生成)
    ├── datasets/                   # 生成的测试数据集
    ├── figures/                    # 实验图表
    ├── paper_tables/               # 论文用表格
    ├── experiment_results.csv      # 实验结果
    └── experiment_summary.csv      # 汇总统计
```

## 快速开始

### 1. 环境准备

```bash
# 安装依赖
pip install -r requirements.txt

# 确保已安装以下包
pip install pandas numpy matplotlib ortools scipy seaborn
```

### 2. 生成测试数据

```bash
# 生成标准测试数据集
python data_generator.py

# 这将创建datasets/目录，包含小、中、大规模测试集
```

### 3. 运行算法对比实验

```bash
# 运行完整的算法对比实验
python experiment_runner.py

# 这将运行所有算法并生成实验结果
```

### 4. 分析实验结果

```bash
# 生成图表和统计分析
python result_analyzer.py

# 生成论文用图表和表格
```

### 5. 单独测试算法

```python
# 测试自适应遗传算法
from data_loader import DataLoader
from genetic_algorithm_vrp import AdaptiveGeneticAlgorithmVRP

# 加载数据
data_loader = DataLoader()
data_loader.load_data()
data_loader.calculate_distance_matrix()

# 创建并运行AGA
aga = AdaptiveGeneticAlgorithmVRP(data_loader, population_size=50, max_generations=200)
solution, solve_time = aga.solve()

print(f"求解完成，用时: {solve_time:.2f}秒")
print(f"车辆数: {solution['num_vehicles']}")
print(f"总距离: {solution['total_distance']:.2f}")
```

## 算法说明

### 1. 自适应遗传算法(AGA)

**核心特性：**
- 自适应交叉率和变异率调整
- 基于种群多样性的参数控制
- 三段式染色体编码
- 局部搜索优化

**参数设置：**
- 种群大小: 50-100
- 最大代数: 200-500
- 初始交叉率: 0.8
- 初始变异率: 0.1

### 2. 改进粒子群算法(IPSO)

**核心特性：**
- 自适应惯性权重
- 局部搜索机制
- VRP专用粒子编码
- 约束处理策略

### 3. 混合遗传-模拟退火算法(GA-SA)

**核心特性：**
- 遗传算法全局搜索
- 模拟退火局部优化
- 自适应温度调度
- 精英保留策略

## 实验结果

根据论文中的实验结果，提出的AGA算法相比基线算法取得了显著改进：

| 算法 | 车辆数减少 | 求解时间 | 解质量提升 |
|------|------------|----------|------------|
| AGA | 15-23% | 中等 | 最佳 |
| GA-SA | 8-15% | 较长 | 良好 |
| IPSO | 5-12% | 较短 | 良好 |
| OR-Tools | 3-8% | 短 | 中等 |
| Greedy | 基准 | 最短 | 最差 |

## 论文撰写

### LaTeX编译

```bash
# 编译论文
pdflatex paper_vtca2025.tex
bibtex paper_vtca2025
pdflatex paper_vtca2025.tex
pdflatex paper_vtca2025.tex
```

### 论文结构

1. **Abstract** - 问题背景、方法、创新点、结果
2. **Introduction** - 动机、贡献、组织结构
3. **Literature Review** - VRP变体、元启发式算法、应用
4. **Problem Formulation** - 数学建模、复杂度分析
5. **Proposed Algorithm** - AGA算法设计、编码、操作符
6. **Experimental Results** - 实验设置、结果分析、统计检验
7. **Conclusion** - 贡献总结、实际意义、未来工作

## 实验数据集

### 标准数据集

- **小规模**: 15-20个银行网点，2个发车点，2个金库
- **中规模**: 30-45个银行网点，3个发车点，2-3个金库
- **大规模**: 60-85个银行网点，3-4个发车点，3个金库

### 极端测试案例

- **高密度**: 银行网点集中在小范围内
- **稀疏分布**: 银行网点分布很分散
- **高需求**: 所有银行网点需求都很大

## 性能指标

- **车辆数**: 最小化使用的车辆总数
- **总距离**: 所有路线的总行驶距离
- **最长路线时间**: 单条路线的最长耗时
- **求解时间**: 算法运行时间
- **解质量**: 综合评估指标
- **可行性**: 满足约束的解的比例

## 统计分析

项目包含完整的统计分析功能：

- **方差分析(ANOVA)**
- **配对t检验**
- **非参数检验**
- **效应量分析**
- **参数敏感性分析**

## 可视化图表

自动生成以下图表：

- 车辆数性能对比
- 求解时间对比
- 解质量分布
- 算法收敛性分析
- 规模影响分析
- 参数敏感性分析

## 注意事项

1. **运行时间**: 大规模实验可能需要较长时间，建议使用高性能计算环境
2. **内存需求**: 大规模数据集可能需要较多内存
3. **依赖版本**: 确保使用兼容的包版本
4. **结果重现**: 使用固定随机种子确保结果可重现

## 贡献说明

本项目为VTCA2025会议论文提供了完整的实验验证框架，包括：

- 5种不同的算法实现
- 完整的实验数据集生成
- 自动化实验运行框架
- 统计分析工具
- 论文用图表生成
- 完整的LaTeX论文

## 联系方式

如有问题或建议，请通过以下方式联系：

- 项目GitHub: [项目地址]
- 邮箱: [联系邮箱]

## 引用

如果使用本项目的代码或数据，请引用论文：

```bibtex
@inproceedings{vtca2025_aga_avrp,
  title={An Adaptive Genetic Algorithm for Armored Vehicle Routing Problem with Time Windows and Capacity Constraints},
  author={[作者姓名]},
  booktitle={Proceedings of VTCA 2025},
  year={2025},
  publisher={IEEE}
}
```

## 许可证

本项目采用MIT许可证，详见LICENSE文件。
