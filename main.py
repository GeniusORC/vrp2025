from data_loader import DataLoader
from improved_vrp_solver import ImprovedVRPSolver
from advanced_vrp_solver import AdvancedVRPSolver
from visualizer import RouteVisualizer  

def main():
    """主函数"""
    print("=== 银行网点运钞车路径规划系统 ===")
    
    # 初始化数据加载器
    data_loader = DataLoader()
    
    # 加载数据
    print("\n1. 加载数据...")
    data_loader.load_data()
    
    # 计算距离矩阵
    print("\n2. 计算距离矩阵...")
    data_loader.calculate_distance_matrix()
    
    # 初始化改进的VRP求解器
    print("\n3. 初始化改进的VRP求解器...")
    vrp_solver = AdvancedVRPSolver(data_loader)
    
    # 求解VRP问题
    print("\n4. 求解VRP问题...")
    solution = vrp_solver.solve_vrp()
    
    # 初始化可视化器
    print("\n5. 初始化可视化器...")
    visualizer = RouteVisualizer(data_loader)
    
    # 打印结果
    print("\n6. 输出结果...")
    visualizer.print_solution(solution)
    
    # 可视化路线
    print("\n7. 生成可视化图表...")
    visualizer.visualize_routes(solution)
    
    print("\n=== 求解完成 ===")

if __name__ == "__main__":
    main()
