import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyArrowPatch
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']  # 指定默认字体
plt.rcParams['axes.unicode_minus'] = False  # 解决保存图像时负号'-'显示为方块的问题

class RouteVisualizer:
    def __init__(self, data_loader):
        self.data_loader = data_loader
        
    def visualize_routes(self, solution):
        """可视化路线"""
        if not solution:
            print("没有解可以可视化")
            return
        
        fig, ax = plt.subplots(figsize=(15, 12))
        
        # 颜色映射
        colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']
        
        # 绘制节点
        for idx, (node_idx, (lat, lon)) in enumerate(self.data_loader.node_locations.items()):
            node_type = self.data_loader.node_types[node_idx]
            node_name = self.data_loader.nodes_df.iloc[node_idx]['名称']
            
            if node_type == '发车点':
                marker = 's'
                color = 'red'
                size = 200
            elif node_type == '金库':
                marker = '^'
                color = 'blue'
                size = 200
            else:  # 银行网点
                marker = 'o'
                color = 'green'
                size = 100
            
            ax.scatter(lat, lon, c=color, marker=marker, s=size, alpha=0.7)
            ax.annotate(node_name, (lat, lon), xytext=(5, 5), 
                       textcoords='offset points', fontsize=8)
        
        # 绘制路线
        for i, route in enumerate(solution['routes']):
            color = colors[i % len(colors)]
            
            # 为每条路线添加图例
            ax.plot([], [], color=color, linewidth=3, label=f'车辆{i+1}路线')
            
            for j in range(len(route) - 1):
                start_node = route[j]
                end_node = route[j + 1]
                
                start_lat, start_lon = self.data_loader.node_locations[start_node]
                end_lat, end_lon = self.data_loader.node_locations[end_node]
                
                # 绘制箭头，使用粗线条区分不同车辆
                arrow = FancyArrowPatch(
                    (start_lat, start_lon), (end_lat, end_lon),
                    arrowstyle='->', mutation_scale=20, color=color,
                    linewidth=3, alpha=0.8
                )
                ax.add_patch(arrow)
                
                # 添加距离标签
                mid_lat = (start_lat + end_lat) / 2
                mid_lon = (start_lon + end_lon) / 2
                distance = self.data_loader.distance_matrix[start_node][end_node]
                ax.annotate(f'{distance:.1f}min', (mid_lat, mid_lon), 
                           xytext=(3, 3), textcoords='offset points', 
                           fontsize=8, color=color, fontweight='bold')
        
        ax.set_xlabel('经度')
        ax.set_ylabel('纬度')
        ax.set_title(f'运钞车路径规划结果\n车辆数: {solution["num_vehicles"]}, 总距离: {solution["total_distance"]:.1f}分钟, 最长路线: {solution["max_route_time"]:.1f}分钟')
        ax.grid(True, alpha=0.3)
        
        # 添加图例
        ax.legend(loc='upper left')
        
        # 添加节点类型图例
        legend_elements = [
            plt.scatter([], [], c='red', marker='s', s=100, label='发车点'),
            plt.scatter([], [], c='blue', marker='^', s=100, label='金库'),
            plt.scatter([], [], c='green', marker='o', s=100, label='银行网点')
        ]
        ax.legend(handles=legend_elements, loc='upper right')
        
        plt.tight_layout()
        plt.savefig('vrp_routes.png', dpi=300, bbox_inches='tight')
        plt.show()
        
    def print_solution(self, solution):
        """打印求解结果"""
        if not solution:
            print("没有找到可行解")
            return
        
        print("\n=== 运钞车路径规划结果 ===")
        print(f"使用车辆数: {solution['num_vehicles']}")
        print(f"总行驶时间: {solution['total_distance']:.1f} 分钟")
        print(f"最长单路线时间: {solution['max_route_time']:.1f} 分钟")
        
        for i, route in enumerate(solution['routes']):
            print(f"\n车辆 {i+1} 路线:")
            route_str = ""
            total_time = 0
            
            for j, node_idx in enumerate(route):
                node_name = self.data_loader.nodes_df.iloc[node_idx]['名称']
                route_str += f" → {node_name}"
                
                if j > 0:
                    prev_node = route[j-1]
                    time = self.data_loader.distance_matrix[prev_node][node_idx]
                    total_time += time
                    route_str += f"({time:.1f}min)"
            
            print(route_str)
            print(f"总时间: {total_time:.1f} 分钟")
