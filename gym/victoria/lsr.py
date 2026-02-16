import partition
import pem
import lbs
import parser
import networkx as nx
import dataset
from collections import defaultdict

def locationToLocationStr(location):
    return f"{location[0]},{location[1]}"

def get_grids_index(resolution,rectangleTopLeft,rectangleBottomRight,location):
    lonStepDis = (rectangleBottomRight[0] - rectangleTopLeft[0])/resolution
    latStepDis = (rectangleTopLeft[1] - rectangleBottomRight[1])/resolution
    
    lonStep = location[0]//lonStepDis
    latStep = location[1]//latStepDis
    
    return [(rectangleTopLeft[0]+lonStep*lonStepDis,rectangleTopLeft[1]-latStep*latStepDis),((rectangleTopLeft[0]+(lonStep+1)*lonStepDis,rectangleTopLeft[1]-(latStep+1)*latStepDis))]
    
def build_personalized_sensitive_location_semantic_tree(levelCoefficientsDict,sensitiveDict,delta,gdf):
    sensitiveCountDict = defaultdict(int)
    for dt in gdf:
        location = (dt['geometry'].x,dt['geometry'].y)
        if location in sensitiveDict.keys():
            sensitiveCountDict[location] = sensitiveDict[location] + 1
        for tag in dt['osm_tag_pairs']:
            if tag in sensitiveDict.keys():
                sensitiveCountDict[tag] = sensitiveCountDict[tag] + 1
    levelsCountDict = defaultdict(int)
    for key, count in sensitiveCountDict.items():
        levelsCountDict[sensitiveDict[key]] = levelsCountDict[sensitiveDict[key]] + count

    totalCoefficient = 0
    for level, coefficient in levelCoefficientsDict.items():
        totalCoefficient += levelsCountDict[level] * coefficient
    
    unitMass = delta/totalCoefficient
    sensitiveWeights = []
    for dt in gdf:
        sensitiveWeight = 0
        location = (dt['geometry'].x,dt['geometry'].y)
        if location in sensitiveDict.keys():
            sensitiveWeight += unitMass * levelCoefficientsDict[sensitiveDict[location]]
        for tag in dt['osm_tag_pairs']:
            if tag in sensitiveDict.keys():
                sensitiveWeight += unitMass * levelCoefficientsDict[sensitiveDict[tag]]
        sensitiveWeights.append(sensitiveWeight)
    gdf["sensitiveWeight"] = sensitiveWeights
    return gdf

def retrieve_shift_stops(location, maxResolution,stMin,l,rectangleTopLeft,rectangleBottomRight,stopsGdf,poisGdf):
    gridsGdf = partition.partition_stops_into_grids(maxResolution,rectangleTopLeft,rectangleBottomRight,stopsGdf)
    poiGridsGdf = partition.partition_POIs_into_grids(maxResolution,rectangleTopLeft,rectangleBottomRight,poisGdf)
    for resolution in range(maxResolution,0,-1):
        gridIndex = get_grids_index(resolution,rectangleTopLeft,rectangleBottomRight,location)
        gridGdf = gridsGdf[gridsGdf['gridIndex'] == gridIndex][0]
        poiGridGdf = poiGridsGdf[poiGridsGdf['gridIndex'] == gridIndex][0]
        if gridGdf['stopsCount'] >= stMin and poiGridGdf['poisTagsCount'] >= l:
            return gridGdf['stopCollections'].to_list()
    return None

def retrieve_shift_pois(location, maxResolution,l,rectangleTopLeft,rectangleBottomRight,gdf):    
    gridsGdf = partition.partition_POIs_into_grids(maxResolution,rectangleTopLeft,rectangleBottomRight,gdf)
    for resolution in range(maxResolution,0,-1):
        gridIndex = get_grids_index(resolution,rectangleTopLeft,rectangleBottomRight,location)
        gridGdf = gridsGdf[gridsGdf['gridIndex'] == gridIndex][0]
        if gridGdf['poisTagsCount'] >= l:
            return gridGdf['poisCollections'].to_list()
    return None
        
def generate_shift_location(location, shiftLocations, epsilon, k):
    return pem.choice(shiftLocations,location,epsilon,k)
    
def calculate_route_plan(shiftPOIPairs, strategy, origin, destination, transMode):
    originStr = locationToLocationStr(origin)
    destinationStr = locationToLocationStr(destination)
    routeGraphs = []
    for shiftPOIPair in shiftPOIPairs:
        shiftOrigin = locationToLocationStr(shiftPOIPair[0])
        shiftDestination = locationToLocationStr(shiftDestination[1])
        shiftRoute = lbs.get_amap_api_url_with_transMode(shiftOrigin,shiftDestination,transMode,strategy)
        shiftDiGraph = parser.parse_free_route_to_digraph(shiftRoute)[0]
        routeInOrignShifts = lbs.get_amap_api_url_with_transMode(originStr,shiftOrigin,transMode,strategy)
        routeInOrignShiftsGraph = parser.parse_free_route_to_digraph(routeInOrignShifts)
        routeInDestinationShifts = lbs.get_amap_api_url_with_transMode(shiftDestination,destinationStr,transMode,strategy)
        routeInDestinationShiftsGraph = parser.parse_free_route_to_digraph(routeInDestinationShifts)
        mergedGraph = nx.compose_all([routeInOrignShiftsGraph,shiftDiGraph,routeInDestinationShiftsGraph])
        routeGraphs.append(mergedGraph)
    return routeGraphs


def get_route_plan(levelCoefficientsDict,sensitiveDict,origin,destination,stMin,originRTL,originRBR,destinationRTL,destinationRBR,maxResolution,epsilonMax,k,strategy,delta,city,transMode,l):
    gdf = dataset.load_city_osm_to_gdf(cityName=city)
    gdf = build_personalized_sensitive_location_semantic_tree(levelCoefficientsDict,sensitiveDict,delta,gdf)
    
    stopsGdf = dataset.load_city_gdf(cityName=city)
    originShiftLocations = None
    destinationShiftLocations = None
    if transMode == lbs.transit:
        originShiftLocations = retrieve_shift_stops(origin,maxResolution,stMin,l,originRTL,originRBR,stopsGdf,gdf)
        destinationShiftLocations = retrieve_shift_stops(destination,maxResolution,stMin,l,destinationRTL,destinationRBR,gdf)
    else:
        originShiftLocations = retrieve_shift_pois(origin,maxResolution,l,originRTL,originRBR,stopsGdf,gdf)
        destinationShiftLocations = retrieve_shift_pois(destination,maxResolution,l,destinationRTL,destinationRBR,gdf)
    
    epsilonOriginMax = epsilonMax
    epsilonDestinationMax = epsilonMax
    for location in originShiftLocations:
        sensitiveWeight = gdf[gdf['geometry'] == location]['sensitiveWeight']
        epsilonOriginMax = epsilonOriginMax - sensitiveWeight
    for location in destinationShiftLocations:
        sensitiveWeight = gdf[gdf['geometry'] == location]['sensitiveWeight']
        epsilonDestinationMax = epsilonDestinationMax - sensitiveWeight  
    epsilonOriginPer = epsilonOriginMax/k
    epsilonDestinationPer = epsilonDestinationMax/k
    originShiftLocationPairs = generate_shift_location(origin,originShiftLocations,epsilonOriginPer,k)
    destinationShiftLocationPairs = generate_shift_location(destination,destinationShiftLocations,epsilonDestinationPer,k)
    shiftLocationPairs = []
    for i, originShiftLocationPair in enumerate(originShiftLocationPairs):
        shiftLocationPairs.append([originShiftLocationPair,destinationShiftLocationPairs[i]])
    routeGraphs = calculate_route_plan(shiftLocationPairs,strategy,origin,destination,transMode)
    returnRoute = None
    returnRouteQuality = None
    returnGraph = None
    for mergedGraph in routeGraphs:
        optimalRoute = nx.shortest_path(mergedGraph,locationToLocationStr(origin),locationToLocationStr(destination))
        serviceQuality = parser.calculate_route_service_quality_in_diGraph(optimalRoute,mergedGraph,transMode)
        if returnRoute is None:
            returnRoute = optimalRoute
            returnRouteQuality = serviceQuality
            returnGraph = mergedGraph
        else:
            if strategy == lbs.fasterTransitStrategy or strategy == lbs.commonFasterDrivingStrategy:
                if serviceQuality['duration'] < returnRouteQuality['duration']:
                    returnRoute = optimalRoute
                    returnRouteQuality = serviceQuality
                    returnGraph = mergedGraph
            elif strategy == lbs.lowestCostTransitStrategy:
                if serviceQuality['cost'] < returnRouteQuality['cost']:
                    returnRoute = optimalRoute
                    returnRouteQuality = serviceQuality
                    returnGraph = mergedGraph
            elif strategy == lbs.leastTransferTransitStrategy:
                if serviceQuality['transferCount'] < returnRouteQuality['transferCount']:
                    returnRoute = optimalRoute
                    returnRouteQuality = serviceQuality
                    returnGraph = mergedGraph
            elif strategy == lbs.shortestDistanceTransitStrategy or strategy == lbs.shortestDistanceDrivingStrategy:
                if serviceQuality['distance'] < returnRouteQuality['distance']:
                    returnRoute = optimalRoute
                    returnRouteQuality = serviceQuality   
                    returnGraph = mergedGraph 
            else:
                if serviceQuality['distance'] < returnRouteQuality['distance']:
                    returnRoute = optimalRoute
                    returnRouteQuality = serviceQuality   
                    returnGraph = mergedGraph 
    return returnRoute,returnRouteQuality,returnGraph

