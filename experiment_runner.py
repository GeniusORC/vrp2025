import os
import sys
import time
import json
import pandas as pd
from typing import Dict, List, Any
import numpy as np

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoader
from improved_vrp_solver import ImprovedVRPSolver
from advanced_vrp_solver import AdvancedVRPSolver
from genetic_algorithm_vrp import AdaptiveGeneticAlgorithmVRP
from particle_swarm_vrp import ImprovedParticleSwarmVRP
from hybrid_algorithm_vrp import HybridGASAVRP

class ExperimentRunner:
    """
    实验运行框架
    
    功能：
    1. 自动运行多种算法对比实验
    2. 收集性能指标数据
    3. 生成实验结果报告
    4. 统计分析
    """
    
    def __init__(self):
        self.algorithms = {
            'Greedy': ImprovedVRPSolver,
            'OR-Tools': AdvancedVRPSolver,
            'AGA': AdaptiveGeneticAlgorithmVRP,
            'IPSO': ImprovedParticleSwarmVRP,
            'GA-SA': HybridGASAVRP
        }
        
        self.results = []
        self.datasets = []
        
    def load_datasets(self, datasets_dir: str = "datasets"):
        """加载所有测试数据集"""
        if not os.path.exists(datasets_dir):
            print(f"数据集目录不存在: {datasets_dir}")
            return
        
        dataset_dirs = [d for d in os.listdir(datasets_dir) if os.path.isdir(os.path.join(datasets_dir, d))]
        
        for dataset_name in sorted(dataset_dirs):
            dataset_path = os.path.join(datasets_dir, dataset_name)
            nodes_file = os.path.join(dataset_path, "nodes.csv")
            times_file = os.path.join(dataset_path, "times.csv")
            
            if os.path.exists(nodes_file) and os.path.exists(times_file):
                self.datasets.append({
                    'name': dataset_name,
                    'path': dataset_path,
                    'nodes_file': nodes_file,
                    'times_file': times_file
                })
                print(f"加载数据集: {dataset_name}")
        
        print(f"共加载 {len(self.datasets)} 个数据集")
    
    def run_single_experiment(self, dataset_info: Dict, algorithm_name: str, 
                            algorithm_class, run_id: int = 0) -> Dict[str, Any]:
        """运行单个实验"""
        print(f"\n运行实验: {dataset_info['name']} - {algorithm_name} (运行 {run_id+1})")
        
        try:
            # 加载数据
            data_loader = DataLoader()
            data_loader.nodes_df = pd.read_csv(dataset_info['nodes_file'])
            data_loader.times_df = pd.read_csv(dataset_info['times_file'])
            data_loader.calculate_distance_matrix()
            
            # 创建算法实例
            if algorithm_name in ['AGA', 'IPSO', 'GA-SA']:
                # 元启发式算法
                if algorithm_name == 'AGA':
                    solver = algorithm_class(data_loader, population_size=50, max_generations=200)
                elif algorithm_name == 'IPSO':
                    solver = algorithm_class(data_loader, swarm_size=30, max_iterations=150)
                else:  # GA-SA
                    solver = algorithm_class(data_loader, population_size=40, max_generations=180)
            else:
                # 传统算法
                solver = algorithm_class(data_loader)
            
            # 记录开始时间
            start_time = time.time()
            
            # 求解
            if algorithm_name in ['AGA', 'IPSO', 'GA-SA']:
                solution, solve_time = solver.solve()
            else:
                solution = solver.solve_vrp()
                solve_time = time.time() - start_time
            
            # 计算性能指标
            metrics = self._calculate_metrics(solution, data_loader, solve_time)
            
            # 记录结果
            result = {
                'dataset': dataset_info['name'],
                'algorithm': algorithm_name,
                'run_id': run_id,
                'solve_time': solve_time,
                'num_vehicles': metrics['num_vehicles'],
                'total_distance': metrics['total_distance'],
                'max_route_time': metrics['max_route_time'],
                'avg_route_time': metrics['avg_route_time'],
                'total_demand': metrics['total_demand'],
                'capacity_utilization': metrics['capacity_utilization'],
                'is_feasible': metrics['is_feasible'],
                'solution_quality': metrics['solution_quality']
            }
            
            print(f"  车辆数: {metrics['num_vehicles']}")
            print(f"  总距离: {metrics['total_distance']:.2f}")
            print(f"  最长路线时间: {metrics['max_route_time']:.2f}")
            print(f"  求解时间: {solve_time:.2f}秒")
            print(f"  解质量: {metrics['solution_quality']:.2f}")
            
            return result
            
        except Exception as e:
            print(f"  实验失败: {str(e)}")
            return {
                'dataset': dataset_info['name'],
                'algorithm': algorithm_name,
                'run_id': run_id,
                'solve_time': -1,
                'num_vehicles': -1,
                'total_distance': -1,
                'max_route_time': -1,
                'avg_route_time': -1,
                'total_demand': -1,
                'capacity_utilization': -1,
                'is_feasible': False,
                'solution_quality': -1,
                'error': str(e)
            }
    
    def _calculate_metrics(self, solution: Dict, data_loader: DataLoader, solve_time: float) -> Dict[str, Any]:
        """计算性能指标"""
        if not solution or not solution.get('routes'):
            return {
                'num_vehicles': -1,
                'total_distance': -1,
                'max_route_time': -1,
                'avg_route_time': -1,
                'total_demand': -1,
                'capacity_utilization': -1,
                'is_feasible': False,
                'solution_quality': -1
            }
        
        routes = solution['routes']
        num_vehicles = len(routes)
        total_distance = solution.get('total_distance', 0)
        max_route_time = solution.get('max_route_time', 0)
        
        # 计算平均路线时间
        route_times = []
        total_demand = 0
        
        for route in routes:
            route_time = 0
            route_demand = 0
            
            for i in range(len(route) - 1):
                route_time += data_loader.distance_matrix[route[i]][route[i+1]]
                if data_loader.node_types[route[i+1]] == '银行网点':
                    route_time += 6  # 交接时间
                    route_demand += abs(data_loader.node_demands[route[i+1]])
            
            route_times.append(route_time)
            total_demand += route_demand
        
        avg_route_time = np.mean(route_times) if route_times else 0
        
        # 计算容量利用率
        max_capacity = 27
        capacity_utilization = (total_demand / (num_vehicles * max_capacity)) * 100 if num_vehicles > 0 else 0
        
        # 检查可行性
        is_feasible = self._check_feasibility(routes, data_loader)
        
        # 计算解质量（综合指标）
        if is_feasible and num_vehicles > 0:
            # 解质量 = 车辆数权重 * 车辆数 + 时间权重 * 最长路线时间
            solution_quality = num_vehicles * 1000 + max_route_time
        else:
            solution_quality = float('inf')
        
        return {
            'num_vehicles': num_vehicles,
            'total_distance': total_distance,
            'max_route_time': max_route_time,
            'avg_route_time': avg_route_time,
            'total_demand': total_demand,
            'capacity_utilization': capacity_utilization,
            'is_feasible': is_feasible,
            'solution_quality': solution_quality
        }
    
    def _check_feasibility(self, routes: List, data_loader: DataLoader) -> bool:
        """检查解的可行性"""
        max_capacity = 27
        max_working_time = 480
        time_window_end = 150
        
        for route in routes:
            if len(route) < 2:
                continue
            
            # 检查容量约束
            total_demand = 0
            for node in route:
                if data_loader.node_types[node] == '银行网点':
                    total_demand += abs(data_loader.node_demands[node])
            
            if total_demand > max_capacity:
                return False
            
            # 检查时间约束
            route_time = 0
            current_time = 0
            
            for i in range(len(route) - 1):
                travel_time = data_loader.distance_matrix[route[i]][route[i+1]]
                route_time += travel_time
                current_time += travel_time
                
                if data_loader.node_types[route[i+1]] == '银行网点':
                    service_time = 6
                    route_time += service_time
                    current_time += service_time
                    
                    # 检查时间窗口
                    if current_time > time_window_end:
                        return False
            
            # 检查总工作时间
            if route_time > max_working_time:
                return False
        
        return True
    
    def run_all_experiments(self, num_runs: int = 5):
        """运行所有实验"""
        if not self.datasets:
            print("没有可用的数据集，请先加载数据集")
            return
        
        print(f"开始运行实验，每个算法运行 {num_runs} 次...")
        total_experiments = len(self.datasets) * len(self.algorithms) * num_runs
        current_experiment = 0
        
        for dataset_info in self.datasets:
            for algorithm_name, algorithm_class in self.algorithms.items():
                for run_id in range(num_runs):
                    current_experiment += 1
                    print(f"\n进度: {current_experiment}/{total_experiments}")
                    
                    result = self.run_single_experiment(
                        dataset_info, algorithm_name, algorithm_class, run_id
                    )
                    self.results.append(result)
                    
                    # 保存中间结果
                    if current_experiment % 10 == 0:
                        self._save_results()
        
        print(f"\n所有实验完成！共运行 {len(self.results)} 个实验")
        self._save_results()
    
    def _save_results(self):
        """保存实验结果"""
        results_df = pd.DataFrame(self.results)
        
        # 保存为CSV
        results_df.to_csv("experiment_results.csv", index=False, encoding='utf-8-sig')
        
        # 保存为JSON
        with open("experiment_results.json", "w", encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        
        print("实验结果已保存")
    
    def load_results(self, results_file: str = "experiment_results.csv"):
        """加载实验结果"""
        if os.path.exists(results_file):
            self.results = pd.read_csv(results_file).to_dict('records')
            print(f"加载了 {len(self.results)} 个实验结果")
        else:
            print(f"结果文件不存在: {results_file}")
    
    def generate_summary_statistics(self):
        """生成汇总统计"""
        if not self.results:
            print("没有实验结果可供分析")
            return
        
        results_df = pd.DataFrame(self.results)
        
        # 按数据集和算法分组统计
        summary = results_df.groupby(['dataset', 'algorithm']).agg({
            'num_vehicles': ['mean', 'std', 'min', 'max'],
            'total_distance': ['mean', 'std', 'min', 'max'],
            'max_route_time': ['mean', 'std', 'min', 'max'],
            'solve_time': ['mean', 'std', 'min', 'max'],
            'solution_quality': ['mean', 'std', 'min', 'max'],
            'is_feasible': 'sum'  # 可行解数量
        }).round(2)
        
        # 保存汇总统计
        summary.to_csv("experiment_summary.csv", encoding='utf-8-sig')
        
        print("汇总统计已生成并保存到 experiment_summary.csv")
        
        return summary
    
    def run_parameter_sensitivity_analysis(self):
        """运行参数敏感性分析"""
        print("开始参数敏感性分析...")
        
        # 选择一个小规模数据集进行分析
        test_dataset = None
        for dataset in self.datasets:
            if 'small' in dataset['name']:
                test_dataset = dataset
                break
        
        if not test_dataset:
            print("没有找到合适的测试数据集")
            return
        
        # 加载数据
        data_loader = DataLoader()
        data_loader.nodes_df = pd.read_csv(test_dataset['nodes_file'])
        data_loader.times_df = pd.read_csv(test_dataset['times_file'])
        data_loader.calculate_distance_matrix()
        
        # 参数敏感性分析结果
        sensitivity_results = []
        
        # 遗传算法参数分析
        print("分析遗传算法参数敏感性...")
        for pop_size in [30, 50, 80, 100]:
            for max_gen in [100, 200, 300]:
                solver = AdaptiveGeneticAlgorithmVRP(data_loader, pop_size, max_gen)
                solution, solve_time = solver.solve()
                metrics = self._calculate_metrics(solution, data_loader, solve_time)
                
                sensitivity_results.append({
                    'algorithm': 'AGA',
                    'parameter': 'population_size',
                    'value': pop_size,
                    'parameter2': 'max_generations',
                    'value2': max_gen,
                    'solution_quality': metrics['solution_quality'],
                    'solve_time': solve_time
                })
        
        # 粒子群算法参数分析
        print("分析粒子群算法参数敏感性...")
        for swarm_size in [20, 30, 50]:
            for max_iter in [100, 150, 200]:
                solver = ImprovedParticleSwarmVRP(data_loader, swarm_size, max_iter)
                solution, solve_time = solver.solve()
                metrics = self._calculate_metrics(solution, data_loader, solve_time)
                
                sensitivity_results.append({
                    'algorithm': 'IPSO',
                    'parameter': 'swarm_size',
                    'value': swarm_size,
                    'parameter2': 'max_iterations',
                    'value2': max_iter,
                    'solution_quality': metrics['solution_quality'],
                    'solve_time': solve_time
                })
        
        # 保存敏感性分析结果
        sensitivity_df = pd.DataFrame(sensitivity_results)
        sensitivity_df.to_csv("parameter_sensitivity_analysis.csv", index=False, encoding='utf-8-sig')
        
        print("参数敏感性分析完成，结果已保存")
        return sensitivity_df

def main():
    """主函数"""
    runner = ExperimentRunner()
    
    # 加载数据集
    runner.load_datasets()
    
    if not runner.datasets:
        print("请先运行 data_generator.py 生成测试数据集")
        return
    
    # 运行实验
    runner.run_all_experiments(num_runs=3)  # 每个算法运行3次
    
    # 生成汇总统计
    runner.generate_summary_statistics()
    
    # 运行参数敏感性分析
    runner.run_parameter_sensitivity_analysis()

if __name__ == "__main__":
    main()
