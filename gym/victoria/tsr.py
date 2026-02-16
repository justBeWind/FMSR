import partition
import pem
import lbs
import parser
import networkx as nx
import dataset

def locationToLocationStr(location):
    return f"{location[0]},{location[1]}"

def get_grids_index(resolution,rectangleTopLeft,rectangleBottomRight,location):
    lonStepDis = (rectangleBottomRight[0] - rectangleTopLeft[0])/resolution
    latStepDis = (rectangleTopLeft[1] - rectangleBottomRight[1])/resolution
    print(lonStepDis,latStepDis)
    lonStep = (location[0]-rectangleTopLeft[0])//lonStepDis
    latStep = (location[1]-rectangleBottomRight[1])//latStepDis
    print(lonStep,latStep)
    
    return f"{rectangleTopLeft[0]+lonStep*lonStepDis},{rectangleTopLeft[1]-latStep*latStepDis};{rectangleTopLeft[0]+(lonStep+1)*lonStepDis},{rectangleTopLeft[1]-(latStep+1)*latStepDis}"
    
def retrieve_shift_stops(location, maxResolution,stMin,rectangleTopLeft,rectangleBottomRight,gdf): 
    gridsGdf = partition.partition_stops_into_grids(maxResolution,rectangleTopLeft,rectangleBottomRight,gdf)
    for resolution in range(maxResolution,0,-1):
        gridIndex = get_grids_index(resolution,rectangleTopLeft,rectangleBottomRight,location)
        gridGdf = gridsGdf[gridsGdf['gridIndex'] == gridIndex][0]
        if gridGdf['stopsCount'] >= stMin:
            return gridGdf['stopCollections'].to_list()
    return None
    
def generate_shift_stops(location, shiftStops, epsilon, k):
    return pem.choice(shiftStops,location,epsilon,k)

def calculate_routeGraphs(shiftStopPairs, strategy, origin, destination):
    originStr = locationToLocationStr(origin)
    destinationStr = locationToLocationStr(destination)
    routeGraphs = []
    for shiftStopPair in shiftStopPairs:
        shiftOrigin = locationToLocationStr(shiftStopPair[0])
        shiftDestination = locationToLocationStr(shiftDestination[1])
        shiftRoute = lbs.get_amap_api_url_with_transMode(shiftOrigin,shiftDestination,lbs.transit,strategy)
        shiftDiGraph = parser.parse_transit_route_to_digraph(shiftRoute)[0]
        routeInOrignShifts = lbs.get_amap_api_url_with_transMode(originStr,shiftOrigin,lbs.transit,strategy)
        routeInOrignShiftsGraph = parser.parse_transit_route_to_digraph(routeInOrignShifts)
        routeInDestinationShifts = lbs.get_amap_api_url_with_transMode(shiftDestination,destinationStr,lbs.transit,strategy)
        routeInDestinationShiftsGraph = parser.parse_transit_route_to_digraph(routeInDestinationShifts)
        mergedGraph = nx.compose_all([routeInOrignShiftsGraph,shiftDiGraph,routeInDestinationShiftsGraph])
        routeGraphs.append(mergedGraph)
    return routeGraphs

def get_route_plan(origin,destination,stMin,originRTL,originRBR,destinationRTL,destinationRBR,maxResolution,epsilonMax,k,strategy,city):
    gdf = dataset.load_city_gdf(cityName=city)
    originShiftStops = retrieve_shift_stops(origin,maxResolution,stMin,originRTL,originRBR,gdf)
    destinationShiftStops = retrieve_shift_stops(destination,maxResolution,stMin,destinationRTL,destinationRBR,gdf)
    epsilonPer = epsilonMax/k
    originShiftStopPairs = generate_shift_stops(origin,originShiftStops,epsilonPer,k)
    destinationShiftStopPairs = generate_shift_stops(destination,destinationShiftStops,epsilonPer,k)
    shiftStopPairs = []
    for i, originShiftStopPair in enumerate(originShiftStopPairs):
        shiftStopPairs.append([originShiftStopPair,destinationShiftStopPairs[i]])
    routeGraphs = calculate_routeGraphs(shiftStopPairs,strategy,origin,destination)
    returnRoute = None
    returnRouteQuality = None
    returnGraph = None
    for mergedGraph in routeGraphs:
        optimalRoute = nx.shortest_path(mergedGraph,locationToLocationStr(origin),locationToLocationStr(destination))
        serviceQuality = parser.calculate_route_service_quality_in_diGraph(optimalRoute,mergedGraph,lbs.transit)
        if returnRoute is None:
            returnRoute = optimalRoute
            returnRouteQuality = serviceQuality
            returnGraph = mergedGraph
        else:
            if strategy == lbs.fasterTransitStrategy:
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
            elif strategy == lbs.shortestDistanceTransitStrategy:
                if serviceQuality['distance'] < returnRouteQuality['distance']:
                    returnRoute = optimalRoute
                    returnRouteQuality = serviceQuality   
                    returnGraph = mergedGraph 
    return returnRoute,returnRouteQuality,returnGraph