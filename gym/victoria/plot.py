import matplotlib.pyplot as plt
import matplotlib
import matplotlib.font_manager as fm
import seaborn as sns
import numpy as np
import logging
from pathlib import Path
from shapely import Polygon,Point
import geopandas as gpd
import folium
from folium.plugins import MarkerCluster

# Reduce noisy font lookup warnings and pick the first available CJK-capable font.
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
_preferred_fonts = [
    "WenQuanYi Zen Hei",
    "Noto Sans CJK SC",
    "Noto Sans CJK JP",
    "SimHei",
    "Microsoft YaHei",
    "Arial Unicode MS",
    "DejaVu Sans",
]
_available_fonts = {f.name for f in fm.fontManager.ttflist}
for _font in _preferred_fonts:
    if _font in _available_fonts:
        plt.rcParams["font.family"] = _font
        break

BASE_DIR = Path(__file__).resolve().parents[2]
plotsSavePath = BASE_DIR / "plots"
plotDpi = 350
plotFormat = 'pdf'
ENGLISH_TILE_URL = ("https://wprd0{s}.is.autonavi.com/appmaptile"
                    "?lang=en&size=1&scale=1&style=7&x={x}&y={y}&z={z}")
ENGLISH_TILE_ATTR = "Map data © AutoNavi (Gaode) | Tiles for English mode"


def _save_plot(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, format=plotFormat, dpi=plotDpi)

def draw_grids_locations_multi_boxplot_pois(transitGridsGdfList,poisGridsGdfList,basicInfoList,plotInfo={}):
    for i, basicInfo in enumerate(basicInfoList):
        area = basicInfo['area']
        topLeft = basicInfo['topLeft']
        bottomRight = basicInfo['bottomRight']
        resolution = basicInfo['resolution']
        poisMinList = basicInfo['poisMinList']
        poisGridsGdf = poisGridsGdfList[i]
        transitGridsGdf = transitGridsGdfList[i]
        lonStep = (bottomRight[0] - topLeft[0])/resolution
        latDis = (topLeft[1] - bottomRight[1])/resolution
        values = []
        for  poisMin in poisMinList:
            data = np.zeros(resolution*resolution)
            for i in range(0,resolution):
                for j in range(0,resolution):
                    p = Point(topLeft[0]+lonStep/2+lonStep*i,topLeft[1]-latDis/2-latDis*j)
                    poisGridGdf = gpd.sjoin(poisGridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
                    poisGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
                    transitGridGdf = gpd.sjoin(transitGridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
                    transitGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
                    #print(gridGdf)
                    shiftCount = 0
                
                    # print(poisGridGdf)
                    semCounts = []
                    for row in poisGridGdf.itertuples():
                        semCounts.append(row.semTypesCount)
                
                    poisCounts = []
                    for row in transitGridGdf.itertuples():    
                        poisCounts.append(row.poisCount)
                
                    index = 0
                    for row in transitGridGdf.itertuples():
                        if poisCounts[index] >= poisMin and semCounts[index] >= 10:
                            shiftCount = poisCounts[index]
                            break
                        index += 1
                    data[j*resolution+i] = shiftCount
            values.append(data)
        fig, ax = plt.subplots()
        boxprops = dict(linestyle='-', linewidth=3, color='k')
        # medianprops = dict(linestyle='-', linewidth=2.5, color='firebrick')
        ax.boxplot(values,positions=poisMinList,boxprops=boxprops,patch_artist=True)
        #means = [np.mean(data) for data in values]
        #print(means)
        #ax.plot(stMinList,means,marker='s',color='r',linestyle='-',linewidth=1)
        #ax.legend()
    
    
    plt.xlabel('最少转移位置数量locMin')
    plt.ylabel('转移位置数量')
    savePath = plotsSavePath / area / f"grids_pois_multi_box_plot_{area}.{plotFormat}"
    #plt.legend()
    _save_plot(savePath)
    plt.clf()


def draw_grids_locations_multi_boxplot(gridsGdfList,basicInfoList,plotInfo={}):
    for i, basicInfo in enumerate(basicInfoList):
        area = basicInfo['area']
        topLeft = basicInfo['topLeft']
        bottomRight = basicInfo['bottomRight']
        resolution = basicInfo['resolution']
        stMinList = basicInfo['stMinList']
        gridsGdf = gridsGdfList[i]
        lonStep = (bottomRight[0] - topLeft[0])/resolution
        latDis = (topLeft[1] - bottomRight[1])/resolution
        values = []
        for h, stMin in enumerate(stMinList):
            data = np.zeros(resolution*resolution)
            for i in range(0,resolution):
                for j in range(0,resolution):
                    p = Point(topLeft[0]+lonStep/2+lonStep*i,topLeft[1]-latDis/2-latDis*j)
                    gridGdf = gpd.sjoin(gridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
                    gridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
                    #print(gridGdf)
                    shiftCount = 0
                    for row in gridGdf.itertuples():
                        if row[5] >= stMin:
                            shiftCount = row[5]
                            #print(row[2],row[3])
                            break
                    data[j*resolution+i] = shiftCount
            values.append(data)
        fig, ax = plt.subplots()
        boxprops = dict(linestyle='-', linewidth=3, color='k')
        # medianprops = dict(linestyle='-', linewidth=2.5, color='firebrick')
        ax.boxplot(values,positions=stMinList,boxprops=boxprops,patch_artist=True)
        #means = [np.mean(data) for data in values]
        #print(means)
        #ax.plot(stMinList,means,marker='s',color='r',linestyle='-',linewidth=1)
        #ax.legend()
    
    
    plt.xlabel('stMin')
    plt.ylabel('stCount')
    savePath = plotsSavePath / area / f"grids_locations_multi_box_plot_{area}.{plotFormat}"
    #plt.legend()
    _save_plot(savePath)
    plt.clf()

def draw_grids_pois_count_hot_plot_1(transitGridsGdf,poisGridsGdf,basicInfo,privacyWeightDict,epsilon,ep_min,drawSemCount=False):   
    topLeft = basicInfo['topLeft']
    area = basicInfo['area']
    bottomRight = basicInfo['bottomRight']
    resolution = basicInfo['resolution']
    l = basicInfo['l']
    poisMin = basicInfo['poisMin']
    data = np.zeros((resolution,resolution))
    lonStep = (bottomRight[0] - topLeft[0])/resolution
    latDis = (topLeft[1] - bottomRight[1])/resolution
    fmt = None
    for i in range(0,resolution):
        for j in range(0,resolution):
            ep = epsilon
            p = Point(topLeft[0]+lonStep/2+lonStep*i,topLeft[1]-latDis/2-latDis*j)
            poisGridGdf = gpd.sjoin(poisGridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
            poisGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
            transitGridGdf = gpd.sjoin(transitGridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
            transitGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
            #print(gridGdf)
            semTypesCollections = None
            shiftLocations = None
    
            semCounts = []
            semTypesList = []
            semLocsList = []
            for row in poisGridGdf.itertuples():
                semCounts.append(row.semTypesCount)
                semTypesList.append(row.semTypesCollections)
                semLocsList.append(row.poisCollections)
                
            poisCounts = []
            poisList = []
            for row in transitGridGdf.itertuples():    
                poisCounts.append(row.poisCount)
                poisList.append(row.poisCollections)
                
            index = 0
            for row in transitGridGdf.itertuples():
                if poisCounts[index] >= poisMin and semCounts[index] >= l:
                    shiftLocations = semLocsList[index]
                    semTypesCollections = semTypesList[index]
                    break
                index += 1
            
            semLocCount = 0 
            for semTypes in semTypesCollections:
                for sensType , _ in privacyWeightDict.items():
                    id = semTypes.find(sensType)
                    if id == 0:
                        ep -= privacyWeightDict[sensType]   
                        semLocCount += 1
            
            for location in shiftLocations:
                locStr = f"{location.x},{location.y}"
                if locStr in privacyWeightDict.keys():
                    print(locStr)
                    ep -= privacyWeightDict[locStr]
                    semLocCount += 1
            
            if drawSemCount:
                data[j][i] = semLocCount
                fmt = 'g'
            else:
                data[j][i] = ep if ep >= ep_min else ep_min
                fmt= '.4f'
                
    sns.heatmap(data=data, cmap="plasma", xticklabels=[i for i in range(1,resolution+1)], yticklabels=[i for i in range(1,resolution+1)], annot=True,fmt=fmt,annot_kws={"size": 8})
    figSavePath = plotsSavePath / f"grids_epsilons_hot_plot_{resolution}_{area}_l={l}_poisMin={poisMin}_{int(drawSemCount)}.{plotFormat}"
    _save_plot(figSavePath)
    plt.clf() 

def draw_grids_pois_count_hot_plot(transitGridsGdf,poisGridsGdf,basicInfo,needPoisMin = False,drawSemCount=True):   
    topLeft = basicInfo['topLeft']
    area = basicInfo['area']
    bottomRight = basicInfo['bottomRight']
    resolution = basicInfo['resolution']
    l = basicInfo['l']
    poisMin = basicInfo['poisMin']
    data = np.zeros((resolution,resolution))
    if not needPoisMin:
        transitGridsGdf = transitGridsGdf.query(f"resolutions == {resolution}")
        for tp in transitGridsGdf.itertuples():
            j = tp.coordinates[0]
            k = tp.coordinates[1]
            if drawSemCount:
                data[j][k] = tp.semTypesCount
            else:
                data[j][k] = tp.poisCount
    else:
        lonStep = (bottomRight[0] - topLeft[0])/resolution
        latDis = (topLeft[1] - bottomRight[1])/resolution
        for i in range(0,resolution):
            for j in range(0,resolution):
                p = Point(topLeft[0]+lonStep/2+lonStep*i,topLeft[1]-latDis/2-latDis*j)
                poisGridGdf = gpd.sjoin(poisGridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
                poisGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
                transitGridGdf = gpd.sjoin(transitGridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
                transitGridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
                #print(gridGdf)
                shiftCount = 0
                semCount = 0
                
                # print(poisGridGdf)
                semCounts = []
                for row in poisGridGdf.itertuples():
                    semCounts.append(row.semTypesCount)
                
                poisCounts = []
                for row in transitGridGdf.itertuples():    
                    poisCounts.append(row.poisCount)
                
                index = 0
                for row in transitGridGdf.itertuples():
                    if poisCounts[index] >= poisMin and semCounts[index] >= l:
                        shiftCount = poisCounts[index]
                        semCount = semCounts[index]
                        break
                    index += 1
                if drawSemCount:
                    data[j][i] = semCount
                else:
                    data[j][i] = shiftCount
    sns.heatmap(data=data, cmap="plasma", xticklabels=[i for i in range(1,resolution+1)], yticklabels=[i for i in range(1,resolution+1)], annot=True,fmt="g")
    figSavePath = plotsSavePath / f"grids_pois_count_hot_plot_{resolution}_{area}_l={l}_poisMin={poisMin}_{int(drawSemCount)}.{plotFormat}"
    _save_plot(figSavePath)
    plt.clf()            
    
        
def draw_grids_locations_count_hot_plot(gridsGdf,basicInfo,needStMin = False):
    topLeft = basicInfo['topLeft']
    area = basicInfo['area']
    bottomRight = basicInfo['bottomRight']
    resolution = basicInfo['resolution']
    stMin = basicInfo['stMin']
    def is_resolution(row):
        resolutionIndex = row['resolutions']
        resolutionIndexList = resolutionIndex.split(',')
        return int(resolutionIndexList[0]) == resolution
    data = np.zeros((resolution,resolution))
    if not needStMin:
        gridsGdf = gridsGdf.query(f"resolutions == {resolution}")
        for tp in gridsGdf.itertuples():
            j = tp[3][0]
            k = tp[3][1]
            data[j][k] = tp[5]
    else:
        lonStep = (bottomRight[0] - topLeft[0])/resolution
        latDis = (topLeft[1] - bottomRight[1])/resolution
        for i in range(0,resolution):
            for j in range(0,resolution):
                p = Point(topLeft[0]+lonStep/2+lonStep*i,topLeft[1]-latDis/2-latDis*j)
                gridGdf = gpd.sjoin(gridsGdf,gpd.GeoDataFrame(geometry=[p],crs='EPSG:4326'),predicate='contains')
                gridGdf.sort_values(by=["resolutions"],ascending=[False],inplace=True)
                #print(gridGdf)
                shiftCount = 0
                for row in gridGdf.itertuples():
                    if row[5] >= stMin:
                        shiftCount = row[5]
                        #print(row[2],row[3])
                        break
                data[j][i] = shiftCount
    sns.heatmap(data=data, cmap="YlGnBu", xticklabels=[i for i in range(1,resolution+1)], yticklabels=[i for i in range(1,resolution+1)], annot=True,fmt="g")
    figSavePath = plotsSavePath / f"grids_locations_count_hot_plot_{resolution}_{area}_stMin={stMin}.{plotFormat}"
    _save_plot(figSavePath)
    plt.clf()
    

def draw_poinys_in_folium_map(gdfs,colors):
    map = folium.Map(location=[23.15630,113.28000],zoom_start=12, tiles=None)
    folium.TileLayer(tiles=ENGLISH_TILE_URL, attr=ENGLISH_TILE_ATTR,
                     name="GaodeEnglish", control=False,
                     subdomains="1234").add_to(map)
    for i, gdf in enumerate(gdfs):
        for p in gdf['geometry']:
            folium.Marker(
                location=[p.y,p.x],
                icon=folium.Icon(color=colors[i])
                ).add_to(map)
        
    map.save("guangzhou_pois.html")

def draw_pairs_in_folium_map(dfs,colors):
    map = folium.Map(location=[23.15630,113.28000],zoom_start=12, tiles=None)
    folium.TileLayer(tiles=ENGLISH_TILE_URL, attr=ENGLISH_TILE_ATTR,
                     name="GaodeEnglish", control=False,
                     subdomains="1234").add_to(map)
    for df in dfs:
        for row in df.itertuples():
            originPair = row.origin.split(',')
            destinationPair = row.destination.split(',')
            origin = [float(originPair[1]),float(originPair[0])]
            destination = [float(destinationPair[1]),float(destinationPair[0])]
            folium.Marker(
                location=origin,
                icon=folium.Icon(color=colors[0])
            ).add_to(map)
            folium.Marker(
                location=destination,
                icon=folium.Icon(color=colors[1])
            ).add_to(map)
    
    map.save("guangzhou_pois_pairs.html")
    
def draw_location_privacy_lines_plot_1(lps,epsilons,stMins,colors,area):
    for i, stMin in enumerate(stMins):
        stMinlps = lps[i]
        plt.plot(epsilons,stMinlps,color=colors[i],marker='s',label=f"l={stMin}")
    plt.xlabel("ε")
    plt.ylabel("Privacy")
    plt.legend()
    _save_plot(plotsSavePath / f"{area}_1000location_privacy.{plotFormat}")
    plt.clf()
    
def draw_location_privacy_lines_plot_2(lps,epsilons,stMins,colors,area):
    for i, epsilon in enumerate(epsilons):
        epsilonlps = lps[i]
        plt.plot(stMins,epsilonlps,color=colors[i],marker='o',label=f"ε={epsilon}")
    plt.xlabel("stMin")
    plt.ylabel("Privacy")
    plt.legend(ncol=5, loc='upper center', bbox_to_anchor=(0.5, -0.15))
    plt.tight_layout()
    _save_plot(plotsSavePath / f"{area}_1000epsilon_location_privacy.{plotFormat}")
    plt.clf()
    
def draw_service_quality_lines_plot_1(
    sqs,
    ks,
    labels,
    colors,
    area,
    transMode="transmit",
    x_label="query count k",
    distance_label="Distance(km)",
):
    fig, ax = plt.subplots()
    markers = ['o', '.', '*', 's', '^', '<', '>', 'v', '+', 'x', 'D', 'p', '|', '_']
    distances = sqs[-1]
    sqs = sqs[:-1]
    lnss = []
    for i, data in enumerate(sqs):
        label = labels[i]
        lns = ax.plot(ks,data,color=colors[i],marker=markers[i],label=label)
        lnss.append(lns)
    ax.set_ylabel('SRDR,SRTR',color='r')
    ax.set_xlabel(x_label)
    ax.tick_params(axis='y', colors='r')
    axDis = ax.twinx()
    axDis.set_ylabel(distance_label, color='b')
    axDis.tick_params(axis='y', colors='b')
    lnsDis = axDis.plot(ks,distances,color=colors[4],marker=markers[4],label='Distance')
    
    lns = None
    for ln in lnss:
        if lns == None:
            lns = ln
        else:
            lns = lns + ln
    lns = lns + lnsDis
    labs = [l.get_label() for l in lns]
    ax.legend(lns, labs, ncol=5, loc='upper center', bbox_to_anchor=(0.5, -0.15))
    ax.set_xticks(ks)
    ax.set_xticklabels(ks)
    
    ax.grid(True)
    plt.tight_layout()
    _save_plot(plotsSavePath / f"{area}_service_quality_{transMode}.{plotFormat}")
    
    
def draw_srdr_epsilon_comparison(srdr_series, epsilons, labels, colors, area, transMode="driving"):
    fig, ax = plt.subplots()
    markers = ['o', 's', '^', 'D', 'x', '*', 'v', '<', '>', 'p']
    for i, series in enumerate(srdr_series):
        ax.plot(
            epsilons,
            series,
            color=colors[i % len(colors)],
            marker=markers[i % len(markers)],
            label=labels[i],
            linewidth=1.8,
        )
    ax.set_xlabel("ε")
    ax.set_ylabel("SRDR")
    ax.set_xticks(epsilons)
    ax.set_xticklabels(epsilons)
    ax.grid(True)
    ax.legend()
    plt.tight_layout()
    _save_plot(plotsSavePath / f"{area}_epsilons_{transMode}_srdr_baselines.{plotFormat}")
    plt.clf()


def draw_semantic_privacy_epsilon_comparison(
    ssr_series,
    epsilons,
    labels,
    colors,
    area,
    transMode="driving",
    ylabel="Semantic Re-ID Rate (SSR)",
    output_suffix="semantic_reid_baselines",
):
    fig, ax = plt.subplots()
    markers = ['o', 's', '^', 'D', 'x', '*', 'v', '<', '>', 'p']
    for i, series in enumerate(ssr_series):
        ax.plot(
            epsilons,
            series,
            color=colors[i % len(colors)],
            marker=markers[i % len(markers)],
            label=labels[i],
            linewidth=1.8,
        )
    ax.set_xlabel("ε")
    ax.set_ylabel(ylabel)
    ax.set_xticks(epsilons)
    ax.set_xticklabels(epsilons)
    ax.set_ylim(0.0, 1.0)
    ax.grid(True)
    ax.legend()
    plt.tight_layout()
    _save_plot(plotsSavePath / f"{area}_epsilons_{transMode}_{output_suffix}.{plotFormat}")
    plt.clf()


def draw_costs_muliti_bar_plot(timesList,categories,colors,labels):
    fig, ax = plt.subplots()
    num_groups = len(timesList)  # 数据组的数量
    num_categories = len(categories)  # 类别的数量
    x = np.arange(num_categories)  # 类别的位置
    width = 0.8 / num_groups  # 柱状图的
    
    for i, times in enumerate(timesList):
        offset = (i - num_groups / 2) * width + x
        ax.bar(offset,times,width,label=labels[i],color=colors[i])
    
    ax.set_ylabel('时间(ms)')
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    #ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
    #ax.yaxis.set_minor_locator(matplotlib.ticker.AutoMinorLocator(5))
    ax.legend()
    plt.xlabel('隐私预算 ε')
    _save_plot(plotsSavePath / f"_ssss_cal_Stmin_costs.{plotFormat}")
    

def draw_costs_mulitu_bar_plot2(categories,xlabels, datas, xlabel,ylabel,title,tick_step=1, group_gap=0.2, bar_gap=0):
    '''
    labels : x轴坐标标签序列
    datas ：数据集，二维列表，要求列表每个元素的长度必须与labels的长度一致
    tick_step ：默认x轴刻度步长为1，通过tick_step可调整x轴刻度步长。
    group_gap : 柱子组与组之间的间隙，最好为正值，否则组与组之间重叠
    bar_gap ：每组柱子之间的空隙，默认为0，每组柱子紧挨，正值每组柱子之间有间隙，负值每组柱子之间重叠
    '''
    # x为每组柱子x轴的基准位置
    x = np.arange(len(xlabels)) * tick_step
    # group_num为数据的组数，即每组柱子的柱子个数
    group_num = len(datas)
    # group_width为每组柱子的总宽度，group_gap 为柱子组与组之间的间隙。
    group_width = tick_step - group_gap
    # bar_span为每组柱子之间在x轴上的距离，即柱子宽度和间隙的总和
    bar_span = group_width / group_num
    # bar_width为每个柱子的实际宽度
    bar_width = bar_span - bar_gap
    # 绘制柱子
    for index, y in enumerate(datas):
        plt.bar(x + index*bar_span, y, bar_width,label=categories[index])
    plt.ylabel(ylabel)
    plt.xlabel(xlabel)
    # ticks为新x轴刻度标签位置，即每组柱子x轴上的中心位置
    ticks = x + (group_width - bar_span) / 2
    plt.xticks(ticks, xlabels)
    plt.legend(ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.15))
    plt.tight_layout()
    _save_plot(plotsSavePath / f"_essss_{title}.{plotFormat}")

    
    
def draw_semTypes_muliti_bar_plot(semTypeCounts,categories,colors,labels):
    fig, ax = plt.subplots()
    num_groups = len(semTypeCounts)  # 数据组的数量
    num_categories = len(categories)  # 类别的数量
    x = np.arange(num_categories)  # 类别的位置
    width = 0.8 / num_groups  # 柱状图的
    
    axes = [ax]
    if num_groups > 1:
        axes.append(ax.twinx())
    bar_containers = []
    palette = ['#6FA3D4', '#F5B041']
    for i, data in enumerate(semTypeCounts):
        print(data)
        offset = (i - num_groups / 2) * width + x
        axis_index = min(i, len(axes) - 1)
        color = palette[i] if i < len(palette) else colors[i]
        bar = axes[axis_index].bar(offset,data,width,label=labels[i],color=color)
        bar_containers.append(bar)
    
    axes[0].set_ylabel(labels[0], color='black')
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(categories, rotation=45, ha='right', fontsize=8)
    axes[0].tick_params(axis='y', labelcolor='black')
    if num_groups > 1:
        axes[1].set_ylabel(labels[1], color='black')
        axes[1].tick_params(axis='y', labelcolor='black')
    ax.legend(bar_containers, labels)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.tight_layout()
    _save_plot(plotsSavePath / f"_semtypes_bars.{plotFormat}")
    
