import geopandas as gpd
import pandas as pd
from shapely import Polygon
import dataset
import partition 
import lp
import plot

# colors
colors = ['blue','red','green','yellow','orange','purple','gray','black','brown']


# centre
centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)
centreTopRight = (centreBottomRight[0], centreTopLeft[1])
centreBottomLeft = (centreTopLeft[0], centreBottomRight[1])

def get_centre_pairs():
    path = '/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_centre_pairs.csv'
    return pd.read_csv(path)

def get_centre_grids():
    gdf = dataset.load_city_gdf(cityName="guangzhou")
    rec = Polygon([centreTopLeft, centreTopRight, centreBottomRight, centreBottomLeft, centreTopLeft])
    stops = gpd.sjoin(gdf, gpd.GeoDataFrame(geometry=[rec], crs='EPSG:4326'), predicate='within')
    stops.drop(columns=['index_right'], inplace=True)
    n, _ = stops.shape
    return partition.partition_stops_into_grids(10, centreTopLeft, centreBottomRight, stops), n
    

# suburb
suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)
suburbTopRight = (suburbBottomRight[0], suburbTopLeft[1])
suburbBottomLeft = (suburbTopLeft[0], suburbBottomRight[1])

def get_suburb_pairs():
    path = '/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_suburb_pairs.csv'
    return pd.read_csv(path)

def get_suburb_grids():
    gdf = dataset.load_city_gdf(cityName="guangzhou")
    rec = Polygon([suburbTopLeft, suburbTopRight, suburbBottomRight, suburbBottomLeft, suburbTopLeft])
    stops = gpd.sjoin(gdf, gpd.GeoDataFrame(geometry=[rec], crs='EPSG:4326'), predicate='within')
    stops.drop(columns=['index_right'], inplace=True)
    n, _ = stops.shape
    return partition.partition_stops_into_grids(10, suburbTopLeft, suburbBottomRight, stops), n

# TSR

def tsr_location_privacy_plot(loc,scene):
    epsilons = [0,2.5,5,7.5,10,12.5,15,17.5,20]
    stMins = [0,5,10,15,20]
    dt = None
    gridsGdf = None
    n = 0
    if loc == "centre":
        dt = get_centre_pairs()
        gridsGdf, n = get_centre_grids()
    elif loc == "suburb":
        dt = get_suburb_pairs()
        gridsGdf, n = get_suburb_grids()
    else:
        raise ValueError("Invalid location. Choose 'centre' or 'suburb'.")
    if scene == "epsilon":
        lps = []
        for stMin in stMins:
            data = []
            for i, epsilon in enumerate(epsilons):
                locationPrivacy = lp.calculate(dt,epsilon,gridsGdf,stMin,n)
                data.append(locationPrivacy)
                print(f"epsilon={epsilon},stMin={stMin},lp={locationPrivacy}")
            lps.append(data)
        plot.draw_location_privacy_lines_plot_1(lps, epsilons, stMins, colors, loc)
    elif scene == "stMin":
        reverselps = [[] for _ in range(len(epsilons))]
        for stMin in stMins:
            for i, epsilon in enumerate(epsilons):
                locationPrivacy = lp.calculate(dt,epsilon,gridsGdf,stMin,n)
                reverselps[i].append(locationPrivacy)
                print(f"epsilon={epsilon},stMin={stMin},lp={locationPrivacy}")    
        plot.draw_location_privacy_lines_plot_2(reverselps, epsilons, stMins, colors, loc)
    else:
        raise ValueError("Invalid scene. Choose 'epsilon' or 'stMin'.")

#tsr_location_privacy_plot("centre","epsilon")
tsr_location_privacy_plot("centre","stMin")
tsr_location_privacy_plot("suburb","stMin")

# FSMR