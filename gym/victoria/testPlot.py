import plot
import partition
import dataset
from shapely import Polygon,Point
import geopandas as gpd
from geopy.distance import great_circle
import pandas as pd
import numpy as np

centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)

suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)

def grids_partition(topLeft,bottomRight,resolution=10):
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
    print(stops)
    
    gridsGdf = partition.partition_stops_into_grids(resolution,rectangleTopLeft,rectangleBottomRight,stops)
    return gridsGdf



def test_hot_plot():
    #print(gridsGdf.head())
    for r in [0,5,10,15,20]:
        gridsGdf = grids_partition(suburbTopLeft,suburbBottomRight,resolution=10)
        basicInfo = {
            "xLabel":"水平向坐标",
            "yLabel":"垂直向坐标",
            "resolution":10,
            "stMin":r,
            "topLeft":suburbTopLeft,
            "bottomRight":suburbBottomRight,
            "area":"suburb",
        }
        plot.draw_grids_locations_count_hot_plot(gridsGdf,basicInfo,needStMin=True)
    
    
def test_box_plot():
    suburb = grids_partition(suburbTopLeft,suburbBottomRight,resolution=10)
    centre = grids_partition(centreTopLeft,centreBottomRight,resolution=10)
    gridsGdfList = [centre]
    basicInfoList = [
        {
            "area":"centre",
            "topLeft":centreTopLeft,
            "bottomRight":centreBottomRight,
            "resolution":10,
            "stMinList":[0,5,10,15,20]
        }
    ]
    plot.draw_grids_locations_multi_boxplot(gridsGdfList,basicInfoList)
    
#test_box_plot()

def test_draw_map():
    gdf = dataset.load_city_gdf(cityName="guangzhou")
    rectangleTopLeft = centreTopLeft
    rectangleBottomRight = centreBottomRight
    rectangleTopRight = (rectangleBottomRight[0],rectangleTopLeft[1])
    rectangleBottomLeft = (rectangleTopLeft[0],rectangleBottomRight[1])
    rectangle = Polygon([rectangleTopLeft,rectangleTopRight,rectangleBottomRight,rectangleBottomLeft,rectangleTopLeft])
    centreStops = gpd.sjoin(gdf,gpd.GeoDataFrame(geometry=[rectangle],crs='EPSG:4326'),predicate='within')
    centreStops.drop(columns=['index_right'],inplace=True)

    rectangleTopLeft = suburbTopLeft
    rectangleBottomRight = suburbBottomRight
    rectangleTopRight = (rectangleBottomRight[0],rectangleTopLeft[1])
    rectangleBottomLeft = (rectangleTopLeft[0],rectangleBottomRight[1])
    rectangle = Polygon([rectangleTopLeft,rectangleTopRight,rectangleBottomRight,rectangleBottomLeft,rectangleTopLeft])
    suburbStops = gpd.sjoin(gdf,gpd.GeoDataFrame(geometry=[rectangle],crs='EPSG:4326'),predicate='within')
    suburbStops.drop(columns=['index_right'],inplace=True)
    plot.draw_poinys_in_folium_map([centreStops,suburbStops],['blue','blue'])
    
def test_draw_dataset_pairs_on_map():
    suburbDf =  pd.read_csv('/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_suburb_pairs.csv')
    centreDf = pd.read_csv('/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_centre_pairs.csv')
    plot.draw_pairs_in_folium_map([centreDf,suburbDf],['blue','red'])
    
    
#test_draw_dataset_pairs_on_map()

qpstimes = [0.583893638900031, 1.3338583385499874, 1.7876855403000262, 1.7771276803499974, 2.3174245415999963, 2.385581185950014]
qpstimes2 = [2.1449239197499765, 2.4901192669500234, 3.820886466200045, 4.083378610250042, 4.4365404457499835, 4.389292778500044]
cltimes1 = [0.1517239734001123, 0.2379160405999756, 0.331869734899965, 0.377200906850021, 0.503606394850022, 0.422484387899931]
cltimes2 = [0.21780495389991755, 0.3541415640499054, 0.466381420100015, 0.591310940849826, 0.688837891849971, 0.78642800420007]
calculateTimes = [0.07224110499999997, 0.07101830999999996, 0.07682218999999994, 0.07649694499999989, 0.07739261499999998, 0.07813660500000008]
calculateTimes2 = [0.06365551499999997, 0.06685100999999985, 0.07331012499999998, 0.07877866999999998, 0.0898316100000002, 0.09356794999999991]
calculateTimes.sort()

communicationCosts = np.array([40360.975*3.24,45520.7*6.79123,45865.3*10.9123,50920.75*13.1952,45260.3*17.51232,41090.9*20.092345])

communicationCosts1 = np.array([45570.3*3.24,48244.19047619047*6.79123,46149.57142857143*10.23234,53934.619047619046*13.2451,
                                47016.09523809524*17.2345,52859.75*20.0629])
communicationCosts = communicationCosts/1024
communicationCosts1 = communicationCosts1/1024

communicationCosts10 = np.array([45570.3*1.78,48244.19047619047*1.79123,46149.57142857143*10.23234,53934.619047619046*13.2451,
                                47016.09523809524*17.2345,52859.75*20.0629])


# 40360.975 45520.7 45865.3 50920.75 45260.3 41090.9 
# 1.5x 3x 4.5x 6x 7.5x 9x
# 2 4 6 8 10 12
# 3.5  7  10.5 14 17.5 21

colors = [
    'blue',        # 蓝色
    'red',         # 红色
    'green',       # 绿色
    'purple',      # 紫色
    'orange',      # 橙色
    'brown',       # 棕色
    'pink',        # 粉色
    'cyan',        # 青色
    'magenta',     # 品红
    'yellow',      # 黄色
    'black'        # 黑色
]

#plot.draw_costs_muliti_bar_plot([communicationCosts1,communicationCosts],["k=1","k=2","k=3","k=4","k=5","k=6"],colors,["gzCentre-通信开销","gzSuburb-通信开销"])

times2 = np.array([0.024076276999999975, 0.023702381000000007, 0.024885470499999988, 0.023045367999999988, 0.022062006000000052, 0.024417865499999977, 0.023794737999999992, 0.022674840000000033, 0.022635133499999857, 0.02302619000000168])*1000
times3 = np.array([0.023887842499999987, 0.022005806500000032, 0.021435521000000053, 0.022613134499999965, 0.023854663999999941, 0.0217732700000001, 0.022300652500000059, 0.020955448500000024, 0.021371422000000116, 0.022237755500000116])*1000
plot.draw_costs_mulitu_bar_plot2(['gzCentre','gzSuburb'],[2,4,6,8,10,12,14,16,18,20],[times2,times3],xlabel="隐私预算 ε",ylabel="时间（ms）",title="fixed_ssss_cal_costs")