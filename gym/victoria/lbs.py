import requests 
import json
import redis
import time

redisClient = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
routePlanKeyPrefix = 'routePlan:'

walking = 'walking'
transit = 'transit'
driving = 'driving'
bicycling = 'bicycling'

shortestDistanceTransitStrategy = 5
fasterTransitStrategy = 0
lowestCostTransitStrategy = 1
leastTransferTransitStrategy = 2

lowestCostDrivingStrategy = 1
commonFasterDrivingStrategy = 2
shortestDistanceDrivingStrategy = 20


def get_amap_api_url_with_transMode(transMode):
    if transMode == walking:
        return 'https://restapi.amap.com/v3/direction/walking'
    if transMode == transit:
        return 'https://restapi.amap.com/v3/direction/transit/integrated'
    if transMode == driving:
        return 'https://restapi.amap.com/v3/direction/driving'
    if transMode == bicycling:
        return 'https://restapi.amap.com/v4/direction/bicycling'
    raise ValueError('Invalid transMode')

def get_amap_api_params(key, origin, destination, transMode, strategy, city):
    params = {
        'key': key,
        'origin': origin,
        'destination': destination,
        'city':city
    }      
    if transMode == transit:
        if strategy ==  shortestDistanceTransitStrategy :
            strategy = 0
        params['strategy'] = strategy
    if transMode == driving:
        if strategy ==  shortestDistanceDrivingStrategy :
            strategy = 2
        params['strategy'] = strategy
    return params

def get_gaode_app_key():
    with open('/home/idagoras/code/RLSM/gym/victoria/keys.txt', 'r') as f:
        return f.readline().strip()

# redisKey: origin,destination,transMode,strategy
# reponseMode: 0: return real-time responese from lbs, 1: return cached response from redis
def get_route_plan(origin, destination,transMode,strategy,city,responseMode=1):
    # get the redis key for the route plan query
    redisKey = routePlanKeyPrefix + origin + ',' + destination + ',' + transMode + ',' + str(strategy)
    # check if the route plan is cached in redis
    if responseMode == 1:
        routePlan = redisClient.get(redisKey)
        if routePlan is not None:
            return json.loads(routePlan)
    # get the amap api url
    amapRpUrl = get_amap_api_url_with_transMode(transMode)
    # get the amap app key
    amapKey = get_gaode_app_key()
    # get the amap api params
    amapParams = get_amap_api_params(amapKey, origin, destination, transMode, strategy, city)
    #print(amapParams)
    # print(amapRpUrl)
    # get the route plan from amap api, default to JSON response
    routePlan = requests.get(amapRpUrl, params=amapParams).json()
    #print(routePlan)
    if transMode  in [transit,driving,walking] and routePlan.get('status') != '1':
        print('route plan not found')
        print(routePlan)
        return None
    if transMode in [bicycling] and routePlan.get('errcode') != 0:
        print('bicycling route plan not found')
        print(routePlan)
        return None
    # cache the route plan in redis, if the route plan is already cached, it will be overwritten for update
    redisClient.set(redisKey, json.dumps(routePlan))
    time.sleep(0.34)
    # return the route plan
    return routePlan

def get_route_plan_performance(origin, destination,transMode,strategy,city):
    startTime = time.process_time()
    # get the amap api url
    amapRpUrl = get_amap_api_url_with_transMode(transMode)
    # get the amap app key
    amapKey = get_gaode_app_key()
    # get the amap api params
    amapParams = get_amap_api_params(amapKey, origin, destination, transMode, strategy, city)
    routePlan = requests.get(amapRpUrl, params=amapParams)
    first_byte_time = time.perf_counter()
    latency = first_byte_time -startTime
    total_transfer = len(routePlan.content) 
    #print(routePlan.content)
    response_time = time.perf_counter() - startTime
    return latency, response_time, total_transfer

def get_busline_info(buslineId):
    redisKey = 'busline:' + buslineId
    buslineInfo = redisClient.get(redisKey)
    if buslineInfo is not None:
        return json.loads(buslineInfo)
    amapApiUrl = "https://restapi.amap.com/v3/bus/lineid"
    params = {
        'key': get_gaode_app_key(),
        'id': buslineId,
        "extensions": "all"
    }
    buslineInfo = requests.get(amapApiUrl, params=params).json()
    if buslineInfo.get('status') != '1':
        return None
    if len(buslineInfo.get("buslines")) == 0:
        return None     
    redisClient.set(redisKey, json.dumps(buslineInfo.get("buslines")[0]))
    return buslineInfo.get("buslines")[0]
    