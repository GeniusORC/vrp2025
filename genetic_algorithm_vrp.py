import numpy as np
import random
import copy
from typing import List, Tuple, Dict, Any
import time

class AdaptiveGeneticAlgorithmVRP:
    """
    自适应遗传算法求解运钞车VRP问题
    
    核心创新点：
    1. 自适应交叉率和变异率调整
    2. 三段式染色体编码（发车点-金库-网点路径）
    3. 约束处理机制（容量、时间窗口）
    4. 局部搜索策略
    """
    
    def __init__(self, data_loader, population_size=100, max_generations=500):
        self.data_loader = data_loader
        self.population_size = population_size
        self.max_generations = max_generations
        
        # 自适应参数
        self.initial_crossover_rate = 0.8
        self.initial_mutation_rate = 0.1
        self.min_crossover_rate = 0.6
        self.min_mutation_rate = 0.05
        self.max_crossover_rate = 0.95
        self.max_mutation_rate = 0.3
        
        # 约束参数
        self.max_capacity = 27  # 最大载货量
        self.max_working_time = 480  # 最大工作时间（分钟）
        self.service_time = 6  # 交接时间（分钟）
        self.time_window_end = 150  # 时间窗口结束时间（8:30）
        
        # 统计信息
        self.generation_stats = []
        
    def solve(self):
        """主求解函数"""
        print("开始自适应遗传算法求解...")
        start_time = time.time()
        
        # 初始化种群
        population = self._initialize_population()
        best_solution = None
        best_fitness = float('inf')
        
        for generation in range(self.max_generations):
            # 计算适应度
            fitness_scores = [self._calculate_fitness(individual) for individual in population]
            
            # 更新最优解
            current_best_idx = np.argmin(fitness_scores)
            if fitness_scores[current_best_idx] < best_fitness:
                best_fitness = fitness_scores[current_best_idx]
                best_solution = copy.deepcopy(population[current_best_idx])
            
            # 自适应调整参数
            crossover_rate, mutation_rate = self._adaptive_parameter_adjustment(
                generation, fitness_scores
            )
            
            # 选择、交叉、变异
            new_population = []
            
            # 精英保留
            elite_count = int(0.1 * self.population_size)
            elite_indices = np.argsort(fitness_scores)[:elite_count]
            for idx in elite_indices:
                new_population.append(copy.deepcopy(population[idx]))
            
            # 生成新个体
            while len(new_population) < self.population_size:
                # 选择父代
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)
                
                # 交叉
                if random.random() < crossover_rate:
                    child1, child2 = self._adaptive_crossover(parent1, parent2)
                else:
                    child1, child2 = copy.deepcopy(parent1), copy.deepcopy(parent2)
                
                # 变异
                if random.random() < mutation_rate:
                    child1 = self._adaptive_mutation(child1)
                if random.random() < mutation_rate:
                    child2 = self._adaptive_mutation(child2)
                
                # 局部搜索
                child1 = self._local_search(child1)
                child2 = self._local_search(child2)
                
                new_population.extend([child1, child2])
            
            population = new_population[:self.population_size]
            
            # 记录统计信息
            avg_fitness = np.mean(fitness_scores)
            self.generation_stats.append({
                'generation': generation,
                'best_fitness': best_fitness,
                'avg_fitness': avg_fitness,
                'crossover_rate': crossover_rate,
                'mutation_rate': mutation_rate
            })
            
            if generation % 50 == 0:
                print(f"Generation {generation}: Best = {best_fitness:.2f}, Avg = {avg_fitness:.2f}")
        
        solve_time = time.time() - start_time
        print(f"遗传算法求解完成，用时 {solve_time:.2f} 秒")
        
        return self._decode_solution(best_solution), solve_time
    
    def _initialize_population(self):
        """初始化种群"""
        population = []
        
        # 生成随机个体
        for _ in range(self.population_size):
            individual = self._generate_random_individual()
            population.append(individual)
        
        return population
    
    def _generate_random_individual(self):
        """生成随机个体"""
        # 选择发车点和金库
        depot = random.choice(self.data_loader.depot_indices)
        vault = random.choice(self.data_loader.vault_indices)
        
        # 随机排列银行网点
        bank_nodes = self.data_loader.bank_indices.copy()
        random.shuffle(bank_nodes)
        
        # 构建路线
        routes = []
        current_route = [depot, vault]
        current_capacity = 0
        current_time = self.data_loader.distance_matrix[depot][vault]
        
        for bank in bank_nodes:
            demand = abs(self.data_loader.node_demands[bank])
            travel_time = self.data_loader.distance_matrix[current_route[-1]][bank]
            
            # 检查约束
            if (current_capacity + demand <= self.max_capacity and 
                current_time + travel_time + self.service_time <= self.time_window_end):
                current_route.append(bank)
                current_capacity += demand
                current_time += travel_time + self.service_time
            else:
                # 开始新路线
                routes.append(current_route)
                current_route = [depot, vault, bank]
                current_capacity = demand
                current_time = (self.data_loader.distance_matrix[depot][vault] + 
                              travel_time + self.service_time)
        
        if current_route:
            routes.append(current_route)
        
        return routes
    
    def _calculate_fitness(self, individual):
        """计算个体适应度"""
        if not individual:
            return float('inf')
        
        total_distance = 0
        max_route_time = 0
        num_vehicles = len(individual)
        
        for route in individual:
            route_time = self._calculate_route_time(route)
            total_distance += route_time
            max_route_time = max(max_route_time, route_time)
        
        # 多目标适应度函数
        # 主要目标：最小化车辆数，次要目标：最小化最长路线时间
        fitness = num_vehicles * 1000 + max_route_time
        
        # 惩罚不可行解
        if not self._is_feasible(individual):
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
    
    def _is_feasible(self, individual):
        """检查解是否可行"""
        for route in individual:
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
    
    def _adaptive_parameter_adjustment(self, generation, fitness_scores):
        """自适应参数调整"""
        # 计算种群多样性
        diversity = np.std(fitness_scores) / (np.mean(fitness_scores) + 1e-6)
        
        # 基于多样性和收敛情况调整参数
        progress = generation / self.max_generations
        
        # 交叉率调整
        if diversity > 0.1:  # 高多样性时降低交叉率
            crossover_rate = self.initial_crossover_rate * (1 - progress * 0.3)
        else:  # 低多样性时提高交叉率
            crossover_rate = min(self.max_crossover_rate, 
                               self.initial_crossover_rate + progress * 0.2)
        
        # 变异率调整
        if diversity < 0.05:  # 低多样性时提高变异率
            mutation_rate = min(self.max_mutation_rate,
                              self.initial_mutation_rate + progress * 0.2)
        else:  # 高多样性时降低变异率
            mutation_rate = self.initial_mutation_rate * (1 - progress * 0.3)
        
        return max(self.min_crossover_rate, crossover_rate), max(self.min_mutation_rate, mutation_rate)
    
    def _tournament_selection(self, population, fitness_scores, tournament_size=3):
        """锦标赛选择"""
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitness = [fitness_scores[i] for i in tournament_indices]
        winner_idx = tournament_indices[np.argmin(tournament_fitness)]
        return copy.deepcopy(population[winner_idx])
    
    def _adaptive_crossover(self, parent1, parent2):
        """自适应交叉操作"""
        # 基于路径长度的交叉
        if random.random() < 0.5:
            return self._route_based_crossover(parent1, parent2)
        else:
            return self._order_crossover(parent1, parent2)
    
    def _route_based_crossover(self, parent1, parent2):
        """基于路径的交叉"""
        # 随机选择一个父代的路径结构
        if random.random() < 0.5:
            child1 = copy.deepcopy(parent1)
            child2 = copy.deepcopy(parent2)
        else:
            child1 = copy.deepcopy(parent2)
            child2 = copy.deepcopy(parent1)
        
        # 交换部分路径
        if len(child1) > 1 and len(child2) > 1:
            idx1 = random.randint(0, len(child1) - 1)
            idx2 = random.randint(0, len(child2) - 1)
            child1[idx1], child2[idx2] = child2[idx2], child1[idx1]
        
        return child1, child2
    
    def _order_crossover(self, parent1, parent2):
        """顺序交叉"""
        # 提取所有银行网点
        banks1 = [node for route in parent1 for node in route 
                 if self.data_loader.node_types[node] == '银行网点']
        banks2 = [node for route in parent2 for node in route 
                 if self.data_loader.node_types[node] == '银行网点']
        
        # 顺序交叉银行网点序列
        child_banks1 = self._order_crossover_sequence(banks1, banks2)
        child_banks2 = self._order_crossover_sequence(banks2, banks1)
        
        # 重新构建路线
        child1 = self._reconstruct_routes(child_banks1, parent1)
        child2 = self._reconstruct_routes(child_banks2, parent2)
        
        return child1, child2
    
    def _order_crossover_sequence(self, seq1, seq2):
        """序列的顺序交叉"""
        if len(seq1) < 2:
            return seq1
        
        start = random.randint(0, len(seq1) - 1)
        end = random.randint(start, len(seq1))
        
        child = [-1] * len(seq1)
        child[start:end] = seq1[start:end]
        
        # 从seq2中填充剩余位置
        seq2_filtered = [x for x in seq2 if x not in child[start:end]]
        idx = 0
        for i in range(len(child)):
            if child[i] == -1:
                child[i] = seq2_filtered[idx]
                idx += 1
        
        return child
    
    def _reconstruct_routes(self, bank_sequence, template_parent):
        """根据银行序列重建路线"""
        depot = template_parent[0][0]  # 使用模板的发车点
        vault = template_parent[0][1]  # 使用模板的金库
        
        routes = []
        current_route = [depot, vault]
        current_capacity = 0
        current_time = self.data_loader.distance_matrix[depot][vault]
        
        for bank in bank_sequence:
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
    
    def _adaptive_mutation(self, individual):
        """自适应变异操作"""
        if not individual:
            return individual
        
        mutation_type = random.choice(['swap', 'insert', 'route_merge', 'route_split'])
        
        if mutation_type == 'swap':
            return self._swap_mutation(individual)
        elif mutation_type == 'insert':
            return self._insert_mutation(individual)
        elif mutation_type == 'route_merge':
            return self._route_merge_mutation(individual)
        else:
            return self._route_split_mutation(individual)
    
    def _swap_mutation(self, individual):
        """交换变异"""
        individual = copy.deepcopy(individual)
        
        # 收集所有银行网点
        banks = []
        for route in individual:
            banks.extend([node for node in route if self.data_loader.node_types[node] == '银行网点'])
        
        if len(banks) >= 2:
            # 随机交换两个银行网点
            bank1, bank2 = random.sample(banks, 2)
            
            for route in individual:
                for i, node in enumerate(route):
                    if node == bank1:
                        route[i] = bank2
                    elif node == bank2:
                        route[i] = bank1
        
        return individual
    
    def _insert_mutation(self, individual):
        """插入变异"""
        individual = copy.deepcopy(individual)
        
        # 收集所有银行网点
        banks = []
        for route in individual:
            banks.extend([node for node in route if self.data_loader.node_types[node] == '银行网点'])
        
        if len(banks) >= 2:
            # 随机选择一个银行网点移动到新位置
            bank = random.choice(banks)
            new_pos = random.randint(0, len(banks) - 1)
            
            # 移除原位置
            for route in individual:
                if bank in route:
                    route.remove(bank)
                    break
            
            # 插入新位置
            target_bank = banks[new_pos]
            for route in individual:
                if target_bank in route:
                    target_idx = route.index(target_bank)
                    route.insert(target_idx, bank)
                    break
        
        return individual
    
    def _route_merge_mutation(self, individual):
        """路线合并变异"""
        if len(individual) <= 1:
            return individual
        
        individual = copy.deepcopy(individual)
        
        # 随机选择两条路线合并
        route1_idx, route2_idx = random.sample(range(len(individual)), 2)
        route1, route2 = individual[route1_idx], individual[route2_idx]
        
        # 合并银行网点
        banks1 = [node for node in route1 if self.data_loader.node_types[node] == '银行网点']
        banks2 = [node for node in route2 if self.data_loader.node_types[node] == '银行网点']
        merged_banks = banks1 + banks2
        
        # 检查容量约束
        total_demand = sum(abs(self.data_loader.node_demands[bank]) for bank in merged_banks)
        if total_demand <= self.max_capacity:
            # 创建新路线
            depot = route1[0]
            vault = route1[1]
            new_route = [depot, vault] + merged_banks
            individual[route1_idx] = new_route
            individual.pop(route2_idx)
        
        return individual
    
    def _route_split_mutation(self, individual):
        """路线分割变异"""
        individual = copy.deepcopy(individual)
        
        # 选择一条较长的路线进行分割
        long_routes = [i for i, route in enumerate(individual) 
                      if len([node for node in route if self.data_loader.node_types[node] == '银行网点']) >= 3]
        
        if long_routes:
            route_idx = random.choice(long_routes)
            route = individual[route_idx]
            
            banks = [node for node in route if self.data_loader.node_types[node] == '银行网点']
            depot = route[0]
            vault = route[1]
            
            # 随机分割银行网点
            split_point = random.randint(1, len(banks) - 1)
            banks1 = banks[:split_point]
            banks2 = banks[split_point:]
            
            # 创建两条新路线
            route1 = [depot, vault] + banks1
            route2 = [depot, vault] + banks2
            
            individual[route_idx] = route1
            individual.insert(route_idx + 1, route2)
        
        return individual
    
    def _local_search(self, individual):
        """局部搜索优化"""
        improved = True
        max_iterations = 10
        iteration = 0
        
        while improved and iteration < max_iterations:
            improved = False
            iteration += 1
            
            # 尝试2-opt改进
            for route in individual:
                banks = [node for node in route if self.data_loader.node_types[node] == '银行网点']
                if len(banks) >= 2:
                    for i in range(len(banks)):
                        for j in range(i + 2, len(banks) + 1):
                            # 尝试反转路径段
                            new_route = route.copy()
                            bank_indices = [route.index(bank) for bank in banks]
                            start_idx = bank_indices[i]
                            end_idx = bank_indices[j-1] if j < len(banks) else len(route)
                            
                            # 反转银行网点序列
                            banks_to_reverse = new_route[start_idx:end_idx]
                            new_route[start_idx:end_idx] = reversed(banks_to_reverse)
                            
                            # 检查是否改进
                            if self._calculate_fitness([new_route]) < self._calculate_fitness([route]):
                                route[:] = new_route
                                improved = True
                                break
                        if improved:
                            break
                    if improved:
                        break
        
        return individual
    
    def _decode_solution(self, individual):
        """解码个体为解决方案格式"""
        if not individual:
            return {
                'routes': [],
                'total_distance': 0,
                'max_route_time': 0,
                'num_vehicles': 0
            }
        
        total_distance = 0
        max_route_time = 0
        
        for route in individual:
            route_time = self._calculate_route_time(route)
            total_distance += route_time
            max_route_time = max(max_route_time, route_time)
        
        return {
            'routes': individual,
            'total_distance': total_distance,
            'max_route_time': max_route_time,
            'num_vehicles': len(individual)
        }
