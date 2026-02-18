import geopandas as gpd
import pandas as pd
import dataset
import partition 
import lp
import plot
from shapely import Polygon

centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)

suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)

dt =  pd.read_csv('/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_suburb_pairs.csv')
gdf = dataset.load_city_gdf(cityName="guangzhou")

rectangleTopLeft = suburbTopLeft
rectangleBottomRight = suburbBottomRight
rectangleTopRight = (rectangleBottomRight[0],rectangleTopLeft[1])
rectangleBottomLeft = (rectangleTopLeft[0],rectangleBottomRight[1])
rectangle = Polygon([rectangleTopLeft,rectangleTopRight,rectangleBottomRight,rectangleBottomLeft,rectangleTopLeft])
stops = gpd.sjoin(gdf,gpd.GeoDataFrame(geometry=[rectangle],crs='EPSG:4326'),predicate='within')
stops.drop(columns=['index_right'],inplace=True)    
gridsGdf = partition.partition_stops_into_grids(10,rectangleTopLeft,rectangleBottomRight,stops)

n, _ = stops.shape

epsilons = [0,2.5,5,7.5,10,12.5,15,17.5,20]
stMins = [0,5,10,15,20]

lps = []
reverselps = [[] for _ in range(len(epsilons))]
for stMin in stMins:
    data = []
    for i, epsilon in enumerate(epsilons):
        locationPrivacy = lp.calculate(dt,epsilon,gridsGdf,stMin,n)
        data.append(locationPrivacy)
        reverselps[i].append(locationPrivacy)
        print(f"epsilon={epsilon},stMin={stMin},lp={locationPrivacy}")
        
    lps.append(data)
plot.draw_location_privacy_lines_plot_2(reverselps,epsilons,stMins,['blue','red','green','yellow','orange','purple','gray','black','brown'],"suburb")
