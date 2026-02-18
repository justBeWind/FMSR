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
import pw

centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)

suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)


sensitiveLevelDict = {
    "科教文化服务;学校;高等院校":1,
    "医疗保健服务;综合医院;综合医院":2,
    "生活服务;美容美发店;美容美发店":3,
}

levelCoefficientsDict = {
    1:8,
    2:4,
    3:1,
}


def testRouteMerge(origin,destination,shiftOrigin,shiftDestination,strategy,transMode):
    origin = tsr.locationToLocationStr(origin)
    destination = tsr.locationToLocationStr(destination)

    shiftOrigin = tsr.locationToLocationStr(shiftOrigin)
    shiftDestination = tsr.locationToLocationStr(shiftDestination)

    r1 = lbs.get_route_plan(origin=shiftOrigin,destination=shiftDestination,transMode=transMode,strategy=strategy,city="guangzhou")
    r2 = lbs.get_route_plan(origin=origin,destination=shiftOrigin,transMode=transMode,strategy=strategy,city="guangzhou")
    r3 = lbs.get_route_plan(origin=shiftDestination,destination=destination,transMode=transMode,strategy=strategy,city="guangzhou")

    g1 = None
    g2 = None
    g3 = None
    if transMode in [lbs.driving,lbs.walking]:
        g1 = parser.parse_free_route_to_digraph(r1)[0]
        g2 = parser.parse_free_route_to_digraph(r2)[0]
        g3 = parser.parse_free_route_to_digraph(r3)[0]
    elif transMode == lbs.transit :
        g1 = parser.parse_transit_route_to_digraph(r1)[0]
        g2 = parser.parse_transit_route_to_digraph(r2)[0]
        g3 = parser.parse_transit_route_to_digraph(r3)[0]
    elif transMode == lbs.bicycling:
        g1 = parser.parse_bicycling_route_to_digraph(r1)[0]
        g2 = parser.parse_bicycling_route_to_digraph(r2)[0]
        g3 = parser.parse_bicycling_route_to_digraph(r3)[0]
    
    mergedGraph = nx.compose_all([g1,g2,g3])
    returnRoute = nx.shortest_path(mergedGraph,origin,destination)

    quality = parser.calculate_route_service_quality_in_diGraph(returnRoute,mergedGraph,transMode)
    
    #trueRoute = lbs.get_route_plan(origin=origin,destination=destination,transMode=lbs.transit,strategy=lbs.fasterTransitStrategy,city="guangzhou")
    #print(parser.calculate_json_route_service_quality(trueRoute,lbs.transit))
    return returnRoute,quality
    
def testGridPartition(topleft,bottomright,gdf):
    rectangleTopLeft = topleft
    rectangleBottomRight = bottomright    
    gridsGdf = partition.partition_pois_into_grids(15,rectangleTopLeft,rectangleBottomRight,gdf)
    return gridsGdf


def testPem(transitGridsGdf,poisGridsGdf,point,epsilon,k,l,poisMin,privacyWeightDict):
    transitGridGdf = gpd.sjoin(transitGridsGdf,gpd.GeoDataFrame(geometry=[Point(point)],crs='EPSG:4326'),predicate='contains')
    transitGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
    poisGridGdf = gpd.sjoin(poisGridsGdf,gpd.GeoDataFrame(geometry=[Point(point)],crs='EPSG:4326'),predicate='contains')
    poisGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
    shiftLocations = None
    semTypesCollections = None
    
    semCounts = []
    semTypesList = []
    for row in poisGridGdf.itertuples():
        semCounts.append(row.semTypesCount)
        semTypesList.append(row.semTypesCollections)
                
    poisCounts = []
    poisList = []
    for row in transitGridGdf.itertuples():    
        poisCounts.append(row.poisCount)
        poisList.append(row.poisCollections)
                
    index = 0
    for row in transitGridGdf.itertuples():
        if poisCounts[index] >= poisMin and semCounts[index] >= l:
            shiftLocations = poisList[index]
            semTypesCollections = semTypesList[index]
            break
        index += 1
        
    for semTypes in semTypesCollections:
        for sensType , _ in privacyWeightDict.items():
            index = semTypes.find(sensType)
            if index == 0:
                epsilon -= privacyWeightDict[sensType]   
    
    #print(epsilon)
    kPois = pem.choice(shiftLocations=shiftLocations,origin=point,epsilon=epsilon/k
                        ,k=k)
    return kPois


def testRoute(origin,destination,epsilon,l,k,poisMin,gdf,transMode,strategy,transitGridsGdf,poisGridsGdf,privacyWeightDict):
    originKStops = testPem(transitGridsGdf,poisGridsGdf,origin,epsilon=epsilon,k=k,l=l,poisMin=poisMin,privacyWeightDict=privacyWeightDict)
    destinationKStops = testPem(transitGridsGdf,poisGridsGdf,destination,epsilon=epsilon,k=k,l=l,poisMin=poisMin,privacyWeightDict=privacyWeightDict)
    routes = []
    qualities = []
    shiftPairs = []
    for i, shiftOrigin in enumerate(originKStops):
        shiftDestination = destinationKStops[i]
        route, quality = testRouteMerge(origin,destination,(shiftOrigin.x,shiftOrigin.y),(shiftDestination.x,shiftDestination.y),strategy,transMode)
        routes.append(route)
        qualities.append(quality)
        shiftPairs.append(f"{shiftOrigin.x},{shiftOrigin.y};{shiftDestination.x},{shiftDestination.y}")
    trueRoute = lbs.get_route_plan(origin=tsr.locationToLocationStr(origin),destination=tsr.locationToLocationStr(destination),transMode=transMode,strategy=strategy,city="guangzhou")
    trueQuality = parser.calculate_json_route_service_quality(trueRoute,transMode)
    returnQuality = None
    for quality in qualities:
        if returnQuality is None or quality['duration'] < returnQuality['duration']:
            returnQuality = quality
    return routes,qualities,trueQuality,returnQuality,shiftPairs
    #print(trueQuality)
    #print(returnQuality)
    
#testRoute()


#print(testGridPartition())

area = "centre"

dt =  pd.read_csv(f'/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_{area}_pois_pairs.csv')
poisGdf = dataset.load_city_pois_gdf("guangzhou",area)
transitsGdf = dataset.load_city_transits_gdf("guangzhou",area)
rows, _ = dt.shape
transMode = lbs.driving
tp = "driving"
strategy = lbs.commonFasterDrivingStrategy
topLeft = centreTopLeft
bottomRight = centreBottomRight

maxRows = [[200],[200],[200],[200],[200],[200]]
for ki,k in enumerate([1,5,6]):
    for ei,epsilon in enumerate([4]):
        for l in [10]:
            for poisMin in [10]:
                resultsSavePath = f'/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_{area}_pois_pairs_k={k}_epsilon={epsilon}_poisMin={poisMin}_l={l}_{tp}_results.txt'
                index = 0 
                maxIndex = maxRows[ki][ei]
                transGridsGdf = testGridPartition(topLeft,bottomRight,transitsGdf)
                poisGridsGdf = testGridPartition(topLeft,bottomRight,poisGdf)
                privacyWeightDict = pw.calculatePrivacyWeightDict(sensitiveLevelDict,levelCoefficientsDict,poisGdf,epsilon)
                #print(privacyWeightDict)
                with open(resultsSavePath,'w') as f:
                    for row in dt.itertuples():
                        if index >= maxIndex:
                            break
                        processStartTime = time.process_time()
                        perfStartTime = time.perf_counter()
                
                        originPair = row.origin.split(',')
                        destinationPair = row.destination.split(',')
                        origin = (float(originPair[0]),float(originPair[1]))
                        destination = (float(destinationPair[0]),float(destinationPair[1]))
                        routes,qualities,trueQuality,returnQuality,shiftPairs = testRoute(origin,destination,epsilon,l,k,poisMin,poisGdf,transMode,strategy,transGridsGdf,poisGridsGdf,privacyWeightDict)
                        perfEndTime = time.perf_counter()
                        processEndTime = time.process_time()
                
                
                        perTimes = perfEndTime - perfStartTime
                        processTimes = processEndTime - processStartTime
                        saveDict = {
                            "index":index,
                            "origin":origin,
                            "destination":destination,
                            "trueQuality":trueQuality,
                            "returnQuality":returnQuality,
                            "routes":routes,
                            "qualities":qualities,
                            "shiftPairs":shiftPairs,
                            "perTimes":perTimes,
                            "processTimes":processTimes
                        }
                        f.write(json.dumps(saveDict)+'\n')
                        index += 1
                        print(f"area:{area},epsilon:{epsilon},k:{k},l:{l},poisMin:{poisMin},index:{index},tp:{tp} saved")     