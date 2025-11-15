import pandas as pd
import numpy as np
import random
import math
from typing import List, Tuple, Dict, Any
import os

class VRPDataGenerator:
    """
    生成不同规模的VRP测试数据集
    
    支持生成：
    1. 小规模数据集（10-20个银行网点）
    2. 中规模数据集（30-50个银行网点）
    3. 大规模数据集（60-100个银行网点）
    """
    
    def __init__(self):
        # 天津市区大致坐标范围
        self.lat_range = (38.8, 39.3)  # 纬度范围
        self.lon_range = (116.8, 117.5)  # 经度范围
        
        # 节点类型权重
        self.depot_ratio = 0.05  # 发车点比例
        self.vault_ratio = 0.1   # 金库比例
        self.bank_ratio = 0.85   # 银行网点比例
        
        # 需求分布参数
        self.min_demand = 1
        self.max_demand = 15
        self.avg_demand = 7
        
    def generate_dataset(self, total_nodes: int, dataset_name: str, seed: int = None):
        """生成指定规模的测试数据集"""
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
        
        print(f"生成{dataset_name}数据集，总节点数: {total_nodes}")
        
        # 计算各类型节点数量
        depot_count = max(1, int(total_nodes * self.depot_ratio))
        vault_count = max(1, int(total_nodes * self.vault_ratio))
        bank_count = total_nodes - depot_count - vault_count
        
        # 生成节点数据
        nodes_data = []
        
        # 生成发车点
        for i in range(depot_count):
            lat, lon = self._generate_coordinates()
            nodes_data.append({
                '类型标识': '发车点',
                '名称': f'发车点{i+1}',
                '经纬度': f'{lon},{lat}',
                '需送出钞箱(S)': 0,
                '需取回钞箱(R)': 0,
                '净变化': 0,
                '开门时刻': '6:00',
                '关门时刻': '20:00',
                '交接分钟': 0
            })
        
        # 生成金库
        for i in range(vault_count):
            lat, lon = self._generate_coordinates()
            nodes_data.append({
                '类型标识': '金库',
                '名称': f'金库{i+1}',
                '经纬度': f'{lon},{lat}',
                '需送出钞箱(S)': 0,
                '需取回钞箱(R)': 0,
                '净变化': 0,
                '开门时刻': '6:00',
                '关门时刻': '20:00',
                '交接分钟': 0
            })
        
        # 生成银行网点
        bank_names = self._generate_bank_names(bank_count)
        for i in range(bank_count):
            lat, lon = self._generate_coordinates()
            # 生成需求（正态分布，确保在合理范围内）
            demand = int(np.random.normal(self.avg_demand, 3))
            demand = max(self.min_demand, min(self.max_demand, demand))
            
            # 随机决定是送出还是取回（70%概率为净送出）
            if random.random() < 0.7:
                send_out = demand + random.randint(0, 5)
                take_back = random.randint(0, demand)
                net_change = -(send_out - take_back)
            else:
                send_out = random.randint(0, demand)
                take_back = demand + random.randint(0, 5)
                net_change = -(send_out - take_back)
            
            nodes_data.append({
                '类型标识': '银行网点',
                '名称': bank_names[i],
                '经纬度': f'{lon},{lat}',
                '需送出钞箱(S)': send_out,
                '需取回钞箱(R)': take_back,
                '净变化': net_change,
                '开门时刻': '6:00',
                '关门时刻': '8:30',
                '交接分钟': 6
            })
        
        # 创建DataFrame
        nodes_df = pd.DataFrame(nodes_data)
        
        # 生成时间矩阵
        times_data = self._generate_time_matrix(nodes_df)
        
        # 保存数据集
        self._save_dataset(nodes_df, times_data, dataset_name)
        
        return nodes_df, times_data
    
    def _generate_coordinates(self) -> Tuple[float, float]:
        """生成随机坐标"""
        lat = random.uniform(self.lat_range[0], self.lat_range[1])
        lon = random.uniform(self.lon_range[0], self.lon_range[1])
        return lat, lon
    
    def _generate_bank_names(self, count: int) -> List[str]:
        """生成银行网点名称"""
        bank_types = [
            '中国工商银行', '中国建设银行', '中国农业银行', '中国银行',
            '交通银行', '招商银行', '中信银行', '光大银行',
            '华夏银行', '民生银行', '广发银行', '平安银行',
            '兴业银行', '浦发银行', '渤海银行', '天津银行'
        ]
        
        branch_types = ['分行', '支行', '营业部', '分理处', '储蓄所']
        
        names = []
        used_names = set()
        
        while len(names) < count:
            bank = random.choice(bank_types)
            branch = random.choice(branch_types)
            district = random.choice(['和平区', '河东区', '河西区', '南开区', '河北区', 
                                   '红桥区', '东丽区', '西青区', '津南区', '北辰区',
                                   '武清区', '宝坻区', '滨海新区', '宁河区', '静海区', '蓟州区'])
            
            name = f'{bank}(天津{district}{branch})'
            
            if name not in used_names:
                names.append(name)
                used_names.add(name)
        
        return names
    
    def _generate_time_matrix(self, nodes_df: pd.DataFrame) -> List[Dict]:
        """生成时间矩阵"""
        times_data = []
        n_nodes = len(nodes_df)
        
        for i in range(n_nodes):
            for j in range(n_nodes):
                if i != j:
                    # 获取坐标
                    coords_i = nodes_df.iloc[i]['经纬度'].split(',')
                    coords_j = nodes_df.iloc[j]['经纬度'].split(',')
                    
                    lat1, lon1 = float(coords_i[0]), float(coords_i[1])
                    lat2, lon2 = float(coords_j[0]), float(coords_j[1])
                    
                    # 计算距离
                    distance = self._haversine_distance(lat1, lon1, lat2, lon2)
                    
                    # 转换为时间（假设市区平均速度30km/h）
                    travel_time = int(distance * 60 / 30)
                    
                    # 添加随机扰动（±20%）
                    travel_time = int(travel_time * random.uniform(0.8, 1.2))
                    travel_time = max(1, travel_time)  # 确保最小时间为1分钟
                    
                    times_data.append({
                        '出发点': nodes_df.iloc[i]['名称'],
                        '目的地': nodes_df.iloc[j]['名称'],
                        '耗时(分钟)': travel_time
                    })
        
        return times_data
    
    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """计算两点间的哈弗辛距离（公里）"""
        R = 6371  # 地球半径（公里）
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c
    
    def _save_dataset(self, nodes_df: pd.DataFrame, times_data: List[Dict], dataset_name: str):
        """保存数据集到文件"""
        # 创建数据集目录
        dataset_dir = f"datasets/{dataset_name}"
        os.makedirs(dataset_dir, exist_ok=True)
        
        # 保存节点数据
        nodes_file = f"{dataset_dir}/nodes.csv"
        nodes_df.to_csv(nodes_file, index=False, encoding='utf-8-sig')
        
        # 保存时间矩阵
        times_df = pd.DataFrame(times_data)
        times_file = f"{dataset_dir}/times.csv"
        times_df.to_csv(times_file, index=False, encoding='utf-8-sig')
        
        print(f"数据集已保存到: {dataset_dir}")
        print(f"节点数: {len(nodes_df)}")
        print(f"发车点数: {len(nodes_df[nodes_df['类型标识'] == '发车点'])}")
        print(f"金库数: {len(nodes_df[nodes_df['类型标识'] == '金库'])}")
        print(f"银行网点数: {len(nodes_df[nodes_df['类型标识'] == '银行网点'])}")
    
    def generate_all_datasets(self):
        """生成所有规模的测试数据集"""
        datasets = [
            (15, "small_15", 42),
            (20, "small_20", 123),
            (35, "medium_35", 456),
            (45, "medium_45", 789),
            (65, "large_65", 1011),
            (85, "large_85", 1213)
        ]
        
        print("开始生成所有测试数据集...")
        for total_nodes, dataset_name, seed in datasets:
            self.generate_dataset(total_nodes, dataset_name, seed)
            print("-" * 50)
        
        print("所有数据集生成完成！")
    
    def generate_extreme_datasets(self):
        """生成极端测试案例"""
        print("生成极端测试案例...")
        
        # 高密度区域测试（所有银行网点集中在小范围内）
        self._generate_high_density_dataset()
        
        # 稀疏分布测试（银行网点分布很分散）
        self._generate_sparse_dataset()
        
        # 高需求测试（所有银行网点需求都很大）
        self._generate_high_demand_dataset()
        
        print("极端测试案例生成完成！")
    
    def _generate_high_density_dataset(self):
        """生成高密度数据集"""
        nodes_data = []
        
        # 发车点和金库
        nodes_data.extend([
            {'类型标识': '发车点', '名称': '发车点1', '经纬度': '117.2,39.1', '需送出钞箱(S)': 0, '需取回钞箱(R)': 0, '净变化': 0, '开门时刻': '6:00', '关门时刻': '20:00', '交接分钟': 0},
            {'类型标识': '金库', '名称': '金库1', '经纬度': '117.21,39.11', '需送出钞箱(S)': 0, '需取回钞箱(R)': 0, '净变化': 0, '开门时刻': '6:00', '关门时刻': '20:00', '交接分钟': 0}
        ])
        
        # 高密度银行网点（在很小的区域内）
        for i in range(30):
            lat = 39.1 + random.uniform(-0.01, 0.01)  # 很小的区域
            lon = 117.2 + random.uniform(-0.01, 0.01)
            demand = random.randint(5, 12)
            
            nodes_data.append({
                '类型标识': '银行网点',
                '名称': f'密集银行{i+1}',
                '经纬度': f'{lon},{lat}',
                '需送出钞箱(S)': demand + random.randint(0, 3),
                '需取回钞箱(R)': random.randint(0, demand),
                '净变化': -(demand + random.randint(0, 3) - random.randint(0, demand)),
                '开门时刻': '6:00',
                '关门时刻': '8:30',
                '交接分钟': 6
            })
        
        nodes_df = pd.DataFrame(nodes_data)
        times_data = self._generate_time_matrix(nodes_df)
        self._save_dataset(nodes_df, times_data, "extreme_dense_32")
    
    def _generate_sparse_dataset(self):
        """生成稀疏数据集"""
        nodes_data = []
        
        # 发车点和金库
        nodes_data.extend([
            {'类型标识': '发车点', '名称': '发车点1', '经纬度': '116.8,38.8', '需送出钞箱(S)': 0, '需取回钞箱(R)': 0, '净变化': 0, '开门时刻': '6:00', '关门时刻': '20:00', '交接分钟': 0},
            {'类型标识': '金库', '名称': '金库1', '经纬度': '117.5,39.3', '需送出钞箱(S)': 0, '需取回钞箱(R)': 0, '净变化': 0, '开门时刻': '6:00', '关门时刻': '20:00', '交接分钟': 0}
        ])
        
        # 稀疏银行网点（分布在整个区域）
        for i in range(25):
            lat = random.uniform(38.8, 39.3)
            lon = random.uniform(116.8, 117.5)
            demand = random.randint(3, 8)
            
            nodes_data.append({
                '类型标识': '银行网点',
                '名称': f'稀疏银行{i+1}',
                '经纬度': f'{lon},{lat}',
                '需送出钞箱(S)': demand + random.randint(0, 2),
                '需取回钞箱(R)': random.randint(0, demand),
                '净变化': -(demand + random.randint(0, 2) - random.randint(0, demand)),
                '开门时刻': '6:00',
                '关门时刻': '8:30',
                '交接分钟': 6
            })
        
        nodes_df = pd.DataFrame(nodes_data)
        times_data = self._generate_time_matrix(nodes_df)
        self._save_dataset(nodes_df, times_data, "extreme_sparse_27")
    
    def _generate_high_demand_dataset(self):
        """生成高需求数据集"""
        nodes_data = []
        
        # 发车点和金库
        nodes_data.extend([
            {'类型标识': '发车点', '名称': '发车点1', '经纬度': '117.2,39.1', '需送出钞箱(S)': 0, '需取回钞箱(R)': 0, '净变化': 0, '开门时刻': '6:00', '关门时刻': '20:00', '交接分钟': 0},
            {'类型标识': '金库', '名称': '金库1', '经纬度': '117.21,39.11', '需送出钞箱(S)': 0, '需取回钞箱(R)': 0, '净变化': 0, '开门时刻': '6:00', '关门时刻': '20:00', '交接分钟': 0}
        ])
        
        # 高需求银行网点
        for i in range(20):
            lat = random.uniform(38.9, 39.2)
            lon = random.uniform(117.0, 117.4)
            demand = random.randint(12, 20)  # 高需求
            
            nodes_data.append({
                '类型标识': '银行网点',
                '名称': f'高需求银行{i+1}',
                '经纬度': f'{lon},{lat}',
                '需送出钞箱(S)': demand + random.randint(0, 5),
                '需取回钞箱(R)': random.randint(0, demand),
                '净变化': -(demand + random.randint(0, 5) - random.randint(0, demand)),
                '开门时刻': '6:00',
                '关门时刻': '8:30',
                '交接分钟': 6
            })
        
        nodes_df = pd.DataFrame(nodes_data)
        times_data = self._generate_time_matrix(nodes_df)
        self._save_dataset(nodes_df, times_data, "extreme_high_demand_22")

def main():
    """主函数"""
    generator = VRPDataGenerator()
    
    # 生成所有标准数据集
    generator.generate_all_datasets()
    
    # 生成极端测试案例
    generator.generate_extreme_datasets()

if __name__ == "__main__":
    main()
