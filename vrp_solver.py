from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class VRPSolver:
    def __init__(self, data_loader):
        self.data_loader = data_loader
        
    def solve_vrp(self):
        """使用OR-Tools求解VRP问题"""
        # 创建路由模型
        manager = pywrapcp.RoutingIndexManager(
            len(self.data_loader.distance_matrix), 
            len(self.data_loader.depot_indices), 
            self.data_loader.depot_indices
        )
        routing = pywrapcp.RoutingModel(manager)
        
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int(self.data_loader.distance_matrix[from_node][to_node])
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # 添加容量约束（钞箱数 ≤ 27）
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return abs(self.data_loader.node_demands[from_node])
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            [27] * len(self.data_loader.depot_indices),  # 车辆容量
            True,  # start cumul to zero
            'Capacity'
        )
        
        # 添加时间窗口约束
        routing.AddDimension(
            transit_callback_index,
            0,  # no slack
            480,  # 最大工作时间（分钟）
            False,  # start cumul to zero
            'Time'
        )
        time_dimension = routing.GetDimensionOrDie('Time')
        
        # 设置时间窗口
        for node_idx in range(len(self.data_loader.distance_matrix)):
            index = manager.NodeToIndex(node_idx)
            if self.data_loader.node_types[node_idx] == '银行网点':
                # 银行网点时间窗口：6:00-8:30 (150分钟)
                time_dimension.CumulVar(index).SetRange(0, 150)
        
        # 设置搜索参数
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = 30
        
        # 求解
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_solution(manager, routing, solution)
        else:
            print("未找到可行解")
            return None
    
    def _extract_solution(self, manager, routing, solution):
        """提取求解结果"""
        routes = []
        total_distance = 0
        max_route_time = 0
        
        for vehicle_id in range(len(self.data_loader.depot_indices)):
            index = routing.Start(vehicle_id)
            route = []
            route_distance = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                route.append(node_index)
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_distance += routing.GetArcCostForVehicle(
                    previous_index, index, vehicle_id
                )
            
            # 添加终点
            node_index = manager.IndexToNode(index)
            route.append(node_index)
            
            routes.append(route)
            total_distance += route_distance
            max_route_time = max(max_route_time, route_distance)
        
        return {
            'routes': routes,
            'total_distance': total_distance,
            'max_route_time': max_route_time,
            'num_vehicles': len(routes)
        }
