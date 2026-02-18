import sys , os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(base_dir)

import time
import tsr
import pem
import lbs
import parser
import partition
import dataset
import networkx as nx
import geopandas as gpd
import pandas as pd
from shapely import Polygon,Point
from datetime import datetime
import json

centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)

suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)


def testRouteMerge(origin,destination,shiftOrigin,shiftDestination,strategy):
    origin = tsr.locationToLocationStr(origin)
    destination = tsr.locationToLocationStr(destination)

    shiftOrigin = tsr.locationToLocationStr(shiftOrigin)
    shiftDestination = tsr.locationToLocationStr(shiftDestination)

    r1 = lbs.get_route_plan(origin=shiftOrigin,destination=shiftDestination,transMode=lbs.transit,strategy=strategy,city="guangzhou")
    r2 = lbs.get_route_plan(origin=origin,destination=shiftOrigin,transMode=lbs.transit,strategy=strategy,city="guangzhou")
    r3 = lbs.get_route_plan(origin=shiftDestination,destination=destination,transMode=lbs.transit,strategy=strategy,city="guangzhou")

    g1 = parser.parse_transit_route_to_digraph(r1)[0]
    g2 = parser.parse_transit_route_to_digraph(r2)[0]
    g3 = parser.parse_transit_route_to_digraph(r3)[0]
    
    mergedGraph = nx.compose_all([g1,g2,g3])
    returnRoute = nx.shortest_path(mergedGraph,origin,destination)

    quality = parser.calculate_route_service_quality_in_diGraph(returnRoute,mergedGraph,lbs.transit)
    return returnRoute,quality
    
def testGridPartition(topLeft,bottomRight,resolution=10):
    rectangleTopLeft = topLeft
    rectangleBottomRight = bottomRight
    rectangleTopRight = (rectangleBottomRight[0],rectangleTopLeft[1])
    rectangleBottomLeft = (rectangleTopLeft[0],rectangleBottomRight[1])
    rectangle = Polygon([rectangleTopLeft,rectangleTopRight,rectangleBottomRight,rectangleBottomLeft,rectangleTopLeft])
    
    gdf = dataset.load_city_gdf(cityName="guangzhou")
    #print(rectangle)
    #print(gdf)
    stops = gpd.sjoin(gdf,gpd.GeoDataFrame(geometry=[rectangle],crs='EPSG:4326'),predicate='within')
    stops.drop(columns=['index_right'],inplace=True)
    #print(stops)
    
    gridsGdf = partition.partition_stops_into_grids(resolution,rectangleTopLeft,rectangleBottomRight,stops)
    return gridsGdf


def testPem(gridsGdf,point,epsilon,k=1,stMin = 0):
    gridGdf = gpd.sjoin(gridsGdf,gpd.GeoDataFrame(geometry=[Point(point)],crs='EPSG:4326'),predicate='contains')
    gridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
    shiftLocations = None
    for row in gridGdf.itertuples():
        #print(row)
        if row[5] >= stMin:
            shiftLocations = row[6]
            break
    #shiftLocations = gridGdf.iloc[0]["stopCollections"]
    kStops = pem.choice(shiftLocations=shiftLocations,origin=point,epsilon=epsilon
                        ,k=k)
    return kStops


def testRoute(gridsGdf,origin,destination,epsilon,k,stMin,strategy):
    originKStops = testPem(gridsGdf,origin,epsilon=epsilon,k=k,stMin=stMin)
    destinationKStops = testPem(gridsGdf,destination,epsilon=epsilon,k=k,stMin=stMin)
    routes = []
    qualities = []
    shiftPairs = []
    for i, shiftOrigin in enumerate(originKStops):
        shiftDestination = destinationKStops[i]
        route, quality = testRouteMerge(origin,destination,(shiftOrigin.x,shiftOrigin.y),(shiftDestination.x,shiftDestination.y),strategy)
        routes.append(route)
        qualities.append(quality)
        shiftPairs.append(f"{shiftOrigin.x},{shiftOrigin.y};{shiftDestination.x},{shiftDestination.y}")
    trueRoute = lbs.get_route_plan(origin=tsr.locationToLocationStr(origin),destination=tsr.locationToLocationStr(destination),transMode=lbs.transit,strategy=strategy,city="guangzhou")
    trueQuality = parser.calculate_json_route_service_quality(trueRoute,lbs.transit)
    returnQuality = qualities[0]
    return routes,qualities,trueQuality,returnQuality,shiftPairs

# =====================================================================
# 新增对比算法 1: Standard Geo-I (传统平面差分隐私)
# 核心思想: 不做任何语义筛选 (跳过 stMin 检查)，直接在全部可行点中加噪
# =====================================================================
def testPem_Standard_GeoI(gridsGdf, point, epsilon, k=1):
    gridGdf = gpd.sjoin(gridsGdf, gpd.GeoDataFrame(geometry=[Point(point)], crs='EPSG:4326'), predicate='contains')
    gridGdf.sort_values(by=["resolutions"], ascending=[False], inplace=True)
    
    # 直接获取该网格内/或分辨率最大的那一层的所有候选点 (无条件信任)
    shiftLocations = gridGdf.iloc[0][6] 
    
    # 使用原始的 epsilon 进行扰动
    kStops = pem.choice(shiftLocations=shiftLocations, origin=point, epsilon=epsilon, k=k)
    return kStops


# =====================================================================
# 新增对比算法 2: Min et al. 2024 (SAGEO-like 语义自适应)
# 严格复现说明:
# SAGEO 的核心是量化当前位置的"语义敏感度"(Semantic Sensitivity)，
# 并通过连续函数动态折扣隐私预算。敏感度越高，分配的实际 epsilon 越小(噪声越大)。
# 我们使用网格内 POI 的种类数(row[5])作为语义多样性的表征，
# 利用对数平滑函数计算连续的敏感度得分，严格对齐其数学思想。
# =====================================================================
def testPem_SAGEO(gridsGdf, point, epsilon, k=1):
    gridGdf = gpd.sjoin(gridsGdf, gpd.GeoDataFrame(geometry=[Point(point)], crs='EPSG:4326'), predicate='contains')
    gridGdf.sort_values(by=["resolutions"], ascending=[False], inplace=True)
    
    shiftLocations = gridGdf.iloc[0][6] 
    poi_types_count = gridGdf.iloc[0][5] # row[5] 对应当前区域的 POI 类型数量 (语义丰富度)
    
    # 1. 计算语义敏感度 (Semantic Sensitivity Score)
    # 使用 ln(x+1) 进行平滑处理，防止由于 POI 数量过大导致预算衰减到底
    sensitivity_score = math.log(poi_types_count + 1) if poi_types_count > 0 else 0
    
    # 2. 连续折扣隐私预算
    # 公式: epsilon' = epsilon / (1 + alpha * sensitivity)
    # alpha 是调节因子，模拟论文中对敏感度的重视程度(设为 0.5 保证适度衰减)
    alpha = 0.5 
    discount_factor = 1.0 / (1.0 + alpha * sensitivity_score)
    
    epsilon_prime = epsilon * discount_factor
    
    # 极端情况兜底：保证 DP 机制有效
    if epsilon_prime < 0.01:
        epsilon_prime = 0.01
        
    # 使用严格打折后的 epsilon_prime 进行扰动
    kStops = pem.choice(shiftLocations=shiftLocations, origin=point, epsilon=epsilon_prime, k=k)
    return kStops

# =====================================================================
# 修改路由测试函数，使其支持传入不同的 pem_func (服务于对比算法)
# =====================================================================
def testRoute_Baselines(gridsGdf, origin, destination, epsilon, k, strategy, pem_func):
    originKStops = pem_func(gridsGdf, origin, epsilon=epsilon, k=k)
    destinationKStops = pem_func(gridsGdf, destination, epsilon=epsilon, k=k)
    routes = []
    qualities = []
    shiftPairs = []
    for i, shiftOrigin in enumerate(originKStops):
        shiftDestination = destinationKStops[i]
        route, quality = testRouteMerge(origin, destination, (shiftOrigin.x, shiftOrigin.y), (shiftDestination.x, shiftDestination.y), strategy)
        routes.append(route)
        qualities.append(quality)
        shiftPairs.append(f"{shiftOrigin.x},{shiftOrigin.y};{shiftDestination.x},{shiftDestination.y}")
    
    trueRoute = lbs.get_route_plan(origin=tsr.locationToLocationStr(origin), destination=tsr.locationToLocationStr(destination), transMode=lbs.transit, strategy=strategy, city="guangzhou")
    trueQuality = parser.calculate_json_route_service_quality(trueRoute, lbs.transit)
    returnQuality = qualities[0]
    return routes, qualities, trueQuality, returnQuality, shiftPairs


area = "suburb"
strategys = [lbs.lowestCostTransitStrategy,lbs.leastTransferTransitStrategy,lbs.fasterTransitStrategy]
topLeft = suburbTopLeft
bottomRight = suburbBottomRight
dt =  pd.read_csv(f'/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_{area}_pairs.csv')
rows, _ = dt.shape
calTimes = []

# --- 按照要求修改的 epsilon 范围 ---
epsilon_list = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]

# --- 1. 运行原有的 FMSR 方法 ---
for epsilon in epsilon_list:
    for stMin in [10]:
        index = 0
        strategy = strategys[2]
        resultsSavePath = f'/root/autodl-tmp/RLSM/RLSM/results/v_guangzhou_{area}_pairs_k={1}_epsilon={epsilon}_stMin={stMin}_strategy={strategy}results.txt'
        gridsGdf = testGridPartition(topLeft,bottomRight)
        with open(resultsSavePath,'w') as f:
            for row in dt.itertuples():
                startTime = time.perf_counter()
                processStartTime1 = time.process_time()
                originPair = row.origin.split(',')
                destinationPair = row.destination.split(',')
                origin = (float(originPair[0]),float(originPair[1]))
                destination = (float(destinationPair[0]),float(destinationPair[1]))
                routes,qualities,trueQuality,returnQuality,shiftPairs = testRoute(gridsGdf,origin,destination,epsilon,1,stMin=stMin,strategy=strategy)
                processEndTime1 = time.process_time()
                endTime = time.perf_counter()
                saveDict = {
                    "index":index,
                    "origin":origin,
                    "destination":destination,
                    "trueQuality":trueQuality,
                    "returnQuality":returnQuality,
                    "routes":routes,
                    "qualities":qualities,
                    "shiftPairs":shiftPairs,
                    "processTime":processStartTime1-processEndTime1,
                    "time":endTime-startTime
                }
                f.write(json.dumps(saveDict)+'\n')
                index += 1
                print(f"[FMSR] area:{area},epsilon:{epsilon},k:{1},stMin:{stMin},index:{index},strategy:{strategy} saved")       


# --- 2. 运行新增的 Baselines ---
baselines = {
    "Standard_GeoI": testPem_Standard_GeoI,
    "SAGEO": testPem_SAGEO
}

for epsilon in epsilon_list:
    for baseline_name, pem_func in baselines.items():
        index = 0
        strategy = strategys[2]
        # 文件名带上 baseline 的名字以作区分
        resultsSavePath = f'/root/autodl-tmp/RLSM/RLSM/results/baseline_{baseline_name}_{area}_k=1_epsilon={epsilon}_strategy={strategy}results.txt'
        gridsGdf = testGridPartition(topLeft, bottomRight)
        
        with open(resultsSavePath, 'w') as f:
            for row in dt.itertuples():
                startTime = time.perf_counter()
                processStartTime1 = time.process_time()
                originPair = row.origin.split(',')
                destinationPair = row.destination.split(',')
                origin = (float(originPair[0]), float(originPair[1]))
                destination = (float(destinationPair[0]), float(destinationPair[1]))
                
                # 调用对应的 Baseline 路线测试方法
                routes, qualities, trueQuality, returnQuality, shiftPairs = testRoute_Baselines(
                    gridsGdf, origin, destination, epsilon, 1, strategy, pem_func
                )
                
                processEndTime1 = time.process_time()
                endTime = time.perf_counter()
                saveDict = {
                    "index": index,
                    "origin": origin,
                    "destination": destination,
                    "trueQuality": trueQuality,
                    "returnQuality": returnQuality,
                    "routes": routes,
                    "qualities": qualities,
                    "shiftPairs": shiftPairs,
                    "processTime": processStartTime1 - processEndTime1,
                    "time": endTime - startTime
                }
                f.write(json.dumps(saveDict) + '\n')
                index += 1
                print(f"[{baseline_name}] area:{area}, epsilon:{epsilon}, index:{index}, strategy:{strategy} saved.")


#origin = (113.33086,23.13247)
#destination = (113.34232,23.146095)
#shiftOrigin = (113.32409,23.133465)
#shiftDestination = (113.34963,23.14493)
#testRouteMerge(origin=origin,destination=destination,shiftOrigin=shiftOrigin,shiftDestination=shiftDestination)
#testPem(testGridPartition())