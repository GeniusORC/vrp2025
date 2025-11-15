import pandas as pd
import numpy as np
import math

class DataLoader:
    def __init__(self):
        self.nodes_df = None
        self.times_df = None
        self.distance_matrix = None
        self.node_locations = {}
        self.node_types = {}
        self.node_demands = {}
        self.depot_indices = []
        self.bank_indices = []
        self.vault_indices = []
        
    def load_data(self):
        """加载数据文件"""
        self.nodes_df = pd.read_csv('nodes.csv')
        self.times_df = pd.read_csv('times.csv')
        print("数据加载完成")
        print(f"节点数量: {len(self.nodes_df)}")
        print(f"时间矩阵条目: {len(self.times_df)}")
        
    def calculate_distance_matrix(self):
        """计算距离矩阵"""
        n_nodes = len(self.nodes_df)
        self.distance_matrix = np.zeros((n_nodes, n_nodes))
        
        # 解析经纬度并存储位置信息
        for idx, row in self.nodes_df.iterrows():
            coords = row['经纬度'].split(',')
            lat, lon = float(coords[0]), float(coords[1])
            self.node_locations[idx] = (lat, lon)
            self.node_types[idx] = row['类型标识']
            self.node_demands[idx] = row['净变化']
            
            # 分类节点
            if row['类型标识'] == '发车点':
                self.depot_indices.append(idx)
            elif row['类型标识'] == '金库':
                self.vault_indices.append(idx)
            elif row['类型标识'] == '银行网点':
                self.bank_indices.append(idx)
        
        # 使用时间矩阵填充距离矩阵
        for _, row in self.times_df.iterrows():
            from_node = self._get_node_index_by_name(row['出发点'])
            to_node = self._get_node_index_by_name(row['目的地'])
            if from_node is not None and to_node is not None:
                self.distance_matrix[from_node][to_node] = row['耗时(分钟)']
        
        # 对于没有直接时间数据的路径，使用欧几里得距离估算
        for i in range(n_nodes):
            for j in range(n_nodes):
                if i != j and self.distance_matrix[i][j] == 0:
                    dist = self._haversine_distance(
                        self.node_locations[i][0], self.node_locations[i][1],
                        self.node_locations[j][0], self.node_locations[j][1]
                    )
                    # 假设市区平均速度30km/h，转换为分钟
                    self.distance_matrix[i][j] = dist * 60 / 30
        
        print("距离矩阵计算完成")
        
    def _get_node_index_by_name(self, name):
        """根据名称获取节点索引"""
        for idx, row in self.nodes_df.iterrows():
            if name in row['名称']:
                return idx
        return None
    
    def _haversine_distance(self, lat1, lon1, lat2, lon2):
        """计算两点间的哈弗辛距离（公里）"""
        R = 6371
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c
