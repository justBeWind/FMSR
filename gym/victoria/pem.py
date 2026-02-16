import numpy as np
from geopy.distance import great_circle

def choice(shiftLocations,origin,epsilon,k):
    probs = np.array([])
    total = 0 
    for shiftLocation in shiftLocations:
        distance = great_circle((shiftLocation.y,shiftLocation.x),(origin[1],origin[0])).kilometers
        probability = np.exp(-(epsilon*distance)/2)
        total += probability
        probs = np.append(probs,probability)
    probs = probs/total
    #print(probs)
    return np.random.choice(shiftLocations,size=k,p=probs)


def probs(shiftLocations,origin,epsilon,phi):
    probs = np.array([])
    total = 0 
    for shiftLocation in shiftLocations:
        distance = great_circle((shiftLocation.y,shiftLocation.x),(origin[1],origin[0])).kilometers
        probability = np.exp(-(epsilon*distance)/2)
        total += probability
        probs = np.append(probs,probability)
    probs = probs/total
    probs = probs*phi
    return probs