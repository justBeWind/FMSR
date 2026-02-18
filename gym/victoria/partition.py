import geopandas as gpd
from shapely import Point,Polygon
import os
import numpy as np

nouses = ['道路附属设施','地名地址信息']

def osm_tags_count(dt):
    if isinstance(dt,float):
        return 0
    tags = []
    for tag in list(dt) :
        longTypes = tag.split("|")
        types = longTypes[0].split(";")
        if types[0] not in tags and types[0] not in nouses:
            tags.append(types[0])
    return len(tags)

def partition_stops_into_grids(maxResolution,rectangleTopLeft,rectangleBottomRight, locationsGdf):
    #fileName = f"/root/autodl-tmp/RLSM/RLSM/dataset/grids/{maxResolution}:{rectangleTopLeft},{rectangleBottomRight}.geojson"
    #currentDir = os.getcwd()
    #filePath = os.path.join(currentDir,fileName)
    
    #if os.path.isfile(filePath):
    #   return gpd.read_file(filePath)
    
    lonDistance = rectangleBottomRight[0] - rectangleTopLeft[0]
    latDistance = rectangleTopLeft[1] - rectangleBottomRight[1]
    grids = []
    gridTlAndBrs = []
    resolutions = []
    coordinates = []
    for i in range(maxResolution, 0, -1):
        lonStep = lonDistance/i
        latStep = latDistance/i
        for j in range(0,i,1):
            for k in range(0,i,1):
                gridTopLeft = (rectangleTopLeft[0]+lonStep*k,rectangleTopLeft[1]-latStep*j)
                gridTopRight = (gridTopLeft[0]+lonStep,gridTopLeft[1])
                gridBottomLeft = (gridTopLeft[0],gridTopLeft[1]-latStep)
                gridBottomRight = (gridTopLeft[0]+lonStep,gridTopLeft[1]-latStep)
                grid = Polygon([gridTopLeft,gridTopRight,gridBottomRight,gridBottomLeft,gridTopLeft])
                grids.append(grid)
                gridTlAndBrs.append(f"{gridTopLeft[0]},{gridTopLeft[1]};{gridBottomRight[0]},{gridBottomRight[1]}")
                resolutions.append(i)
                coordinates.append((j,k))
    gridsGdf = gpd.GeoDataFrame({"gridIndex":gridTlAndBrs,"resolutions":resolutions,"coordinates":coordinates},geometry=grids,crs='EPSG:4326')
    #print(gridsGdf)
    #print(locationsGdf)
    joinedGdf = gpd.sjoin(locationsGdf, gridsGdf, how= "left",predicate="within")
    stopsCount = joinedGdf.groupby("gridIndex").size().rename("stopsCount")
    #print(stopsCount)
    stopCollections = joinedGdf.groupby("gridIndex")["geometry"].apply(list).rename("stopCollections")
    #print(stopCollections)
    gridsGdf = gridsGdf.merge(stopsCount, on="gridIndex",how="left")
    gridsGdf = gridsGdf.merge(stopCollections, on="gridIndex",how="left")
    #print(gridsGdf)
    gridsGdf['stopsCount'] = gridsGdf['stopsCount'].fillna(0).astype(int)
    gridsGdf['stopCollections'] = gridsGdf['stopCollections']
    #gridsGdf.to_file(filePath)
    return gridsGdf
    

def partition_pois_into_grids(maxResolution,rectangleTopLeft,rectangleBottomRight, locationsGdf):
    lonDistance = rectangleBottomRight[0] - rectangleTopLeft[0]
    latDistance = rectangleTopLeft[1] - rectangleBottomRight[1]
    grids = []
    gridTlAndBrs = []
    resolutions = []
    coordinates = []
    for i in range(maxResolution, 0, -1):
        lonStep = lonDistance/i
        latStep = latDistance/i
        for j in range(0,i,1):
            for k in range(0,i,1):
                gridTopLeft = (rectangleTopLeft[0]+lonStep*k,rectangleTopLeft[1]-latStep*j)
                gridTopRight = (gridTopLeft[0]+lonStep,gridTopLeft[1])
                gridBottomLeft = (gridTopLeft[0],gridTopLeft[1]-latStep)
                gridBottomRight = (gridTopLeft[0]+lonStep,gridTopLeft[1]-latStep)
                grid = Polygon([gridTopLeft,gridTopRight,gridBottomRight,gridBottomLeft,gridTopLeft])
                grids.append(grid)
                gridTlAndBrs.append(f"{gridTopLeft[0]},{gridTopLeft[1]};{gridBottomRight[0]},{gridBottomRight[1]}")
                resolutions.append(i)
                coordinates.append((j,k))
    gridsGdf = gpd.GeoDataFrame({"gridIndex":gridTlAndBrs,"resolutions":resolutions,"coordinates":coordinates},geometry=grids,crs='EPSG:4326')
    joinedGdf = gpd.sjoin(locationsGdf, gridsGdf, how= "left",predicate="within")
    poisCount = joinedGdf.groupby("gridIndex").size().rename("poisCount")
    poisCollections = joinedGdf.groupby("gridIndex")["geometry"].apply(lambda x: list(x)).rename("poisCollections")
    poisTypes = joinedGdf.groupby("gridIndex")["semTypes"].apply(lambda x: list(x)).rename("semTypesCollections")
    gridsGdf = gridsGdf.merge(poisCount, on="gridIndex",how="left")
    gridsGdf = gridsGdf.merge(poisCollections, on="gridIndex",how="left")
    gridsGdf = gridsGdf.merge(poisTypes, on="gridIndex",how="left")
    gridsGdf['poisCount'] = gridsGdf['poisCount'].fillna(0).astype(int)
    gridsGdf['semTypesCount'] = gridsGdf['semTypesCollections'].apply(osm_tags_count)
    #print(gridsGdf['semTypesCount'])
    #print(gridsGdf['poisCount'])
    return gridsGdf