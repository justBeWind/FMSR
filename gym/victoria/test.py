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

area = "suburb"
strategys = [lbs.lowestCostTransitStrategy,lbs.leastTransferTransitStrategy,lbs.fasterTransitStrategy]
topLeft = suburbTopLeft
bottomRight = suburbBottomRight
dt =  pd.read_csv(f'/home/idagoras/code/RLSM/dataset/guangzhou_{area}_pairs.csv')
rows, _ = dt.shape
calTimes = []
for epsilon in [8]:
    for stMin in [10]:
        index = 0
        strategy = strategys[2]
        resultsSavePath = f'/home/idagoras/code/RLSM/results/v_guangzhou_{area}_pairs_k={1}_epsilon={epsilon}_stMin={stMin}_strategy={strategy}results.txt'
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
                print(f"area:{area},epsilon:{epsilon},k:{1},stMin:{stMin},index:{index},strategy:{strategy} saved")       


#origin = (113.33086,23.13247)
#destination = (113.34232,23.146095)
#shiftOrigin = (113.32409,23.133465)
#shiftDestination = (113.34963,23.14493)
#testRouteMerge(origin=origin,destination=destination,shiftOrigin=shiftOrigin,shiftDestination=shiftDestination)
#testPem(testGridPartition())
