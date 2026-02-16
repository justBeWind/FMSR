import sys , os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(base_dir)

import gymnasium as gym
import numpy as np
from typing import Optional
from gymnasium import spaces
import geopandas as gpd
import shape.voronoi as voronoi
from sem.semTree import XmlSemTree
from shapely import LineString, MultiPoint, normalize, Point, Polygon
import shape.polygon as plg

def LoadGeoDataFrame(path:str) -> gpd.GeoDataFrame | None:
    try:
        gdf = gpd.read_file(path)
        return gdf
    except Exception as e:
        print(f"Error: load GeoDataFrame from file failed! {e}")
    return None



# 优化目标：平均语义距离，语义种类，最小覆盖旋转矩阵大小
# osmPath: osm 兴趣点文件路径
# wayNodePath: 道路顶点文件路径
# wayPath: 道路文件路径
# semPath: 语义树文件路径
# boundary_polygon: 边界多边形
# location: 初始位置
# minimum_sem_types_k: 最小语义种类
# minimum_sem_average_distances: 最小语义距离
# maximum_road_extract_distance: 最大道路提取距离
# weights: 奖励权重
class ContinuousGeoEnv(gym.Env):
    def __init__(self, 
                osmPath, 
                wayNodePath,
                wayPath, 
                semPath,
                minimum_sem_types_k, 
                minimum_sem_average_distances,
                maximum_road_extract_distance,
                weights):
        super(ContinuousGeoEnv, self).__init__()
        
        self.k = minimum_sem_types_k
        self.d = minimum_sem_average_distances
        self.dis = maximum_road_extract_distance
        self.weights = weights
        self.boundary = [23.11905,23.12951,113.25404,113.26570]
        
        self.length_queue = []
        self.return_queue = []
            
        # 加载语义树
        self.semanticTree = XmlSemTree(semPath)
        # 设置有效语义标签
        self.sem_tags = self.semanticTree.get_sem_tags()
        # 加载osm数据
        self.osmGdf = plg.clip_area(plg.osm_load_data(path=osmPath),boundary=self.boundary)
        # 加载道路数据
        self.wayGdf = LoadGeoDataFrame(wayPath)
        # 加载道路顶点数据
        self.wayNodeGdf = LoadGeoDataFrame(wayNodePath)
        self.wayNodeGdf = plg.clip_area(self.wayNodeGdf,boundary=self.boundary)
        # 生成voronoi cell
        self.voronoiGdf = voronoi.voronoi_finite_polygons_2d(self.wayNodeGdf)
        
        # 定义动作空间：两个连续动作
        self.action_space = spaces.Discrete(self.voronoiGdf.index.stop - self.voronoiGdf.index.start,start=self.voronoiGdf.index.start)
        print(self.voronoiGdf.index)
        
        # 定义状态空间
        self.observation_space = spaces.Discrete(self.voronoiGdf.index.stop - self.voronoiGdf.index.start,start=self.voronoiGdf.index.start)
        
        
    # 初始化状态
    def __get_inital_state__(self,p):
        cellIndex = plg.get_cell_indexes([p], self.voronoiGdf)[0]
        #roadCellsIndexes = plg.get_road_cells(p,self.voronoiGdf,self.wayNodeGdf,self.wayGdf,self.dis) 
        wgs84WayCellsGdf = gpd.GeoDataFrame(geometry=[self.voronoiGdf.iloc[cellIndex]['geometry']],crs='EPSG:4326')
        utmWayCellsGdf = plg.reverse_xy_of_polygons(wgs84WayCellsGdf).to_crs('EPSG:32650')
        # 计算最小覆盖圆
        minCircleArea = plg.minimum_bounding_circle(utmWayCellsGdf['geometry'].to_list()).area
        # 计算平均语义距离
        osmCellsGdf = gpd.sjoin(self.osmGdf,gpd.GeoDataFrame(geometry=[self.voronoiGdf.iloc[cellIndex]['geometry']],crs='EPSG:4326'),predicate='within')
        #averageSemDistance = plg.cell_average_sem_distance(osmCellsGdf,self.semanticTree)
        # 计算语义标签种类
        semTagsNum = plg.osm_tags_num(osmCellsGdf)
        self.steps = 0
        self.promoted_cells = [cellIndex]
        self.minCircleArea = minCircleArea
        #self.averageSemDistance = averageSemDistance
        self.semTagsNum = semTagsNum
        self.value = self.__calculate_value__([minCircleArea,semTagsNum])
        self.rewards = 0.0
        return cellIndex
            
    # 根据状态计算奖励    
    def __calculate_multi_objective_reward__(self):
        # 计算最小覆盖圆
        wgs84WayCellsGdf = gpd.GeoDataFrame(geometry=self.voronoiGdf.iloc[self.promoted_cells]['geometry'],crs='EPSG:4326')
        utmWayCellsGdf = plg.reverse_xy_of_polygons(wgs84WayCellsGdf).to_crs('EPSG:32650')
        minCircleArea = plg.minimum_bounding_circle(utmWayCellsGdf['geometry'].to_list()).area
        # 计算平均语义距离
        osmCellsGdf = gpd.sjoin(self.osmGdf,gpd.GeoDataFrame(geometry=self.voronoiGdf.iloc[self.promoted_cells]['geometry'],crs='EPSG:4326'),predicate='within')
        # averageSemDistance = plg.cell_average_sem_distance(osmCellsGdf,self.semanticTree)
        # 计算语义标签种类
        semTagsNum = plg.osm_tags_num(osmCellsGdf)
        
        rewards = [minCircleArea,semTagsNum]
        self.minCircleArea = minCircleArea
        #self.averageSemDistance = averageSemDistance
        self.semTagsNum = semTagsNum
        new_val = self.__calculate_value__(rewards=rewards)
        reward = new_val - self.value
        self.value = new_val
        return reward
    
    # 计算加权奖励
    def __calculate_value__(self,rewards):
        minCircleArea = -rewards[0] + 500*500*np.pi
        #averageSemDistance = 0 if rewards[1] < self.d else rewards[1] - self.d + 1
        semTagsNum = 0 if rewards[1] < self.k else rewards[1] - self.k + 1
        rewards = [minCircleArea,semTagsNum]
        return sum(r * w for r, w in zip(rewards, self.weights))
    
    # 重置环境的状态
    def reset(self,seed: Optional[int] = None, options: Optional[dict] = None):
        super().reset(seed=seed)
        p = Point(np.random.uniform(self.boundary[0],self.boundary[1]),np.random.uniform(self.boundary[2],self.boundary[3]))
        self.state = self.__get_inital_state__(p=p)
        return self.state,{}

    # 返回新的观察值、奖励、terminated标志、truncated标志和信息字典。
    def step(self, action):
        reward = 0.0
        if action not in self.promoted_cells:
            self.promoted_cells = np.append(self.promoted_cells, action)
            self.state = action
            reward = self.__calculate_multi_objective_reward__()
        else:
            reward = 0
        
        self.steps += 1
        self.rewards += reward
        terminated = self.minCircleArea <= 500*500*np.pi  and self.semTagsNum >= self.k
        truncated = self.steps > 100 or self.minCircleArea > 500*500*np.pi
        if terminated or truncated:
            self.return_queue.append(self.rewards)
            self.length_queue.append(self.steps)
        return self.state, reward, terminated, truncated, {'cells':self.promoted_cells}

    
    

