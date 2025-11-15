from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import numpy as np

class AdvancedVRPSolver:
    def __init__(self, data_loader):
        self.data_loader = data_loader
        
    def solve_vrp(self):
        """使用OR-Tools求解银行网点运钞车VRP问题"""
        
        # 选择最优的发车点和金库组合
        best_depot, best_vault = self._select_best_depot_vault()
        
        print(f"选择发车点: {self.data_loader.nodes_df.iloc[best_depot]['名称']}")
        print(f"选择金库: {self.data_loader.nodes_df.iloc[best_vault]['名称']}")
        
        # 构建路线：发车点 → 金库 → 银行网点们
        routes = self._build_routes(best_depot, best_vault)
        
        return routes
    
    def _select_best_depot_vault(self):
        """选择最优的发车点和金库组合"""
        best_depot = None
        best_vault = None
        min_total_distance = float('inf')
        
        # 遍历所有发车点和金库的组合
        for depot in self.data_loader.depot_indices:
            for vault in self.data_loader.vault_indices:
                # 计算从金库到所有银行网点的总距离
                total_distance = 0
                for bank in self.data_loader.bank_indices:
                    total_distance += self.data_loader.distance_matrix[vault][bank]
                
                # 加上发车点到金库的距离
                total_distance += self.data_loader.distance_matrix[depot][vault]
                
                if total_distance < min_total_distance:
                    min_total_distance = total_distance
                    best_depot = depot
                    best_vault = vault
        
        return best_depot, best_vault
    
    def _build_routes(self, depot, vault):
        """构建满足约束的路线"""
        bank_nodes = self.data_loader.bank_indices.copy()
        routes = []
        
        while bank_nodes:
            # 为每条路线创建：发车点 → 金库 → 银行网点们
            route = [depot, vault]
            current_capacity = 0
            current_time = 0
            route_banks = []
            
            # 添加从发车点到金库的时间
            current_time += self.data_loader.distance_matrix[depot][vault]
            
            # 贪心选择银行网点
            remaining_banks = bank_nodes.copy()
            current_pos = vault
            
            while remaining_banks:
                best_bank = None
                min_distance = float('inf')
                
                # 选择距离当前位置最近且满足约束的银行
                for bank in remaining_banks:
                    # 检查容量约束
                    demand = abs(self.data_loader.node_demands[bank])
                    if current_capacity + demand > 27:
                        continue
                    
                    # 检查时间约束
                    travel_time = self.data_loader.distance_matrix[current_pos][bank]
                    service_time = 6  # 交接时间
                    if current_time + travel_time + service_time > 150:  # 8:30时限
                        continue
                    
                    # 选择最近的
                    if travel_time < min_distance:
                        min_distance = travel_time
                        best_bank = bank
                
                if best_bank is None:
                    break  # 无法添加更多银行，开始新路线
                
                # 添加银行到路线
                route_banks.append(best_bank)
                current_capacity += abs(self.data_loader.node_demands[best_bank])
                current_time += self.data_loader.distance_matrix[current_pos][best_bank] + 6
                current_pos = best_bank
                remaining_banks.remove(best_bank)
            
            # 添加路线中的银行网点
            route.extend(route_banks)
            routes.append(route)
            
            # 从待访问列表中移除已安排的银行
            for bank in route_banks:
                if bank in bank_nodes:
                    bank_nodes.remove(bank)
        
        # 计算总距离和最长路线时间
        total_distance = 0
        max_route_time = 0
        
        for route in routes:
            route_time = self._calculate_route_time(route)
            total_distance += route_time
            max_route_time = max(max_route_time, route_time)
        
        return {
            'routes': routes,
            'total_distance': total_distance,
            'max_route_time': max_route_time,
            'num_vehicles': len(routes)
        }
    
    def _calculate_route_time(self, route):
        """计算路线总时间"""
        total_time = 0
        for i in range(len(route) - 1):
            total_time += self.data_loader.distance_matrix[route[i]][route[i+1]]
            # 如果是银行网点，加上交接时间
            if self.data_loader.node_types[route[i+1]] == '银行网点':
                total_time += 6
        return total_time
    
    def optimize_route_order(self, solution):
        """优化路线顺序，确保符合发车点→金库→网点的模式"""
        if not solution:
            return solution
        
        optimized_routes = []
        
        for route in solution['routes']:
            # 分离不同类型的节点
            depots = [i for i in route if self.data_loader.node_types[i] == '发车点']
            vaults = [i for i in route if self.data_loader.node_types[i] == '金库']
            banks = [i for i in route if self.data_loader.node_types[i] == '银行网点']
            
            # 重新排序：发车点 → 金库 → 银行网点
            optimized_route = depots + vaults + banks
            
            # 如果路线不为空，添加到结果中
            if len(optimized_route) > 0:
                optimized_routes.append(optimized_route)
        
        solution['routes'] = optimized_routes
        solution['num_vehicles'] = len(optimized_routes)
        
        return solution
