import numpy as np
import random
import copy
import math
from typing import List, Tuple, Dict, Any
import time

class HybridGASAVRP:
    """
    混合遗传算法-模拟退火求解运钞车VRP问题
    
    核心创新点：
    1. 遗传算法全局搜索 + 模拟退火局部优化
    2. 自适应温度调度策略
    3. 精英保留与多样性平衡
    4. 多层次局部搜索
    """
    
    def __init__(self, data_loader, population_size=80, max_generations=400):
        self.data_loader = data_loader
        self.population_size = population_size
        self.max_generations = max_generations
        
        # 遗传算法参数
        self.crossover_rate = 0.8
        self.mutation_rate = 0.15
        self.elite_ratio = 0.1
        
        # 模拟退火参数
        self.initial_temperature = 1000
        self.final_temperature = 1
        self.cooling_rate = 0.95
        self.sa_iterations = 50
        
        # 约束参数
        self.max_capacity = 27
        self.max_working_time = 480
        self.service_time = 6
        self.time_window_end = 150
        
        # 统计信息
        self.generation_stats = []
        
    def solve(self):
        """主求解函数"""
        print("开始混合遗传算法-模拟退火求解...")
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
            
            # 选择操作
            selected_population = self._tournament_selection(population, fitness_scores)
            
            # 交叉操作
            offspring = self._crossover_operation(selected_population)
            
            # 变异操作
            offspring = self._mutation_operation(offspring)
            
            # 模拟退火局部优化
            offspring = self._simulated_annealing_optimization(offspring)
            
            # 精英保留
            population = self._elitism_replacement(population, offspring, fitness_scores)
            
            # 记录统计信息
            avg_fitness = np.mean(fitness_scores)
            temperature = self._calculate_temperature(generation)
            
            self.generation_stats.append({
                'generation': generation,
                'best_fitness': best_fitness,
                'avg_fitness': avg_fitness,
                'temperature': temperature
            })
            
            if generation % 50 == 0:
                print(f"Generation {generation}: Best = {best_fitness:.2f}, Avg = {avg_fitness:.2f}, Temp = {temperature:.2f}")
        
        solve_time = time.time() - start_time
        print(f"混合算法求解完成，用时 {solve_time:.2f} 秒")
        
        return self._decode_solution(best_solution), solve_time
    
    def _initialize_population(self):
        """初始化种群"""
        population = []
        
        for _ in range(self.population_size):
            individual = self._generate_random_individual()
            population.append(individual)
        
        return population
    
    def _generate_random_individual(self):
        """生成随机个体"""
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
    
    def _tournament_selection(self, population, fitness_scores, tournament_size=3):
        """锦标赛选择"""
        selected_population = []
        
        for _ in range(len(population)):
            tournament_indices = random.sample(range(len(population)), tournament_size)
            tournament_fitness = [fitness_scores[i] for i in tournament_indices]
            winner_idx = tournament_indices[np.argmin(tournament_fitness)]
            selected_population.append(copy.deepcopy(population[winner_idx]))
        
        return selected_population
    
    def _crossover_operation(self, population):
        """交叉操作"""
        offspring = []
        
        for i in range(0, len(population), 2):
            if i + 1 < len(population):
                parent1, parent2 = population[i], population[i+1]
                
                if random.random() < self.crossover_rate:
                    child1, child2 = self._order_crossover(parent1, parent2)
                else:
                    child1, child2 = copy.deepcopy(parent1), copy.deepcopy(parent2)
                
                offspring.extend([child1, child2])
            else:
                offspring.append(copy.deepcopy(population[i]))
        
        return offspring
    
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
        depot = template_parent[0][0]
        vault = template_parent[0][1]
        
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
    
    def _mutation_operation(self, population):
        """变异操作"""
        mutated_population = []
        
        for individual in population:
            if random.random() < self.mutation_rate:
                mutated_individual = self._swap_mutation(individual)
            else:
                mutated_individual = copy.deepcopy(individual)
            
            mutated_population.append(mutated_individual)
        
        return mutated_population
    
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
    
    def _simulated_annealing_optimization(self, population):
        """模拟退火局部优化"""
        optimized_population = []
        
        for individual in population:
            optimized_individual = self._simulated_annealing(individual)
            optimized_population.append(optimized_individual)
        
        return optimized_population
    
    def _simulated_annealing(self, solution):
        """模拟退火算法"""
        current_solution = copy.deepcopy(solution)
        current_fitness = self._calculate_fitness(current_solution)
        best_solution = copy.deepcopy(current_solution)
        best_fitness = current_fitness
        
        temperature = self.initial_temperature
        
        for _ in range(self.sa_iterations):
            # 生成邻域解
            neighbor = self._generate_neighbor(current_solution)
            neighbor_fitness = self._calculate_fitness(neighbor)
            
            # 接受准则
            delta = neighbor_fitness - current_fitness
            if delta < 0 or random.random() < math.exp(-delta / temperature):
                current_solution = neighbor
                current_fitness = neighbor_fitness
                
                if neighbor_fitness < best_fitness:
                    best_solution = copy.deepcopy(neighbor)
                    best_fitness = neighbor_fitness
            
            # 降温
            temperature *= self.cooling_rate
        
        return best_solution
    
    def _generate_neighbor(self, solution):
        """生成邻域解"""
        neighbor = copy.deepcopy(solution)
        
        # 随机选择邻域操作
        operation = random.choice(['swap', 'insert', 'route_merge', 'route_split'])
        
        if operation == 'swap':
            return self._neighbor_swap(neighbor)
        elif operation == 'insert':
            return self._neighbor_insert(neighbor)
        elif operation == 'route_merge':
            return self._neighbor_merge(neighbor)
        else:
            return self._neighbor_split(neighbor)
    
    def _neighbor_swap(self, solution):
        """邻域交换操作"""
        # 收集所有银行网点
        banks = []
        for route in solution:
            banks.extend([node for node in route if self.data_loader.node_types[node] == '银行网点'])
        
        if len(banks) >= 2:
            bank1, bank2 = random.sample(banks, 2)
            
            for route in solution:
                for i, node in enumerate(route):
                    if node == bank1:
                        route[i] = bank2
                    elif node == bank2:
                        route[i] = bank1
        
        return solution
    
    def _neighbor_insert(self, solution):
        """邻域插入操作"""
        # 收集所有银行网点
        banks = []
        for route in solution:
            banks.extend([node for node in route if self.data_loader.node_types[node] == '银行网点'])
        
        if len(banks) >= 2:
            bank = random.choice(banks)
            
            # 移除原位置
            for route in solution:
                if bank in route:
                    route.remove(bank)
                    break
            
            # 插入新位置
            target_bank = random.choice([b for b in banks if b != bank])
            for route in solution:
                if target_bank in route:
                    target_idx = route.index(target_bank)
                    route.insert(target_idx, bank)
                    break
        
        return solution
    
    def _neighbor_merge(self, solution):
        """邻域合并操作"""
        if len(solution) <= 1:
            return solution
        
        # 随机选择两条路线合并
        route1_idx, route2_idx = random.sample(range(len(solution)), 2)
        route1, route2 = solution[route1_idx], solution[route2_idx]
        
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
            solution[route1_idx] = new_route
            solution.pop(route2_idx)
        
        return solution
    
    def _neighbor_split(self, solution):
        """邻域分割操作"""
        # 选择一条较长的路线进行分割
        long_routes = [i for i, route in enumerate(solution) 
                      if len([node for node in route if self.data_loader.node_types[node] == '银行网点']) >= 3]
        
        if long_routes:
            route_idx = random.choice(long_routes)
            route = solution[route_idx]
            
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
            
            solution[route_idx] = route1
            solution.insert(route_idx + 1, route2)
        
        return solution
    
    def _elitism_replacement(self, old_population, new_population, old_fitness):
        """精英保留替换"""
        # 选择精英个体
        elite_count = int(self.elite_ratio * len(old_population))
        elite_indices = np.argsort(old_fitness)[:elite_count]
        
        # 计算新种群适应度
        new_fitness = [self._calculate_fitness(individual) for individual in new_population]
        
        # 合并并选择最优个体
        all_population = old_population + new_population
        all_fitness = old_fitness + new_fitness
        
        # 选择最优个体组成新种群
        best_indices = np.argsort(all_fitness)[:len(old_population)]
        final_population = [all_population[i] for i in best_indices]
        
        return final_population
    
    def _calculate_temperature(self, generation):
        """计算当前温度"""
        return self.initial_temperature * (self.cooling_rate ** generation)
    
    def _decode_solution(self, solution):
        """解码解决方案"""
        if not solution:
            return {
                'routes': [],
                'total_distance': 0,
                'max_route_time': 0,
                'num_vehicles': 0
            }
        
        total_distance = 0
        max_route_time = 0
        
        for route in solution:
            route_time = self._calculate_route_time(route)
            total_distance += route_time
            max_route_time = max(max_route_time, route_time)
        
        return {
            'routes': solution,
            'total_distance': total_distance,
            'max_route_time': max_route_time,
            'num_vehicles': len(solution)
        }
