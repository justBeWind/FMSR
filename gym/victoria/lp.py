import pandas as pd
import geopandas as gpd
from shapely import Point
import pem

def calculate(dt,epsilon,gridsGdf,stMin,n):
    probDict = {}
    rs = []
    for row in dt.itertuples():
        originPair = row.origin
        destinationPair = row.destination
        if originPair not in rs :
            rs.append(originPair)
        if destinationPair not in rs:
            rs.append(destinationPair)
    n = len(rs)
    for pair in rs:
        pairs = pair.split(',')
        p = Point(float(pairs[0]),float(pairs[1]))
        gridGdf = gpd.sjoin(gridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
        gridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
        shiftLocations = None
        for row in gridGdf.itertuples():
            if row[5] >= stMin:
                shiftLocations = row[6]
                break
        #n = len(shiftLocations)
        probs = pem.probs(shiftLocations,(p.x,p.y),epsilon,1/n)
        for i, shiftLocation in enumerate(shiftLocations):
            str = f"{shiftLocation.x},{shiftLocation.y}"
            if str in probDict:
                probDict[str] = max(probDict[str],probs[i])
            else:
                probDict[str] = probs[i]
                
    total = 1
    for _, pb in probDict.items():
        total = total - pb
        
    return total

def calculatePois(dt,epsilon,transitGridsGdf,poisGridsGdf,l,poisMin,n,privacyWeightDict):
    probDict = {}
    rs = []
    for row in dt.itertuples():
        originPair = row.origin
        destinationPair = row.destination
        if originPair not in rs :
            rs.append(originPair)
        if destinationPair not in rs:
            rs.append(destinationPair)
    
    #n = len(rs)
    for pair in rs:
        ep = epsilon
        pairs = pair.split(',')
        p = Point(float(pairs[0]),float(pairs[1]))
        transitGridGdf = gpd.sjoin(transitGridsGdf,gpd.GeoDataFrame(geometry=[Point(p)],crs='EPSG:4326'),predicate='contains')
        transitGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
        poisGridGdf = gpd.sjoin(poisGridsGdf,gpd.GeoDataFrame(geometry=[Point(p)],crs='EPSG:4326'),predicate='contains')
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
                    ep -= privacyWeightDict[sensType]   
        
        #n = len(shiftLocations)
        probs = pem.probs(shiftLocations,(p.x,p.y),ep,1/n)
        for i, shiftLocation in enumerate(shiftLocations):
            str = f"{shiftLocation.x},{shiftLocation.y}"
            if str in probDict:
                probDict[str] = max(probDict[str],probs[i])
            else:
                probDict[str] = probs[i]
                
    total = 1
    for _, pb in probDict.items():
        total = total - pb
        
    return total