import numpy as np
import random
import copy
from typing import List, Tuple, Dict, Any
import time

class ImprovedParticleSwarmVRP:
    """
    改进粒子群算法求解运钞车VRP问题
    
    核心创新点：
    1. 针对VRP问题的粒子编码方案
    2. 自适应惯性权重调整
    3. 局部搜索机制
    4. 约束处理策略
    """
    
    def __init__(self, data_loader, swarm_size=50, max_iterations=300):
        self.data_loader = data_loader
        self.swarm_size = swarm_size
        self.max_iterations = max_iterations
        
        # PSO参数
        self.w_max = 0.9  # 最大惯性权重
        self.w_min = 0.4  # 最小惯性权重
        self.c1 = 2.0     # 个体学习因子
        self.c2 = 2.0     # 社会学习因子
        self.v_max = 5.0  # 最大速度
        
        # 约束参数
        self.max_capacity = 27
        self.max_working_time = 480
        self.service_time = 6
        self.time_window_end = 150
        
        # 统计信息
        self.iteration_stats = []
        
    def solve(self):
        """主求解函数"""
        print("开始改进粒子群算法求解...")
        start_time = time.time()
        
        # 初始化粒子群
        swarm = self._initialize_swarm()
        
        # 全局最优解
        global_best = None
        global_best_fitness = float('inf')
        
        for iteration in range(self.max_iterations):
            # 计算适应度并更新最优解
            for particle in swarm:
                fitness = self._calculate_fitness(particle['position'])
                
                # 更新个体最优
                if fitness < particle['best_fitness']:
                    particle['best_position'] = copy.deepcopy(particle['position'])
                    particle['best_fitness'] = fitness
                
                # 更新全局最优
                if fitness < global_best_fitness:
                    global_best = copy.deepcopy(particle['position'])
                    global_best_fitness = fitness
            
            # 自适应调整惯性权重
            w = self._adaptive_inertia_weight(iteration)
            
            # 更新粒子速度和位置
            for particle in swarm:
                self._update_velocity(particle, global_best, w)
                self._update_position(particle)
                
                # 局部搜索
                if random.random() < 0.3:  # 30%概率进行局部搜索
                    particle['position'] = self._local_search(particle['position'])
            
            # 记录统计信息
            avg_fitness = np.mean([p['best_fitness'] for p in swarm])
            self.iteration_stats.append({
                'iteration': iteration,
                'best_fitness': global_best_fitness,
                'avg_fitness': avg_fitness,
                'inertia_weight': w
            })
            
            if iteration % 50 == 0:
                print(f"Iteration {iteration}: Best = {global_best_fitness:.2f}, Avg = {avg_fitness:.2f}")
        
        solve_time = time.time() - start_time
        print(f"粒子群算法求解完成，用时 {solve_time:.2f} 秒")
        
        return self._decode_solution(global_best), solve_time
    
    def _initialize_swarm(self):
        """初始化粒子群"""
        swarm = []
        
        for _ in range(self.swarm_size):
            # 随机生成粒子位置（路线）
            position = self._generate_random_solution()
            
            # 初始化粒子
            particle = {
                'position': position,
                'velocity': self._initialize_velocity(position),
                'best_position': copy.deepcopy(position),
                'best_fitness': float('inf')
            }
            
            swarm.append(particle)
        
        return swarm
    
    def _generate_random_solution(self):
        """生成随机解"""
        depot = random.choice(self.data_loader.depot_indices)
        vault = random.choice(self.data_loader.vault_indices)
        
        bank_nodes = self.data_loader.bank_indices.copy()
        random.shuffle(bank_nodes)
        
        routes = []
        current_route = [depot, vault]
        current_capacity = 0
        current_time = self.data_loader.distance_matrix[depot][vault]
        
        for bank in bank_nodes:
            demand = abs(self.data_loader.node_demands[bank])
            travel_time = self.data_loader.distance_matrix[current_route[-1]][bank]
            
            if (current_capacity + demand <= self.max_capacity and 
                current_time + travel_time + self.service_time <= self.time_window_end):
                current_route.append(bank)
                current_capacity += demand
                current_time += travel_time + self.service_time
            else:
                routes.append(current_route)
                current_route = [depot, vault, bank]
                current_capacity = demand
                current_time = (self.data_loader.distance_matrix[depot][vault] + 
                              travel_time + self.service_time)
        
        if current_route:
            routes.append(current_route)
        
        return routes
    
    def _initialize_velocity(self, position):
        """初始化速度"""
        # 对于VRP问题，速度表示路径调整的强度
        velocity = []
        
        for route in position:
            route_velocity = []
            for node in route:
                # 速度分量：节点交换概率
                route_velocity.append(random.uniform(-self.v_max, self.v_max))
            velocity.append(route_velocity)
        
        return velocity
    
    def _calculate_fitness(self, position):
        """计算适应度"""
        if not position:
            return float('inf')
        
        total_distance = 0
        max_route_time = 0
        num_vehicles = len(position)
        
        for route in position:
            route_time = self._calculate_route_time(route)
            total_distance += route_time
            max_route_time = max(max_route_time, route_time)
        
        # 多目标适应度函数
        fitness = num_vehicles * 1000 + max_route_time
        
        # 惩罚不可行解
        if not self._is_feasible(position):
            fitness += 10000
        
        return fitness
    
    def _calculate_route_time(self, route):
        """计算路线总时间"""
        if len(route) < 2:
            return 0
        
        total_time = 0
        for i in range(len(route) - 1):
            total_time += self.data_loader.distance_matrix[route[i]][route[i+1]]
            if self.data_loader.node_types[route[i+1]] == '银行网点':
                total_time += self.service_time
        return total_time
    
    def _is_feasible(self, position):
        """检查解是否可行"""
        for route in position:
            # 检查容量约束
            total_demand = sum(abs(self.data_loader.node_demands[node]) 
                             for node in route if self.data_loader.node_types[node] == '银行网点')
            if total_demand > self.max_capacity:
                return False
            
            # 检查时间约束
            route_time = self._calculate_route_time(route)
            if route_time > self.max_working_time:
                return False
            
            # 检查时间窗口
            current_time = 0
            for i in range(len(route) - 1):
                current_time += self.data_loader.distance_matrix[route[i]][route[i+1]]
                if self.data_loader.node_types[route[i+1]] == '银行网点':
                    if current_time > self.time_window_end:
                        return False
                    current_time += self.service_time
        
        return True
    
    def _adaptive_inertia_weight(self, iteration):
        """自适应惯性权重"""
        # 线性递减策略
        return self.w_max - (self.w_max - self.w_min) * iteration / self.max_iterations
    
    def _update_velocity(self, particle, global_best, w):
        """更新粒子速度"""
        position = particle['position']
        best_position = particle['best_position']
        velocity = particle['velocity']
        
        # 计算速度更新
        new_velocity = []
        
        for i, route in enumerate(position):
            route_velocity = []
            for j, node in enumerate(route):
                if i < len(velocity) and j < len(velocity[i]):
                    current_velocity = velocity[i][j]
                else:
                    current_velocity = 0
                
                # PSO速度更新公式的VRP版本
                r1, r2 = random.random(), random.random()
                
                # 个体最优引导
                if i < len(best_position) and j < len(best_position[i]):
                    cognitive = self.c1 * r1 * (best_position[i][j] - node)
                else:
                    cognitive = 0
                
                # 全局最优引导
                if i < len(global_best) and j < len(global_best[i]):
                    social = self.c2 * r2 * (global_best[i][j] - node)
                else:
                    social = 0
                
                # 更新速度
                new_v = w * current_velocity + cognitive + social
                new_v = max(-self.v_max, min(self.v_max, new_v))
                route_velocity.append(new_v)
            
            new_velocity.append(route_velocity)
        
        particle['velocity'] = new_velocity
    
    def _update_position(self, particle):
        """更新粒子位置"""
        position = particle['position']
        velocity = particle['velocity']
        
        # 基于速度调整位置
        new_position = copy.deepcopy(position)
        
        for i, route in enumerate(position):
            if i < len(velocity):
                for j, node in enumerate(route):
                    if j < len(velocity[i]):
                        v = velocity[i][j]
                        
                        # 根据速度大小决定是否调整
                        if abs(v) > 1.0:  # 高速度时进行路径调整
                            new_position = self._apply_velocity_operator(new_position, i, j, v)
        
        particle['position'] = new_position
    
    def _apply_velocity_operator(self, position, route_idx, node_idx, velocity):
        """应用速度操作符"""
        if route_idx >= len(position) or node_idx >= len(position[route_idx]):
            return position
        
        node = position[route_idx][node_idx]
        
        # 根据速度方向选择操作
        if velocity > 0:
            # 正向操作：交换到更优位置
            return self._swap_to_better_position(position, route_idx, node_idx)
        else:
            # 负向操作：随机扰动
            return self._random_perturbation(position, route_idx, node_idx)
    
    def _swap_to_better_position(self, position, route_idx, node_idx):
        """交换到更优位置"""
        if self.data_loader.node_types[position[route_idx][node_idx]] != '银行网点':
            return position
        
        # 寻找更好的插入位置
        best_position = copy.deepcopy(position)
        best_fitness = self._calculate_fitness(position)
        
        for target_route_idx in range(len(position)):
            for target_node_idx in range(len(position[target_route_idx])):
                if (route_idx != target_route_idx or node_idx != target_node_idx):
                    # 尝试交换
                    test_position = copy.deepcopy(position)
                    test_position[route_idx][node_idx], test_position[target_route_idx][target_node_idx] = \
                        test_position[target_route_idx][target_node_idx], test_position[route_idx][node_idx]
                    
                    if self._is_feasible(test_position):
                        test_fitness = self._calculate_fitness(test_position)
                        if test_fitness < best_fitness:
                            best_position = test_position
                            best_fitness = test_fitness
        
        return best_position
    
    def _random_perturbation(self, position, route_idx, node_idx):
        """随机扰动"""
        if random.random() < 0.5:
            # 随机交换
            all_routes = list(range(len(position)))
            target_route_idx = random.choice(all_routes)
            
            if len(position[target_route_idx]) > 2:  # 确保有银行网点
                target_node_idx = random.randint(2, len(position[target_route_idx]) - 1)
                
                # 交换节点
                position[route_idx][node_idx], position[target_route_idx][target_node_idx] = \
                    position[target_route_idx][target_node_idx], position[route_idx][node_idx]
        
        return position
    
    def _local_search(self, position):
        """局部搜索"""
        improved = True
        max_iterations = 5
        iteration = 0
        
        while improved and iteration < max_iterations:
            improved = False
            iteration += 1
            
            # 2-opt局部搜索
            for route in position:
                banks = [node for node in route if self.data_loader.node_types[node] == '银行网点']
                if len(banks) >= 2:
                    for i in range(len(banks)):
                        for j in range(i + 2, len(banks) + 1):
                            # 尝试反转路径段
                            new_position = copy.deepcopy(position)
                            
                            # 找到对应路线
                            route_idx = position.index(route)
                            new_route = new_position[route_idx].copy()
                            
                            # 反转银行网点序列
                            bank_indices = [new_route.index(bank) for bank in banks]
                            start_idx = bank_indices[i]
                            end_idx = bank_indices[j-1] if j < len(banks) else len(new_route)
                            
                            banks_to_reverse = new_route[start_idx:end_idx]
                            new_route[start_idx:end_idx] = reversed(banks_to_reverse)
                            new_position[route_idx] = new_route
                            
                            # 检查是否改进
                            if (self._is_feasible(new_position) and 
                                self._calculate_fitness(new_position) < self._calculate_fitness(position)):
                                position = new_position
                                improved = True
                                break
                        if improved:
                            break
                    if improved:
                        break
        
        return position
    
    def _decode_solution(self, position):
        """解码粒子位置为解决方案格式"""
        if not position:
            return {
                'routes': [],
                'total_distance': 0,
                'max_route_time': 0,
                'num_vehicles': 0
            }
        
        total_distance = 0
        max_route_time = 0
        
        for route in position:
            route_time = self._calculate_route_time(route)
            total_distance += route_time
            max_route_time = max(max_route_time, route_time)
        
        return {
            'routes': position,
            'total_distance': total_distance,
            'max_route_time': max_route_time,
            'num_vehicles': len(position)
        }
