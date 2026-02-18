import resultAnalyser
import plot


fileCentreDriving1 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileCentreDriving2 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=2_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileCentreDriving3 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=3_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileCentreDriving4 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=4_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileCentreDriving5 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=5_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileCentreDriving6 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=6_epsilon=4_poisMin=10_l=10_driving_results.txt'

fileSuburbDriving1 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileSuburbDriving2 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=2_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileSuburbDriving3 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=3_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileSuburbDriving4 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=4_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileSuburbDriving5 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=5_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileSuburbDriving6 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=6_epsilon=4_poisMin=10_l=10_driving_results.txt'

fileCentreWalking1 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileCentreWalking2 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=2_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileCentreWalking3 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=3_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileCentreWalking4 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=4_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileCentreWalking5 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=5_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileCentreWalking6 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=6_epsilon=4_poisMin=10_l=10_walking_results.txt'

fileSuburbWalking1 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileSuburbWalking2 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=2_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileSuburbWalking3 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=3_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileSuburbWalking4 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=4_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileSuburbWalking5 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=5_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileSuburbWalking6 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=6_epsilon=4_poisMin=10_l=10_walking_results.txt'

fileCentreBicycling1 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicycling2 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=2_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicycling3 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=3_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicycling4 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=4_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicycling5 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=5_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicycling6 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_centre_pois_pairs_k=6_epsilon=4_poisMin=10_l=10_bicycling_results.txt'

fileSuburbBicycling1 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicycling2 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=2_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicycling3 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=3_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicycling4 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=4_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicycling5 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=5_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicycling6 = '/root/autodl-tmp/RLSM/RLSM/results/fixed_guangzhou_suburb_pois_pairs_k=6_epsilon=4_poisMin=10_l=10_bicycling_results.txt'

fileCentreDrivingEpsilons0 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=0_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons2 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=2_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons4 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons6 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=6_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons8 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=8_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons10 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=10_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons12 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=12_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons14 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=14_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons16 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=16_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons18 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=18_poisMin=10_l=10_driving_results.txt'
fileCentreDrivingEpsilons20 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=20_poisMin=10_l=10_driving_results.txt'

fileCentreWalkingEpsilons0 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=0_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons2 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=2_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons4 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons6 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=6_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons8 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=8_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons10 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=10_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons12 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=12_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons14 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=14_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons16 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=16_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons18 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=18_poisMin=10_l=10_walking_results.txt'
fileCentreWalkingEpsilons20 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=20_poisMin=10_l=10_walking_results.txt'

fileCentreBicyclinggEpsilons0 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=0_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons2 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=2_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons4 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons6 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=6_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons8 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=8_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons10 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=10_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons12 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=12_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons14 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=14_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons16 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=16_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons18 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=18_poisMin=10_l=10_bicycling_results.txt'
fileCentreBicyclingEpsilons20 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_centre_pois_pairs_k=1_epsilon=20_poisMin=10_l=10_bicycling_results.txt'

fileSuburbDrivingEpsilons0 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=0_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons2 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=2_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons4 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons6 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=6_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons8 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=8_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons10 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=10_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons12 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=12_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons14 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=14_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons16 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=16_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons18 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=18_poisMin=10_l=10_driving_results.txt'
fileSuburbDrivingEpsilons20 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=20_poisMin=10_l=10_driving_results.txt'

fileSuburbWalkingEpsilons0 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=0_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons2 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=2_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons4 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons6 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=6_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons8 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=8_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons10 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=10_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons12 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=12_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons14 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=14_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons16 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=16_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons18 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=18_poisMin=10_l=10_walking_results.txt'
fileSuburbWalkingEpsilons20 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=20_poisMin=10_l=10_walking_results.txt'

fileSuburbBicyclinggEpsilons0 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=0_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons2 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=2_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons4 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=4_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons6 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=6_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons8 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=8_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons10 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=10_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons12 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=12_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons14 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=14_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons16 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=16_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons18 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=18_poisMin=10_l=10_bicycling_results.txt'
fileSuburbBicyclingEpsilons20 = '/root/autodl-tmp/RLSM/RLSM/results/guangzhou_suburb_pois_pairs_k=1_epsilon=20_poisMin=10_l=10_bicycling_results.txt'


fileCentreDrivings = [fileCentreDriving1,fileCentreDriving2,fileCentreDriving3,fileCentreDriving4,fileCentreDriving5,fileCentreDriving6]
fileCentreWalkings = [fileCentreWalking1,fileCentreWalking2,fileCentreWalking3,fileCentreWalking4,fileCentreWalking5,fileCentreWalking6]
fileCentreBicyclings = [fileCentreBicycling1,fileCentreBicycling2,fileCentreBicycling3,fileCentreBicycling4,fileCentreBicycling5,fileCentreBicycling6]

fileSuburbDrivings = [fileSuburbDriving1,fileSuburbDriving2,fileSuburbDriving3,fileSuburbDriving4,fileSuburbDriving5,fileSuburbDriving6]
fileSuburbWalkings = [fileSuburbWalking1,fileSuburbWalking2,fileSuburbWalking3,fileSuburbWalking4,fileSuburbWalking5,fileSuburbWalking6]
fileSuburbBicyclings = [fileSuburbBicycling1,fileSuburbBicycling2,fileSuburbBicycling3,fileSuburbBicycling4,fileSuburbBicycling5,fileSuburbBicycling6]

fileSuburbDrivingEpsilons = [fileSuburbDrivingEpsilons0,fileSuburbDrivingEpsilons2,fileSuburbDrivingEpsilons4,fileSuburbDrivingEpsilons6,fileSuburbDrivingEpsilons8,fileSuburbDrivingEpsilons10,fileSuburbDrivingEpsilons12,fileSuburbDrivingEpsilons14,fileSuburbDrivingEpsilons16,fileSuburbDrivingEpsilons18,fileSuburbDrivingEpsilons20]
fileSuburbWalkingEpsilons = [fileSuburbWalkingEpsilons0,fileSuburbWalkingEpsilons2,fileSuburbWalkingEpsilons4,fileSuburbWalkingEpsilons6,fileSuburbWalkingEpsilons8,fileSuburbWalkingEpsilons10,fileSuburbWalkingEpsilons12,fileSuburbWalkingEpsilons14,fileSuburbWalkingEpsilons16,fileSuburbWalkingEpsilons18,fileSuburbWalkingEpsilons20]
fileSuburbBicyclingEpsilons = [fileSuburbBicyclinggEpsilons0,fileSuburbBicyclingEpsilons2,fileSuburbBicyclingEpsilons4,fileSuburbBicyclingEpsilons6,fileSuburbBicyclingEpsilons8,fileSuburbBicyclingEpsilons10,fileSuburbBicyclingEpsilons12,fileSuburbBicyclingEpsilons14,fileSuburbBicyclingEpsilons16,fileSuburbBicyclingEpsilons18,fileSuburbBicyclingEpsilons20]

fileCentreDrivingEpsilons = [fileCentreDrivingEpsilons0,fileCentreDrivingEpsilons2,fileCentreDrivingEpsilons4,fileCentreDrivingEpsilons6,fileCentreDrivingEpsilons8,fileCentreDrivingEpsilons10,fileCentreDrivingEpsilons12,fileCentreDrivingEpsilons14,fileCentreDrivingEpsilons16,fileCentreDrivingEpsilons18,fileCentreDrivingEpsilons20]
fileCentreWalkingEpsilons = [fileCentreWalkingEpsilons0,fileCentreWalkingEpsilons2,fileCentreWalkingEpsilons4,fileCentreWalkingEpsilons6,fileCentreWalkingEpsilons8,fileCentreWalkingEpsilons10,fileCentreWalkingEpsilons12,fileCentreWalkingEpsilons14,fileCentreWalkingEpsilons16,fileCentreWalkingEpsilons18,fileCentreWalkingEpsilons20]
fileCentreBicyclingEpsilons = [fileCentreBicyclinggEpsilons0,fileCentreBicyclingEpsilons2,fileCentreBicyclingEpsilons4,fileCentreBicyclingEpsilons6,fileCentreBicyclingEpsilons8,fileCentreBicyclingEpsilons10,fileCentreBicyclingEpsilons12,fileCentreBicyclingEpsilons14,fileCentreBicyclingEpsilons16,fileCentreBicyclingEpsilons18,fileCentreBicyclingEpsilons20]

fileCentrePoiMinsStrategy0= []
fileCentrePoiMinsStrategy1= []
fileCentrePoiMinsStrategy2= []
fileSuburbPoiMinsStrategy0= []
fileSuburbPoiMinsStrategy1= []
fileSuburbPoiMinsStrategy2= []

fileCentrePoiMinsStrategyDict = {
    0:fileCentrePoiMinsStrategy0,
    1:fileCentrePoiMinsStrategy1,
    2:fileCentrePoiMinsStrategy2
}

fileSuburbPoiMinsStrategyDict = {
    0:fileSuburbPoiMinsStrategy0,
    1:fileSuburbPoiMinsStrategy1,
    2:fileSuburbPoiMinsStrategy2
}



sqs = resultAnalyser.analyseFreeData(fileSuburbDrivings)
ks = [1,2,3,4,5,6]
labels = ['SRDR','SRTR','Distance']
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
plot.draw_service_quality_lines_plot_1(sqs,ks,labels,colors,"FIXED_suburb_ks_driving",transMode="driving")

'''
centreDrivings = [[1.2896067580994424, 1.181378600436529, 1.1537306490687698, 1.1520769209967803, 1.130852839104627, 1.123698663549377], [1.3676472653496947, 1.2632740322498548, 1.2616461493465818, 1.2800086671173008, 1.303605572410188, 1.3206475280403338], [0.41977306185738994, 0.4064729981757357, 0.4077157030836282, 0.4092833506201873, 0.4075218498061331, 0.3993720281124078]]
centreWalkings = [[1.1530782529208614, 1.1076934670050391, 1.0837933166747, 1.0791547450855936, 1.0616934601824637, 1.0546591483509438], [1.153019602505879, 1.107631029284184, 1.083749302173252, 1.0791022148836893, 1.0616290576781915, 1.0546221412042094], [0.4129522453417373, 0.40577689183568255, 0.4082130362865846, 0.4014505325829912, 0.41913188273050295, 0.40377908106171545]]
centreBicyclings = [[1.2127279244334364, 1.1209046028888463, 1.0997399198481215, 1.0775736986700135, 1.0449049959222565, 1.0569601403516098], [1.2130233534260824, 1.1210634896738056, 1.0999274954203795, 1.0778026034290245, 1.045146841404851, 1.0570806043772827], [0.4124158981281278, 0.4069698847851157, 0.4100398051660345, 0.3949720302144355, 0.41096702252597267, 0.41125620272379787]]
'''