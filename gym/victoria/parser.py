import networkx as nx 
import lbs

def parse_transit_route_to_digraph(jsonRoute):
    transits = jsonRoute.get('route').get('transits')
    if transits is None:
        return None
    routeOrigin = jsonRoute.get('route').get('origin')
    routeDestination = jsonRoute.get('route').get('destination')
    #print(routeOrigin)
    #print(routeDestination)
    diGraphs = []
    if len(transits) == 0:
        g = nx.DiGraph()
        g.add_node(routeOrigin)
        g.add_node(routeDestination)
        g.add_edges_from([(routeOrigin,routeDestination)])
        diGraphs.append(g)
        return diGraphs
    
    for transit in transits:
        firstNode = None
        lastNode = None
        prevSegmentLastNode = None
        g = nx.DiGraph()
        segments = transit.get("segments")
        for segment in segments:
            firstSegmentNode = None
            walkingDestination = None
            if  segment.get('walking'):
                walkingSegment = segment.get('walking')
                originNode = walkingSegment.get('origin')
                destinationNode = walkingSegment.get('destination') 
                if firstNode is None:
                    firstNode = originNode  
                if firstSegmentNode is None:
                    firstSegmentNode = originNode                             
                g.add_node(originNode)
                g.add_node(destinationNode)
                g.add_edges_from([(originNode,destinationNode,{'distance':walkingSegment.get('distance'),'type':"walking",'duration':walkingSegment.get('duration'),'rawData':walkingSegment})])
                walkingDestination = destinationNode
                lastNode = destinationNode
            
            if  segment.get('bus') and  segment.get('bus').get('buslines'):
                buslines = segment.get('bus').get('buslines')
                busline = buslines[0]                     
                originNode = busline.get('departure_stop').get('location')
                destinationNode = busline.get('arrival_stop').get('location')
                if firstNode is None:
                    firstNode = originNode  
                if firstSegmentNode is None:
                    firstSegmentNode = originNode   
                g.add_node(originNode)
                g.add_node(destinationNode)
                g.add_edges_from([(originNode,destinationNode,{'distance':busline.get('distance'),'type':"busline",'duration':busline.get('duration'),'rawData':busline})])
                if walkingDestination is not None:
                    g.add_edges_from([(walkingDestination,originNode)])
                lastNode = destinationNode
            
            if prevSegmentLastNode is not None and prevSegmentLastNode != firstSegmentNode:
                g.add_edges_from([(prevSegmentLastNode,firstSegmentNode)])
            prevSegmentLastNode = lastNode
            
        if firstNode is not None and firstNode != routeOrigin:
            g.add_node(routeOrigin)
            g.add_edges_from([(routeOrigin,firstNode)])
        if lastNode is not None and lastNode != routeDestination:
            g.add_node(routeDestination)
            g.add_edges_from([(lastNode,routeDestination)])
        if firstNode is None and lastNode is None:
            g.add_node(routeOrigin)
            g.add_node(routeDestination)
            g.add_edges_from([(routeOrigin,routeDestination)])
        
        diGraphs.append(g)
        
    return diGraphs


def parse_free_route_to_digraph(jsonRoute):
    paths = jsonRoute.get('route').get('paths')
    if paths is None:
        return None
    routeOrigin = jsonRoute.get('route').get('origin')
    routeDestination = jsonRoute.get('route').get('destination')
    diGraphs = []
    if len(paths) == 0:
        g = nx.DiGraph()
        g.add_node(routeOrigin)
        g.add_node(routeDestination)
        g.add_edges_from([(routeOrigin,routeDestination)])
        diGraphs.append(g)
        return diGraphs
    
    for path in paths:
        g = nx.DiGraph()
        firstNode = None
        lastNode = None
        steps = path.get('steps')
        prevNode = None
        for step in steps:
            locations = step.get('polyline').split(';')
            originNode = locations[0]
            destinationNode = locations[-1]
            if firstNode is None:
                firstNode = originNode
            g.add_node(originNode)
            g.add_node(destinationNode)
            if prevNode is not None and prevNode != originNode:
                g.add_edges_from([(prevNode,originNode)])
            g.add_edges_from([(originNode,destinationNode,{'type':"free",'distance':step.get('distance'),'duration':step.get('duration'),'rawData':step})])
            prevNode = destinationNode
            lastNode = destinationNode
        if firstNode is not None and firstNode != routeOrigin:
            g.add_node(routeOrigin)
            g.add_edges_from([(routeOrigin,firstNode)])
        if lastNode is not None and lastNode != routeDestination:
            g.add_node(routeDestination)
            g.add_edges_from([(lastNode,routeDestination)])
        if firstNode is None and lastNode is None:
            g.add_node(routeOrigin)
            g.add_node(routeDestination)
            g.add_edges_from([(routeOrigin,routeDestination)])
        diGraphs.append(g)
    return diGraphs

def parse_bicycling_route_to_digraph(jsonRoute):
    paths = jsonRoute.get('data').get('paths')
    if paths is None:
        return None
    routeOrigin = jsonRoute.get('data').get('origin')
    routeDestination = jsonRoute.get('data').get('destination')
    diGraphs = []
    if len(paths) == 0:
        g = nx.DiGraph()
        g.add_node(routeOrigin)
        g.add_node(routeDestination)
        g.add_edges_from([(routeOrigin,routeDestination)])
        diGraphs.append(g)
        return diGraphs
    
    for path in paths:
        g = nx.DiGraph()
        firstNode = None
        lastNode = None
        steps = path.get('steps')
        prevNode = None
        for step in steps:
            locations = step.get('polyline').split(';')
            originNode = locations[0]
            destinationNode = locations[-1]
            if firstNode is None:
                firstNode = originNode
            g.add_node(originNode)
            g.add_node(destinationNode)
            if prevNode is not None and prevNode != originNode:
                g.add_edges_from([(prevNode,originNode)])
            g.add_edges_from([(originNode,destinationNode,{'type':"free",'distance':step.get('distance'),'duration':step.get('duration'),'rawData':step})])
            prevNode = destinationNode
            lastNode = destinationNode
        if firstNode is not None and firstNode != routeOrigin:
            g.add_node(routeOrigin)
            g.add_edges_from([(routeOrigin,firstNode)])
        if lastNode is not None and lastNode != routeDestination:
            g.add_node(routeDestination)
            g.add_edges_from([(lastNode,routeDestination)])
        if firstNode is None and lastNode is None:
            g.add_node(routeOrigin)
            g.add_node(routeDestination)
            g.add_edges_from([(routeOrigin,routeDestination)])
        diGraphs.append(g)
    return diGraphs


def calculate_route_service_quality_in_diGraph(vertexes,diGraph,transMode):
    distance = 0
    duration = 0
    cost = 0
    transferCount = 0
    curLineId = None
    for i in range(1,len(vertexes),1):
        origin = vertexes[i-1]
        destination = vertexes[i]
        segment = diGraph.edges[origin,destination]
        if transMode == lbs.transit:
            if segment.get('rawData') is None:
                continue
            rawData = segment.get('rawData')
            #print(rawData)
            if segment.get('type') == 'walking':
                distance += int(rawData.get('distance'))
                duration += int(rawData.get('duration'))
            elif segment.get('type') == 'busline':
                lineId = rawData.get("id")
                distance += int(rawData.get('distance'))
                duration += int(rawData.get('duration'))
                if curLineId is None:
                    curLineId = lineId
                    transferCount += 1
                    info = lbs.get_busline_info(lineId)
                    if info is not None:
                        cost += float(info.get('basic_price'))
                else:
                    if curLineId != lineId:
                        transferCount += 1
                        curLineId = lineId
                        info = lbs.get_busline_info(lineId)
                        if info is not None:
                            cost += float(info.get('basic_price'))
        else:
            if segment.get('type') is not None:
                distance += int(segment.get('distance'))
                duration += int(segment.get('duration'))
                        
    if transMode == lbs.transit:
        return {"distance":distance,"duration":duration,"cost":cost,"transferCount":transferCount}
    else:
        return {"distance":distance,"duration":duration}

def calculate_json_route_service_quality(jsonRoute,transMode):
    if transMode == lbs.walking:
        return {"duartion":jsonRoute.get('route').get('paths')[0].get('duration'),"distance":jsonRoute.get('route').get('paths')[0].get('distance')}
    if transMode == lbs.transit:
        transits = jsonRoute.get('route').get('transits')
        if len(transits) > 0:
            transit = jsonRoute.get('route').get('transits')[0]
            transferCount = 0
            for segment in transit.get("segments"):
                if segment.get("bus") and len(segment.get("bus").get("buslines")) > 0:
                    transferCount += 1
            cost = transit.get('cost')
            if isinstance(cost,str):
                cost = float(cost)
            else:
                cost = 5.0
            return {"distance":int(transit.get('distance')),"duration":int(transit.get('duration')),"cost":cost,"transferCount":transferCount}
        else:
            distance = int(jsonRoute.get('route').get('distance'))
            return {"distance":distance,'duration':int(distance/(5000/3600)),'cost':0.0,'transferCount':0}
    if transMode == lbs.driving:
        return {"distance":int(jsonRoute.get('route').get('paths')[0].get('distance')),"duartion":int(jsonRoute.get('route').get('paths')[0].get('duration'))}
    if transMode == lbs.bicycling:
        return {"distance":int(jsonRoute.get('data').get('paths')[0].get('distance')),"duartion":int(jsonRoute.get('data').get('paths')[0].get('duration'))}

    return None
    