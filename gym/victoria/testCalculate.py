import sys , os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(base_dir)

import time
import lbs
import pandas as pd

centreTopLeft = (113.28000, 23.15630)
centreBottomRight = (113.42000, 23.03300)

suburbTopLeft = (113.28750,23.34322)
suburbBottomRight = (113.38750,23.24322)


dt =  pd.read_csv('/root/autodl-tmp/RLSM/RLSM/dataset/guangzhou_centre_pairs.csv')
rows, _ = dt.shape
stMin = 10
index = 0 
startIndex = 20
maxIndex = 40
times = 0.0
transfers = 0.0
latencies = 0.0
for row in dt.itertuples():
    if index <= maxIndex and index >= startIndex:
        startTime = time.perf_counter()
        originPair = row.origin
        destinationPair = row.destination
        latency, response_time, total_transfer = lbs.get_route_plan_performance(originPair,destinationPair,lbs.transit,lbs.fasterTransitStrategy,"guangzhou")
        time.sleep(1/3)
        endTime = time.perf_counter()
        times += endTime - startTime
        transfers += total_transfer
        latencies += latency
    index += 1
print(f"time:{times/maxIndex},latency:{latencies/maxIndex},total_transfer:{transfers/21}")       



