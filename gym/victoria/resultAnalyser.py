import json
from geopy.distance import great_circle


def analyseTransitData(filePaths):
    RDRs = []
    RTRs = []
    RCRs = []
    RTFRs = []
    Distances = []
    for filePath in filePaths:
        totalRDR = 0.0
        totalRTR = 0.0
        totalRCR = 0.0
        totalRTFR = 0.0
        totalDistances = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                qualities = result['qualities']
                trueQuality = result['trueQuality']
                for quality in qualities:
                    if quality.get('duration',0) < trueQuality.get('duration',0):
                        trueQuality = quality
                returnQuality  = result['returnQuality']
                shiftPairs = result['shiftPairs']
                rdr = returnQuality['distance']/trueQuality['distance'] if trueQuality['distance'] != 0 else 1
                rcr = returnQuality['cost']/trueQuality['cost'] if trueQuality['cost'] != 0 else 1
                rtr = returnQuality.get('duration',0)/trueQuality.get('duration',0) if trueQuality.get('duration',0) != 0 else 1
                # print(rtr)
                rtfr = returnQuality['transferCount']/trueQuality['transferCount'] if trueQuality['transferCount'] != 0 else 1
                totalRCR += rcr
                totalRDR += rdr
                totalRTFR += rtfr
                totalRTR += rtr
                distance = 0.0
                origin = result['origin']
                destination = result['destination']
                for shiftPair in shiftPairs:
                    dopairs = shiftPair.split(';')
                    originPair = dopairs[0].split(',')
                    destPair = dopairs[1].split(',')
                    distance += great_circle((float(originPair[1]),float(originPair[0])),(origin[1],origin[0])).meters
                    distance += great_circle((float(destPair[1]),float(destPair[0])),(destination[1],destination[0])).meters
                totalDistances += distance/(len(shiftPairs)*2)
        RCRs.append(totalRCR/n)
        RDRs.append(totalRDR/n)
        RTFRs.append(totalRTFR/n)
        RTRs.append(totalRTR/n)
        Distances.append(totalDistances/n/1000)            
    return [RDRs,RTRs,RCRs,RTFRs,Distances]

def analyseTransitData1(filePaths):
    processTimes = []
    totalTimes = []
    for filePath in filePaths:
        totalTime = 0.0
        totalProcessTime = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                processTime = abs(float(result['processTime']))
                time = abs(float(result['time']))     
                totalProcessTime += processTime
                totalTime += time
        processTimes.append(totalProcessTime/n)
        totalTimes.append(totalTime/n)    
    return [processTimes,totalTimes]
            
                
def analyseFreeData(filePaths):
    RDRs = []
    RTRs = []
    Distances = []
    for filePath in filePaths:
        totalRDR = 0.0
        totalRTR = 0.0
        totalDistances = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                trueQuality  = result['trueQuality']
                returnQuality  = result['returnQuality']
                qualities = result['qualities']
                for quality in qualities:
                    if quality.get('duration',0) < trueQuality.get('duration',0):
                        trueQuality = quality
                shiftPairs = result['shiftPairs']
                rdr = int(returnQuality['distance'])/int(trueQuality['distance']) if trueQuality['distance'] != 0 else 1
                rtr = int(returnQuality.get('duration',0))/int(trueQuality.get('duartion',0)) if trueQuality.get('duartion',0) != 0 else 1
                totalRDR += rdr
                totalRTR += rtr
                distance = 0.0
                origin = result['origin']
                destination = result['destination']
                for shiftPair in shiftPairs:
                    dopairs = shiftPair.split(';')
                    originPair = dopairs[0].split(',')
                    destPair = dopairs[1].split(',')
                    distance += great_circle((float(originPair[1]),float(originPair[0])),(origin[1],origin[0])).meters
                    distance += great_circle((float(destPair[1]),float(destPair[0])),(destination[1],destination[0])).meters
                totalDistances += distance/(len(shiftPairs)*2)
        RDRs.append(totalRDR/n)
        RTRs.append(totalRTR/n)
        Distances.append(totalDistances/n/1000)            
    return [RDRs,RTRs,Distances]
                
def analyseFreeData1(filePaths):
    processTimes = []
    totalTimes = []
    for filePath in filePaths:
        totalTime = 0.0
        totalProcessTime = 0.0
        n = 0
        with open(filePath,'r') as file:
            for line in file:
                n += 1
                line = line.strip()
                result = json.loads(line)
                processTime = abs(float(result['processTimes']))
                time = abs(float(result['perTimes']))     
                totalProcessTime += processTime
                totalTime += time
        processTimes.append(totalProcessTime/n)
        totalTimes.append(totalTime/n)    
    return [processTimes,totalTimes]


def analyse_srdr_only(file_paths, max_rows_per_file=None):
    srdrs = []
    for file_path in file_paths:
        total_srdr = 0.0
        n = 0
        with open(file_path, 'r') as file:
            for line in file:
                if max_rows_per_file is not None and n >= max_rows_per_file:
                    break
                line = line.strip()
                if not line:
                    continue
                result = json.loads(line)
                true_quality = result.get('trueQuality', {})
                return_quality = result.get('returnQuality', {})
                true_distance = float(true_quality.get('distance', 0))
                return_distance = float(return_quality.get('distance', 0))
                srdr = return_distance / true_distance if true_distance != 0 else 1.0
                total_srdr += srdr
                n += 1
        if n == 0:
            raise ValueError(f"No valid records found in {file_path}")
        srdrs.append(total_srdr / n)
    return srdrs
