import resultAnalyser
import plot



filePath1 = "/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pairs_k=1_epsilon=2.5_stMin=10_results.txt"
filePath2 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pairs_k=2_epsilon=2.5_stMin=10_results.txt'
filePath3 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pairs_k=3_epsilon=2.5_stMin=10_results.txt'
filePath4 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pairs_k=4_epsilon=2.5_stMin=10_results.txt'
filePath5 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pairs_k=5_epsilon=2.5_stMin=10_results.txt'
filePath6 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pairs_k=6_epsilon=2.5_stMin=10_results.txt'

filePath10 = "/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pairs_k=1_epsilon=2.5_stMin=10_results.txt"
filePath20 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pairs_k=2_epsilon=2.5_stMin=10_results.txt'
filePath30 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pairs_k=3_epsilon=2.5_stMin=10_results.txt'
filePath40 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pairs_k=4_epsilon=2.5_stMin=10_results.txt'
filePath50 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pairs_k=5_epsilon=2.5_stMin=10_results.txt'
filePath60 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pairs_k=6_epsilon=2.5_stMin=10_results.txt'


filePathCentrek10 = 'results/guangzhou_centre_pairs_k=1_epsilon=0_stMin=10_results.txt'
filePathCentrek11 = 'results/guangzhou_centre_pairs_k=1_epsilon=2_stMin=10_results.txt'
filePathCentrek12 = 'results/guangzhou_centre_pairs_k=1_epsilon=4_stMin=10_results.txt'
filePathCentrek13 = 'results/guangzhou_centre_pairs_k=1_epsilon=6_stMin=10_results.txt'
filePathCentrek14 = 'results/guangzhou_centre_pairs_k=1_epsilon=8_stMin=10_results.txt'
filePathCentrek16 = 'results/guangzhou_centre_pairs_k=1_epsilon=10_stMin=10_results.txt'
filePathCentrek18 = 'results/guangzhou_centre_pairs_k=1_epsilon=12_stMin=10_results.txt'
filePathCentrek20 = 'results/guangzhou_centre_pairs_k=1_epsilon=14_stMin=10_results.txt'
filePathCentrek22 = 'results/guangzhou_centre_pairs_k=1_epsilon=16_stMin=10_results.txt'
filePathCentrek24 = 'results/guangzhou_centre_pairs_k=1_epsilon=18_stMin=10_results.txt'
filePathCentrek26 = 'results/guangzhou_centre_pairs_k=1_epsilon=20_stMin=10_results.txt'

filePathCentrek210 = 'results/guangzhou_centre_pairs_k=2_epsilon=0_stMin=10_results.txt'
filePathCentrek211 = 'results/guangzhou_centre_pairs_k=2_epsilon=2_stMin=10_results.txt'
filePathCentrek212 = 'results/guangzhou_centre_pairs_k=2_epsilon=4_stMin=10_results.txt'
filePathCentrek213 = 'results/guangzhou_centre_pairs_k=2_epsilon=6_stMin=10_results.txt'
filePathCentrek214 = 'results/guangzhou_centre_pairs_k=2_epsilon=8_stMin=10_results.txt'
filePathCentrek216 = 'results/guangzhou_centre_pairs_k=2_epsilon=10_stMin=10_results.txt'
filePathCentrek218 = 'results/guangzhou_centre_pairs_k=2_epsilon=12_stMin=10_results.txt'
filePathCentrek220 = 'results/guangzhou_centre_pairs_k=2_epsilon=14_stMin=10_results.txt'
filePathCentrek222 = 'results/guangzhou_centre_pairs_k=2_epsilon=16_stMin=10_results.txt'
filePathCentrek224 = 'results/guangzhou_centre_pairs_k=2_epsilon=18_stMin=10_results.txt'
filePathCentrek226 = 'results/guangzhou_centre_pairs_k=2_epsilon=20_stMin=10_results.txt'

filePathCentrek310 = 'results/guangzhou_centre_pairs_k=3_epsilon=0_stMin=10_results.txt'
filePathCentrek311 = 'results/guangzhou_centre_pairs_k=3_epsilon=2_stMin=10_results.txt'
filePathCentrek312 = 'results/guangzhou_centre_pairs_k=3_epsilon=4_stMin=10_results.txt'
filePathCentrek313 = 'results/guangzhou_centre_pairs_k=3_epsilon=6_stMin=10_results.txt'
filePathCentrek314 = 'results/guangzhou_centre_pairs_k=3_epsilon=8_stMin=10_results.txt'
filePathCentrek316 = 'results/guangzhou_centre_pairs_k=3_epsilon=10_stMin=10_results.txt'
filePathCentrek318 = 'results/guangzhou_centre_pairs_k=3_epsilon=12_stMin=10_results.txt'
filePathCentrek320 = 'results/guangzhou_centre_pairs_k=3_epsilon=14_stMin=10_results.txt'
filePathCentrek322 = 'results/guangzhou_centre_pairs_k=3_epsilon=16_stMin=10_results.txt'
filePathCentrek324 = 'results/guangzhou_centre_pairs_k=3_epsilon=18_stMin=10_results.txt'
filePathCentrek326 = 'results/guangzhou_centre_pairs_k=3_epsilon=20_stMin=10_results.txt'

filePathSuburbk10 = 'results/guangzhou_suburb_pairs_k=1_epsilon=0_stMin=10_results.txt'
filePathSuburbk11 = 'results/guangzhou_suburb_pairs_k=1_epsilon=2_stMin=10_results.txt'
filePathSuburbk12 = 'results/guangzhou_suburb_pairs_k=1_epsilon=4_stMin=10_results.txt'
filePathSuburbk13 = 'results/guangzhou_suburb_pairs_k=1_epsilon=6_stMin=10_results.txt'
filePathSuburbk14 = 'results/guangzhou_suburb_pairs_k=1_epsilon=8_stMin=10_results.txt'
filePathSuburbk16 = 'results/guangzhou_suburb_pairs_k=1_epsilon=10_stMin=10_results.txt'
filePathSuburbk18 = 'results/guangzhou_suburb_pairs_k=1_epsilon=12_stMin=10_results.txt'
filePathSuburbk20 = 'results/guangzhou_suburb_pairs_k=1_epsilon=14_stMin=10_results.txt'
filePathSuburbk22 = 'results/guangzhou_suburb_pairs_k=1_epsilon=16_stMin=10_results.txt'
filePathSuburbk24 = 'results/guangzhou_suburb_pairs_k=1_epsilon=18_stMin=10_results.txt'
filePathSuburbk26 = 'results/guangzhou_suburb_pairs_k=1_epsilon=20_stMin=10_results.txt'

filePathSuburbk210 = 'results/guangzhou_suburb_pairs_k=2_epsilon=0_stMin=10_results.txt'
filePathSuburbk211 = 'results/guangzhou_suburb_pairs_k=2_epsilon=2_stMin=10_results.txt'
filePathSuburbk212 = 'results/guangzhou_suburb_pairs_k=2_epsilon=4_stMin=10_results.txt'
filePathSuburbk213 = 'results/guangzhou_suburb_pairs_k=2_epsilon=6_stMin=10_results.txt'
filePathSuburbk214 = 'results/guangzhou_suburb_pairs_k=2_epsilon=8_stMin=10_results.txt'
filePathSuburbk216 = 'results/guangzhou_suburb_pairs_k=2_epsilon=10_stMin=10_results.txt'
filePathSuburbk218 = 'results/guangzhou_suburb_pairs_k=2_epsilon=12_stMin=10_results.txt'
filePathSuburbk220 = 'results/guangzhou_suburb_pairs_k=2_epsilon=14_stMin=10_results.txt'
filePathSuburbk222 = 'results/guangzhou_suburb_pairs_k=2_epsilon=16_stMin=10_results.txt'
filePathSuburbk224 = 'results/guangzhou_suburb_pairs_k=2_epsilon=18_stMin=10_results.txt'
filePathSuburbk226 = 'results/guangzhou_suburb_pairs_k=2_epsilon=20_stMin=10_results.txt'

filePathSuburbk310 = 'results/guangzhou_suburb_pairs_k=3_epsilon=0_stMin=10_results.txt'
filePathSuburbk311 = 'results/guangzhou_suburb_pairs_k=3_epsilon=2_stMin=10_results.txt'
filePathSuburbk312 = 'results/guangzhou_suburb_pairs_k=3_epsilon=4_stMin=10_results.txt'
filePathSuburbk313 = 'results/guangzhou_suburb_pairs_k=3_epsilon=6_stMin=10_results.txt'
filePathSuburbk314 = 'results/guangzhou_suburb_pairs_k=3_epsilon=8_stMin=10_results.txt'
filePathSuburbk316 = 'results/guangzhou_suburb_pairs_k=3_epsilon=10_stMin=10_results.txt'
filePathSuburbk318 = 'results/guangzhou_suburb_pairs_k=3_epsilon=12_stMin=10_results.txt'
filePathSuburbk320 = 'results/guangzhou_suburb_pairs_k=3_epsilon=14_stMin=10_results.txt'
filePathSuburbk322 = 'results/guangzhou_suburb_pairs_k=3_epsilon=16_stMin=10_results.txt'
filePathSuburbk324 = 'results/guangzhou_suburb_pairs_k=3_epsilon=18_stMin=10_results.txt'
filePathSuburbk326 = 'results/guangzhou_suburb_pairs_k=3_epsilon=20_stMin=10_results.txt'

filePaths = [filePath1,filePath2,filePath3,filePath4,filePath5,filePath6]
filePaths1 = [filePath10,filePath20,filePath30,filePath40,filePath50,filePath60]

filePathCentrek1s = [filePathCentrek10,filePathCentrek11,filePathCentrek12,filePathCentrek13,filePathCentrek14,filePathCentrek16,filePathCentrek18,filePathCentrek20,
                    filePathCentrek22,filePathCentrek24,filePathCentrek26]
filePathCentrek2s = [filePathCentrek210,filePathCentrek211,filePathCentrek212,filePathCentrek213,filePathCentrek214,filePathCentrek216,filePathCentrek218,filePathCentrek220,filePathCentrek222,
                    filePathCentrek224,filePathCentrek226]
filePathCentrek3s = [filePathCentrek310,filePathCentrek311,filePathCentrek312,filePathCentrek313,filePathCentrek314,filePathCentrek316,filePathCentrek318,filePathCentrek320,filePathCentrek322,
                    filePathCentrek324,filePathCentrek326]


filePathSuburbk1s = [filePathSuburbk10,filePathSuburbk11,filePathSuburbk12,filePathSuburbk13,filePathSuburbk14,filePathSuburbk16,filePathSuburbk18,filePathSuburbk20,
                    filePathSuburbk22,filePathSuburbk24,filePathSuburbk26]
filePathSuburbk2s = [filePathSuburbk210,filePathSuburbk211,filePathSuburbk212,filePathSuburbk213,filePathSuburbk214,filePathSuburbk216,filePathSuburbk218,filePathSuburbk220,filePathSuburbk222,
                    filePathSuburbk224,filePathSuburbk226]
filePathSuburbk3s = [filePathSuburbk310,filePathSuburbk311,filePathSuburbk312,filePathSuburbk313,filePathSuburbk314,filePathSuburbk316,filePathSuburbk318,filePathSuburbk320,filePathSuburbk322,
                    filePathSuburbk324,filePathSuburbk326]

fileCentreStMinsStrategy0= []
fileCentreStMinsStrategy1= []
fileCentreStMinsStrategy2= []
fileSuburbStMinsStrategy0= []
fileSuburbStMinsStrategy1= []
fileSuburbStMinsStrategy2= []

fileCentreStMinsStrategyDict = {
    0:fileCentreStMinsStrategy0,
    1:fileCentreStMinsStrategy1,
    2:fileCentreStMinsStrategy2
}

fileSuburbStMinsStrategyDict = {
    0:fileSuburbStMinsStrategy0,
    1:fileSuburbStMinsStrategy1,
    2:fileSuburbStMinsStrategy2
}

for st in [0,1,2]:
    for stMin in [5,10,15,20]:
        fileName = f'/root/autodl-tmp/RLSM/RLSM/results/v_guangzhou_centre_pairs_k=1_epsilon=2.5_stMin={stMin}_strategy={st}results.txt'
        fileCentreStMinsStrategyDict[st].append(fileName)
        
for st in [0,1,2]:
    for stMin in [5,10,15,20]:
        fileName = f'/root/autodl-tmp/RLSM/RLSM/results/v_guangzhou_suburb_pairs_k=1_epsilon=2.5_stMin={stMin}_strategy={st}results.txt'
        fileSuburbStMinsStrategyDict[st].append(fileName)


fileCentreEpsilonsStrategy0= []
fileCentreEpsilonsStrategy1= []
fileCentreEpsilonsStrategy2= []
fileSuburbEpsilonsStrategy0= []
fileSuburbEpsilonsStrategy1= []
fileSuburbEpsilonsStrategy2= []

fileCentreEpsilonsStrategyDict = {
    0:fileCentreEpsilonsStrategy0,
    1:fileCentreEpsilonsStrategy1,
    2:fileCentreEpsilonsStrategy2
}

fileSuburbEpsilonsStrategyDict = {
    0:fileSuburbEpsilonsStrategy0,
    1:fileSuburbEpsilonsStrategy1,
    2:fileSuburbEpsilonsStrategy2
}

for st in [0,1,2]:
    for epsilon in [2,4,6,8,10,12,14,16,18,20]:
        fileName = f'/root/autodl-tmp/RLSM/RLSM/results/v_guangzhou_centre_pairs_k=1_epsilon={epsilon}_stMin=10_strategy={st}results.txt'
        if st == 0:
            fileName = f'/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pairs_k=1_epsilon={epsilon}_stMin=10_results.txt'
        fileCentreEpsilonsStrategyDict[st].append(fileName)
        
for st in [0,1,2]:
    for epsilon in [2,4,6,8,10,12,14,16,18,20]:
        fileName = f'/root/autodl-tmp/RLSM/RLSM/results/v_guangzhou_suburb_pairs_k=1_epsilon={epsilon}_stMin=10_strategy={st}results.txt'
        if st == 0:
            fileName = f'/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pairs_k=1_epsilon={epsilon}_stMin=10_results.txt'
        fileSuburbEpsilonsStrategyDict[st].append(fileName)


sqs = resultAnalyser.analyseTransitData(fileSuburbStMinsStrategy2)
ks = [5,10,15,20]
labels = ['RDR','RTR','RCR','RTFR','Distances']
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
print(sqs)
plot.draw_service_quality_lines_plot_1(sqs,ks,labels,colors,"double_fixed_suburb_stMins_strategy2")

times1 = [0.023707595499999985, 0.024174045081967238, 0.026522900500000083, 0.027289987499999996]
times2 = [0.024076276999999975, 0.023702381000000007, 0.024885470499999988, 0.023045367999999988, 0.022062006000000052, 0.024417865499999977, 0.023794737999999992, 0.022674840000000033, 0.022635133499999857, 0.02302619000000168]
times3 = [0.023887842499999987, 0.022005806500000032, 0.021435521000000053, 0.022613134499999965, 0.023854663999999941, 0.0217732700000001, 0.022300652500000059, 0.020955448500000024, 0.021371422000000116, 0.022237755500000116]
times4 = [0.02431597799999996, 0.02694262449999996, 0.028131142500000034, 0.02742407499999997]