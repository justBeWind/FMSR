import sys , os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(base_dir)

import gym.envs.GeoGraphyEnv as GeoGraphyEnv
from gymnasium.envs.registration import register
import gymnasium as gym
from shapely import Point
import gym.agent.GeoAgent as GeoAgent
import tqdm
import numpy as np
from matplotlib import pyplot as plt

def main():
    register(
        id = "gym/ContinuousGeoEnv-v0",
        entry_point="gym.envs.GeoGraphyEnv:ContinuousGeoEnv",
        max_episode_steps=100_000,
    )
    p = Point(23.1677812,113.2452644)
    wayPath = '/home/idagoras/code/MapService/广州_osm/广州_osm_ways.shp'
    wayNodePath = '/home/idagoras/code/MapService/广州_osm/广州_osm_points.shp'
    osmPath = '/home/idagoras/code/MapService/map.osm'
    semTreePath = '/root/autodl-tmp/RLSM/RLSM/gym/sem/semantic_tree.xml'
    env = gym.make("gym/ContinuousGeoEnv-v0",
                osmPath=osmPath,
                wayNodePath=wayNodePath,
                wayPath=wayPath,
                semPath=semTreePath,
                minimum_sem_types_k=5,
                minimum_sem_average_distances=2,
                maximum_road_extract_distance=2000,
                weights=[0.4,0.3]
                )
    learning_rate = 0.01
    n_episodes = 10000
    start_epsilon = 1.0
    epsilon_decay = start_epsilon / (n_episodes / 2)  # reduce the exploration over time
    final_epsilon = 0.1

    agent = GeoAgent.GeoAgent(
        env=env,
        learning_rate=learning_rate,
        initial_epsilon=start_epsilon,
        epsilon_decay=epsilon_decay,
        final_epsilon=final_epsilon,
        )
    
    return_queue = []
    length_queue = []
    for episode in tqdm.tqdm(range(n_episodes)):
        obs, _ = env.reset()
        done = False
        steps = 0
        total_reward = 0.0
        while not done:
            steps += 1
            action = agent.get_action(obs)
            print(action)
            next_obs, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            print(info)
            # update the agent
            agent.update(obs, action, reward, terminated, next_obs)

            # update if the environment is done and the current obs
            done = terminated or truncated
            obs = next_obs
        return_queue.append(total_reward)
        length_queue.append(steps)
        agent.decay_epsilon()
    
    # visualize the episode rewards, episode length and training error in one figure
    fig, axs = plt.subplots(1, 3, figsize=(20, 8))

# np.convolve will compute the rolling mean for 100 episodes

    axs[0].plot(return_queue)
    axs[0].set_title("Episode Rewards")
    axs[0].set_xlabel("Episode")
    axs[0].set_ylabel("Reward")

    axs[1].plot(length_queue)
    axs[1].set_title("Episode Lengths")
    axs[1].set_xlabel("Episode")
    axs[1].set_ylabel("Length")

    axs[2].plot(agent.training_error)
    axs[2].set_title("Training Error")
    axs[2].set_xlabel("Episode")
    axs[2].set_ylabel("Temporal Difference")

    plt.tight_layout()
    plt.savefig('training.png')
    
# print(agent.q_values)    

    
if __name__ == "__main__":
    main()