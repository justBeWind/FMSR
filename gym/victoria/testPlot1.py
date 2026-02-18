import plot
import partition
import dataset
from shapely import Polygon,Point
import geopandas as gpd
from geopy.distance import great_circle
import pandas as pd
import numpy as np
import pw

centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)

suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)


sem1 = "科教文化服务;学校;高等院校"
sem2 = "医疗保健服务;综合医院;综合医院"
sem3 = "生活服务;美容美发店;美容美发店"
sem4 = "生活服务;美容美发店"
sem5= "生活服务"

locStr1 = "113.3200421,23.1346266"
locStr2 = "113.3217466,23.1345144" 
locStr3 = "113.321028,23.1347047"
locStr4 = "113.3182439,23.1326568"
locStr5 = "113.3175767,23.0970207"
locStr6 = "113.2958377,23.0464933"

sensitiveLevelDict = {
    sem1:1,
    sem2:2,
    sem3:3,
}

levelCoefficientsDict = {
    1:8,
    2:4,
    3:1,
}

def test_draw_map():
    centrePois = dataset.load_city_pois_gdf('guangzhou','centre')
    suburbPois = dataset.load_city_pois_gdf('guangzhou','suburb')
    plot.draw_poinys_in_folium_map([centrePois,suburbPois],['blue','blue'])
    
def test_draw_dataset_pairs_on_map():
    suburbDf =  pd.read_csv('/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_suburb_pois_pairs.csv')
    centreDf = pd.read_csv('/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_centre_pois_pairs.csv')
    plot.draw_pairs_in_folium_map([centreDf,suburbDf],['blue','red'])

def test_hot_plot():
    #print(gridsGdf.head())
    poisGdf = dataset.load_city_pois_gdf('guangzhou','centre')
    transitGdf = dataset.load_city_transits_gdf('guangzhou','centre')
    for l in [0]:
        for r in [0]:
            transitsGridsGdf = partition.partition_pois_into_grids(10,centreTopLeft,centreBottomRight,transitGdf)
            poisGridsGdf  = partition.partition_pois_into_grids(10,centreTopLeft,centreBottomRight,poisGdf)
            #print(transitsGridsGdf)
            basicInfo = {
                "resolution":10,
                "poisMin":r,
                "topLeft":centreTopLeft,
                "bottomRight":centreBottomRight,
                "l":l,
                "area":"centre",
            }
            plot.draw_grids_pois_count_hot_plot(transitsGridsGdf,poisGridsGdf,basicInfo,True,drawSemCount=True)

def test_privacy_weights_dict_hot_plot():
    epsilon = 6
    poisGdf = dataset.load_city_pois_gdf('guangzhou','centre')
    transitGdf = dataset.load_city_transits_gdf('guangzhou','centre')
    transitsGridsGdf = partition.partition_pois_into_grids(10,centreTopLeft,centreBottomRight,transitGdf)
    poisGridsGdf  = partition.partition_pois_into_grids(10,centreTopLeft,centreBottomRight,poisGdf)
    privacyWeightDict = pw.calculatePrivacyWeightDict(sensitiveLevelDict,levelCoefficientsDict,poisGdf,100)
    basicInfo = {
        "resolution":10,
        "poisMin":10,
        "topLeft":centreTopLeft,
        "bottomRight":centreBottomRight,
        "l":10,
        "area":"centre",
    }
    plot.draw_grids_pois_count_hot_plot_1(transitsGridsGdf,poisGridsGdf,basicInfo,privacyWeightDict,epsilon,1,drawSemCount=False)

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

def test_semTypes_bar_plot():
    poiTypeMappings = [
        ('住宿服务','Accommodation'),
        ('政府机构及社会团体','Government'),
        ('医疗保健服务','Healthcare'),
        ('虚拟数据','Virtual'),
        ('体育休闲服务','Recreation'),
        ('室内设施','Indoor'),
        ('生活服务','Daily Services'),
        ('商务住宅','Residential'),
        ('汽车销售','Auto Sales'),
        ('汽车维修','Auto Repair'),
        ('汽车服务','Auto Services'),
        ('摩托车服务','Motorcycle'),
        ('科教文化服务','Education'),
        ('金融保险服务','Finance'),
        ('公司企业','Enterprise'),
        ('公共设施','Utilities'),
        ('风景名胜','Scenic'),
        ('餐饮服务','Catering')
    ]
    poiTypesCn = [cn for cn,_ in poiTypeMappings]
    centrePoisGdf = dataset.load_city_pois_gdf('guangzhou','centre')
    suburbPoisGdf = dataset.load_city_pois_gdf('guangzhou','suburb')
    semDicts = [{},{}]
    for poiType in poiTypesCn:
        semDicts[0][poiType] = 0
        semDicts[1][poiType] = 0
        
    for row in centrePoisGdf.itertuples():
        poiType = row.semTypes
        poiTypePairs = poiType.split(';')[0]
        if poiTypePairs in poiTypesCn:
            semDicts[0][poiTypePairs] += 1
        
    for row in suburbPoisGdf.itertuples():
        poiType = row.semTypes
        poiTypePairs = poiType.split(';')[0]
        if poiTypePairs in poiTypesCn:
            semDicts[1][poiTypePairs] += 1
    dt1 = [[],[]]
    categories = []
    for cn,en in poiTypeMappings:
        dt1[0].append(semDicts[0][cn])
        dt1[1].append(semDicts[1][cn])
        categories.append(en)
    print(dt1)
    print(categories)
    plot.draw_semTypes_muliti_bar_plot(dt1,categories,colors,labels=['gzCentrePOIs','gzSuburbPOIs'])


def test_box_plots():
    poisMins = [0,5,10,15,20]
    centrePoisGridsGdf = partition.partition_pois_into_grids(10,centreTopLeft,centreBottomRight,dataset.load_city_pois_gdf('guangzhou','centre'))
    suburbPoisGridsGdf = partition.partition_pois_into_grids(10,suburbTopLeft,suburbBottomRight,dataset.load_city_pois_gdf('guangzhou','suburb'))
    centreTransitsGridsGdf = partition.partition_pois_into_grids(10,centreTopLeft,centreBottomRight,dataset.load_city_transits_gdf('guangzhou','centre'))
    suburbTransitsGridsGdf = partition.partition_pois_into_grids(10,suburbTopLeft,suburbBottomRight,dataset.load_city_transits_gdf('guangzhou','suburb'))
    
    plot.draw_grids_locations_multi_boxplot_pois([suburbTransitsGridsGdf],[suburbPoisGridsGdf],[
        {
            "area":"suburb",
            "topLeft":suburbTopLeft,
            "bottomRight":suburbBottomRight,
            "resolution":10,
            "poisMinList":poisMins
        }
    ])
    
    
test_semTypes_bar_plot()