import geopandas as gpd
import pandas as pd
from pathlib import Path
from shapely import Polygon,Point

poiTypes = ['住宿服务','政府机构及社会团体','医疗保健服务','虚拟数据','体育休闲服务','室内设施','生活服务','商务住宅',
        '汽车销售','汽车维修','汽车服务','摩托车服务','科教文化服务','金融保险服务','公司企业','公共设施','风景名胜',
        '餐饮服务']

BASE_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = BASE_DIR / "dataset"
GUANGZHOU_DATA_DIR = DATASET_DIR / "guangzhou"

def csv_to_gdf(poiType):
    loadGdfPathPrefix = GUANGZHOU_DATA_DIR
    dt = pd.read_csv(loadGdfPathPrefix / f"{poiType}.csv",low_memory=False)
    geometry = []
    semTypes = []
    names = []
    poiIds = []
    for tp in dt.itertuples():
        p = Point(tp.wgs84_x,tp.wgs84_y)
        name = tp.name
        id = tp.id
        semType = tp.type
        if semType.find("交通设施服务;停车场") == - 1:
            geometry.append(p)
            semTypes.append(semType)
            names.append(name)
            poiIds.append(id)
    gdf = gpd.GeoDataFrame({"geometry":geometry,"name":names,"poiIds":poiIds,"semTypes":semTypes},crs='EPSG:4326')
    return gdf

def merge_pois_gdf():
    loadGdfPathPrefix = GUANGZHOU_DATA_DIR
    geometry = []
    semTypes = []
    names = []
    poiIds = []
    for poiType in poiTypes:
        dt = pd.read_csv(loadGdfPathPrefix / f"{poiType}.csv",low_memory=False)
        for tp in dt.itertuples():
            p = Point(tp.wgs84_x,tp.wgs84_y)
            name = tp.name
            id = tp.id
            semType = tp.type
            geometry.append(p)
            semTypes.append(semType)
            names.append(name)
            poiIds.append(id)
    gdf = gpd.GeoDataFrame({"geometry":geometry,"name":names,"poiIds":poiIds,"semTypes":semTypes},crs='EPSG:4326')
    return gdf

def load_city_pois_gdf(cityName,area):
    return gpd.read_file(DATASET_DIR / f"{cityName}_{area}_pois.shp")

def load_city_transits_gdf(cityName,area):
    return gpd.read_file(DATASET_DIR / f"{cityName}_transits_{area}_pois.shp")

def load_city_gdf(cityName):
    return gpd.read_file(DATASET_DIR / f"{cityName}.shp")

def __extract_semantic_tags__(dt):
    tags = str(dt["other_tags"])
    osm_tags = []
    if len(tags) > 0:
        tgs = tags.split(",")
        for tg in tgs:
            tg_pair = tg.split("=>")
            if tg_pair[0][1:-1] == "amenity":
                osm_tags.append(tg_pair[1][1:-1])
    return osm_tags

def load_city_osm_to_gdf(cityName):
    filePath = DATASET_DIR / f"{cityName}.osm"
    gdf = gpd.read_file(filePath,layer='points')
    # 删除无用数据列
    drop_columns = ['barrier','highway','ref','address','is_in','place','man_made','name']
    gdf = gdf.drop(columns=drop_columns)
    # 提取osm标签
    gdf['osm_tag_pairs'] = gdf.apply(__extract_semantic_tags__, axis=1)
    gdf['osm_tag_pairs_length'] = gdf['osm_tag_pairs'].apply(len)
    # 删除没有标签的数据
    gdf = gdf.query("osm_tag_pairs_length > 0")
    return gdf
    
# rectangleTopLeft = (lon,lat)
def generate_location_pairs(filePath,rectangleTopLeft,rectangleBottomRight,size,mergeRowFn):
    gdf = gpd.read_file(filePath)
    
    rectangleTopRight = (rectangleBottomRight[0],rectangleTopLeft[1])
    rectangleBottomLeft = (rectangleTopLeft[0],rectangleBottomRight[1])
    rectangle = Polygon([rectangleTopLeft,rectangleTopRight,rectangleBottomRight,rectangleBottomLeft,rectangleTopLeft])
    
    locations = gpd.sjoin(gdf,gpd.GeoDataFrame(geometry=[rectangle],crs='EPSG:4326'),predicate='within')
    print(locations)
    locationPairs = []
    while len(locationPairs) < size:
        randomRows = locations.sample(n=2)
        mergedRow, req = mergeRowFn(randomRows)
        if req:
            locationPairs.append(mergedRow)
    return  pd.DataFrame(locationPairs)

def generate_location_pairs_1(cityName,area,size,mergeRowFn):
    gdf = load_city_pois_gdf(cityName,area)
    locationPairs = []
    while len(locationPairs) < size:
        randomRows = gdf.sample(n=2)
        mergedRow, req = mergeRowFn(randomRows)
        if req:
            locationPairs.append(mergedRow)
    return  pd.DataFrame(locationPairs)

def guangzhou_merge_stops_row_fn(rows):
    origin = rows.iloc[0].geometry
    destination = rows.iloc[1].geometry
    if origin == destination:
        return None,False
    data = {
        "origin":f"{origin.x},{origin.y}",
        "destination":f"{destination.x},{destination.y}",
        "originName":rows.iloc[0].stopName,
        "destinationName":rows.iloc[1].stopName,
        "originId":rows.iloc[0].stopId,
        "destinationId":rows.iloc[1].stopId
    }
    return data,True

def guangzhou_merge_pois_row_fn(rows):
    origin = rows.iloc[0].geometry
    destination = rows.iloc[1].geometry
    if origin == destination:
        return None,False
    data = {
        "origin":f"{origin.x},{origin.y}",
        "destination":f"{destination.x},{destination.y}",
        "originName":rows.iloc[0].name,
        "destinationName":rows.iloc[1].name,
        "originType":rows.iloc[0].semTypes,
        "destinationType":rows.iloc[1].semTypes,
        "originId":rows.iloc[0].poiIds,
        "destinationId":rows.iloc[1].poiIds
    }
    return data,True

#dt = generate_location_pairs_1("guangzhou","centre",200,guangzhou_merge_pois_row_fn)
#dt.to_csv(DATASET_DIR / 'guangzhou_centre_pois_pairs.csv',index=True)

#transitsGdf = csv_to_gdf("交通设施服务")
#transitsGdf.to_file(DATASET_DIR / "guangzhou_transits_pois.shp")

#print(transitsGdf)
'''
centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)

suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)

rectangleTopLeft = centreTopLeft
rectangleBottomRight = centreBottomRight
rectangleTopRight = (rectangleBottomRight[0],rectangleTopLeft[1])
rectangleBottomLeft = (rectangleTopLeft[0],rectangleBottomRight[1])
rectangle = Polygon([rectangleTopLeft,rectangleTopRight,rectangleBottomRight,rectangleBottomLeft,rectangleTopLeft])
gdf = gpd.read_file(DATASET_DIR / "guangzhou_transits_pois.shp")
pois = gpd.sjoin(gdf,gpd.GeoDataFrame(geometry=[rectangle],crs='EPSG:4326'),predicate='within')
pois.drop(columns=['index_right'],inplace=True)
pois.to_file(DATASET_DIR / "guangzhou_transits_centre_pois.shp")


#pd = generate_location_pairs(DATASET_DIR / "guangzhou.shp",suburbTopLeft,suburbBottomRight,200,guangzhou_merge_stops_row_fn)
#pd.to_csv(DATASET_DIR / 'guangzhou_suburb_pairs.csv',index=True,encoding='utf-8')

#gdf = load_city_osm_to_gdf("guangzhou")
#gdf.to_file(DATASET_DIR / "guangzhou_pois.shp")

#gdf = merge_pois_gdf()
print(pois)
'''

#print(load_city_pois_gdf("guangzhou","centre"))