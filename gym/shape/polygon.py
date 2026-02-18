import sys , os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(base_dir)

from shapely import LineString, MultiPoint, normalize, Point
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
import geopandas as gpd
import numpy as np
import pandas as pd
import math

semTags = ["aerialway","aeroway","amenity","barrier","boundary","building","craft","emergency","geological","healthcare","highway","historic","landuse","leisure",
                        "man_made","military","natural","office","place","power","public_transport","railway","route","shop","sport","telecom","tourism","waterway","water"]

# 裁剪区域
def clip_area(gdf, boundary):
    boundary = [boundary[0],boundary[2],boundary[1],boundary[3]]
    return gpd.clip(gdf,boundary)
# 计算最小覆盖圆
def minimum_bounding_circle(polygons):
    all_points = []
    for polygon in polygons:
        all_points.extend(polygon.exterior.coords)
    center = Point(sum(p[0] for p in all_points) / len(all_points), sum(p[1] for p in all_points) / len(all_points))
    radius = max(center.distance(Point(p)) for p in all_points)
    return center.buffer(radius)

# 合并相连通的多边形
def merge_connected_polygons(polygons):
    multi_polygon = MultiPolygon(polygons)
    merged_polygon = unary_union(multi_polygon)
    return merged_polygon

def __extract_semantic_tags__(dt):
    tags = str(dt["other_tags"])
    osm_tags = []
    if len(tags) > 0:
        tgs = tags.split(",")
        for tg in tgs:
            tg_pair = tg.split("=>")
            if tg_pair[0][1:-1] in semTags:
                osm_tags.append(tg_pair[0][1:-1]+"="+tg_pair[1][1:-1])
    return osm_tags

def osm_load_data(path):
        gdf = gpd.read_file(path,layer='points')
        # 反转osm数据中的经纬度
        gdf['geometry'] = gdf['geometry'].apply(lambda p: Point(p.y,p.x))
        # 删除无用数据列
        drop_columns = ['barrier','highway','ref','address','is_in','place','man_made','name']
        gdf = gdf.drop(columns=drop_columns)
        # 提取osm标签
        gdf['osm_tag_pairs'] = gdf.apply(__extract_semantic_tags__, axis=1)
        gdf['osm_tag_pairs_length'] = gdf['osm_tag_pairs'].apply(len)
        # 删除没有标签的数据
        gdf = gdf.query("osm_tag_pairs_length > 0")
        return gdf
        
# 计算坐标点位于的 cell 
def get_cell_indexes(points, cells) -> list[int]:
    res = gpd.sjoin(cells,gpd.GeoDataFrame(geometry=points,crs='EPSG:4326'),predicate='contains').index
    return res.to_list()

def get_road(point:Point, cells:gpd.GeoDataFrame,wayNodeGdf:gpd.GeoDataFrame,wayGdf:gpd.GeoDataFrame)->gpd.GeoSeries:
    cell_index = get_cell_indexes(points=[point],cells=cells)[0]
    cell = cells.iloc[cell_index]
    cell_vertice = gpd.sjoin(wayNodeGdf,gpd.GeoDataFrame(geometry=[cell['geometry']],crs='EPSG:4326'),predicate='within')
    cell_vertice = cell_vertice.drop(columns=['index_right'])
    road_intersections:gpd.GeoDataFrame = gpd.sjoin(wayGdf,cell_vertice,predicate='intersects')
    random_index = np.random.choice(road_intersections.index)
    return wayGdf.iloc[random_index]

def cell_average_sem_distance(osm,semanticTree):
    if osm.empty or osm.shape[0] == 1:
        return 0.0
    osm_tags = []
    for tags in osm['osm_tag_pairs']:
        osm_tags.append(tags)
    total_sems = 0
    for i in range(len(osm_tags)):
        for osm_tag_pair in osm_tags[i]:
            for j in range(i+1, len(osm_tags)):
                for osm_tag_pair_1 in osm_tags[j]:
                    sim = semanticTree.get_similiarity(osm_tag_pair,osm_tag_pair_1)
                    if sim is not None:
                        total_sems += sim
    return float(total_sems)/float(math.factorial(osm.shape[0] - 1))

# 计算语义标签种类
def osm_tags_num(osm):
        osm_tags = []
        for tags in osm['osm_tag_pairs']:
            osm_tags.append(tags)
        osm_tag_pairs = []
        for i in range(len(osm_tags)):
            for osm_tag_pair in osm_tags[i]:
                if osm_tag_pair not in osm_tag_pairs:
                    osm_tag_pairs.append(osm_tag_pair)
        return len(osm_tag_pairs)

def get_road_length(road):
    if isinstance(road,(pd.Series,gpd.GeoSeries)):
        road = gpd.GeoDataFrame(geometry=[LineString([(y,x) for x,y in road['geometry'].coords])],crs='EPSG:4326')
        roadUtm = road.to_crs('EPSG:32650')
        return roadUtm['geometry'].length[0]
    if isinstance(road,LineString):
        road = gpd.GeoDataFrame(geometry=[LineString([(y,x) for x,y in road.coords])],crs='EPSG:4326')
        roadUtm = road.to_crs('EPSG:32650')
        return roadUtm['geometry'].length[0]
    return None

def get_road_cells(point:Point, cells:gpd.GeoDataFrame,wayNodeGdf:gpd.GeoDataFrame,wayGdf:gpd.GeoDataFrame,maxinumLength=2000):
        road = get_road(point=point,cells=cells,wayNodeGdf=wayNodeGdf,wayGdf=wayGdf)
        # 拆分成点
        road_points = [Point(coord) for coord in road['geometry'].coords]
        res = []
        # 超出最大采样道路长度
        roadLength = get_road_length(road)
        
        if roadLength > maxinumLength:
            # 找到位置点所处维诺单元的中心点，该点必定在road上
            cell_index = get_cell_indexes(point=[point],cells=cells)[0]
            cell = cells.iloc[cell_index]
            cell_vertice = gpd.sjoin(wayNodeGdf,gpd.GeoDataFrame(geometry=[cell['geometry']],crs='EPSG:4326'),predicate='within').reset_index()
            cell_vertice_point = cell_vertice.iloc[0]['geometry']
            print(Point(cell_vertice_point))
            indice = np.where(np.array(road_points) == cell_vertice_point)[0][0]
            # 从中心点开始采样
            left = indice
            right = indice
            steps = np.array([-1,1])
            while True:
                step = np.random.choice(steps)
                if step == -1:
                    if left > 0:
                        if get_road_length(LineString(road_points[left-1:right+1])) > maxinumLength:
                            break
                        else:
                            left -= 1
                else:
                    if right < len(road_points)-1 :
                        if get_road_length(LineString(road_points[left:right+2])) > maxinumLength:
                            break
                        else:
                            right += 1
            res = get_cell_indexes([road_points[i] for i in range(left,right+1)],cells=cells)
        else:
            res = get_cell_indexes(road_points,cells=cells)
        return res

def reverse_xy_of_polygons(gdf):
    gdf['geometry'] = gdf['geometry'].apply(lambda p: Polygon([(y,x) for x,y in p.exterior.coords]))
    return gdf

'''
wayPath = '/home/idagoras/code/MapService/广州_osm/广州_osm_ways.shp'
wayNodePath = '/home/idagoras/code/MapService/广州_osm/广州_osm_points.shp'
osmPath = '/home/idagoras/code/MapService/map.osm'

semTree = st.XmlSemTree("/root/autodl-tmp/RLSM/RLSM/gym/sem/semantic_tree.xml")
semTags = semTree.get_sem_tags()

wayGdf = vi.LoadGeoDataFrame(wayPath)
wayNodeGdf = vi.LoadGeoDataFrame(wayNodePath)
osmGdf = osm_load_data(osmPath)
voronoiGdf = vi.voronoi_finite_polygons_2d(wayNodeGdf)


p = Point(23.1677812,113.2452644)
#23.1677812°东 113.2452644°北

# test find cell index
cellIndex = get_cell_indexes([p], voronoiGdf)[0]
print(cellIndex)

# test find road
print(get_road(p,voronoiGdf,wayGdf=wayGdf,wayNodeGdf=wayNodeGdf))

# test computation of osm sem distance and number of tags  
osmCell = gpd.sjoin(osmGdf,gpd.GeoDataFrame(geometry=[voronoiGdf.iloc[cellIndex]['geometry']],crs='EPSG:4326'),predicate='within')
print(osmCell)
print(cell_average_sem_distance(osmCell,semTree))
print(osm_tags_num(osmCell))

# test find road cells
roadCells = get_road_cells(p,voronoiGdf,wayGdf=wayGdf,wayNodeGdf=wayNodeGdf)
print(roadCells)

# test mininum circle area
wgs84RoadCells = gpd.GeoDataFrame(geometry=voronoiGdf.iloc[roadCells]['geometry'],crs='EPSG:4326')
utmRoadCells = reverse_xy_of_polygons(wgs84RoadCells).to_crs('EPSG:32650')
#mergedPolygons = merge_connected_polygons()
#print(mergedPolygons)
print(minimum_bounding_circle(utmRoadCells['geometry'].to_list()).area)
'''