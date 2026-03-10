"""
Mock SUMO Environment for Testing
Simulates SUMO without requiring SUMO installation
Useful for debugging and testing the traffic management system
"""

import numpy as np
import random
from collections import deque


class MockTraci:
    """Mock TraCI interface for testing without SUMO"""
    
    def __init__(self):
        self.vehicles = {}
        self.edges = {}
        self.traffic_lights = {}
        self.simulation_step = 0
        
    def simulationStep(self):
        """Advance simulation by one step"""
        self.simulation_step += 1
        # Update vehicle positions and waiting times
        for veh_id in list(self.vehicles.keys()):
            if random.random() < 0.1:  # 10% chance vehicle moves or exits
                del self.vehicles[veh_id]
            else:
                # Randomly increase waiting time
                self.vehicles[veh_id]['wait_time'] += random.randint(0, 2)
    
    def getIDList(self):
        """Get list of all vehicles"""
        return list(self.vehicles.keys())
    
    def vehicle(self):
        """Vehicle API"""
        return MockVehicleAPI(self.vehicles)
    
    def edge(self):
        """Edge API"""
        return MockEdgeAPI(self.edges)
    
    def trafficlight(self):
        """Traffic light API"""
        return MockTrafficLightAPI(self.traffic_lights)
    
    def close(self):
        """Close connection"""
        pass


class MockVehicleAPI:
    """Mock Vehicle API"""
    
    def __init__(self, vehicles):
        self.vehicles = vehicles
    
    def getIDList(self):
        return list(self.vehicles.keys())
    
    def getLanePosition(self, veh_id):
        return self.vehicles[veh_id].get('position', 0)
    
    def getLaneID(self, veh_id):
        return self.vehicles[veh_id].get('lane', 'N2TL_0')
    
    def getRoadID(self, veh_id):
        return self.vehicles[veh_id].get('road', 'N2TL')
    
    def getAccumulatedWaitingTime(self, veh_id):
        return self.vehicles[veh_id].get('wait_time', 0)


class MockEdgeAPI:
    """Mock Edge API"""
    
    def __init__(self, edges):
        self.edges = edges
    
    def getLastStepHaltingNumber(self, edge_id):
        return self.edges.get(edge_id, 0)


class MockTrafficLightAPI:
    """Mock Traffic Light API"""
    
    def __init__(self, traffic_lights):
        self.traffic_lights = traffic_lights
    
    def setPhase(self, tl_id, phase):
        self.traffic_lights[tl_id] = phase


class MockSumoEnv:
    """
    Mock SUMO Environment for standalone testing
    Simulates a 4-way intersection without SUMO
    """
    
    def __init__(self, max_steps=5400):
        self.max_steps = max_steps
        self.SUMO_INT_LANE_LENGTH = 500
        self.num_states = 80
        
        self.current_state = None
        self.curr_wait_time = 0
        self.steps = 0
        
        # Mock data
        self.mock_traci = MockTraci()
        self._init_mock_vehicles()
        
    def _init_mock_vehicles(self):
        """Initialize mock vehicles"""
        roads = ['N2TL', 'S2TL', 'E2TL', 'W2TL']
        lanes = [f'{road}_{i}' for road in roads for i in range(4)]
        
        for i in range(100):
            veh_id = f'veh_{i}'
            lane = random.choice(lanes)
            road = '_'.join(lane.split('_')[:-1])
            self.mock_traci.vehicles[veh_id] = {
                'lane': lane,
                'road': road,
                'position': random.randint(100, 500),
                'wait_time': random.randint(0, 100)
            }
    
    def start(self):
        """Start simulation"""
        self.current_state = self._encode_env_state()
        return self.current_state
    
    def reset(self):
        """Reset simulation"""
        self.steps = 0
        self.curr_wait_time = 0
        self._init_mock_vehicles()
        self.current_state = self._encode_env_state()
        return self.current_state
    
    def step(self, num_steps=1):
        """Execute simulation steps"""
        for _ in range(num_steps):
            self.mock_traci.simulationStep()
        
        self.steps += num_steps
        self.current_state = self._encode_env_state()
        
        new_wait_time = self._get_waiting_time()
        reward = 0.9 * self.curr_wait_time - new_wait_time
        self.curr_wait_time = new_wait_time
        
        is_terminal = self.steps >= self.max_steps
        
        return (reward, self.current_state, is_terminal)
    
    def _get_waiting_time(self):
        """Get total waiting time"""
        incoming_roads = ["E2TL", "N2TL", "W2TL", "S2TL"]
        total_waiting_time = 0
        
        for veh_id in self.mock_traci.getIDList():
            wait_time_car = self.mock_traci.vehicles[veh_id]['wait_time']
            road_id = self.mock_traci.vehicles[veh_id]['road']
            
            if road_id in incoming_roads:
                total_waiting_time += wait_time_car
        
        return total_waiting_time
    
    def get_intersection_q_per_step(self):
        """Get intersection queue"""
        return random.randint(50, 150)
    
    def _encode_env_state(self):
        """Encode environment state"""
        state = np.zeros(self.num_states)
        
        for veh_id in self.mock_traci.getIDList():
            lane_pos = self.mock_traci.vehicles[veh_id]['position']
            lane_id = self.mock_traci.vehicles[veh_id]['lane']
            lane_pos = self.SUMO_INT_LANE_LENGTH - lane_pos
            
            # Distance binning
            if lane_pos < 7:
                lane_cell = 0
            elif lane_pos < 14:
                lane_cell = 1
            elif lane_pos < 21:
                lane_cell = 2
            elif lane_pos < 28:
                lane_cell = 3
            elif lane_pos < 40:
                lane_cell = 4
            elif lane_pos < 60:
                lane_cell = 5
            elif lane_pos < 100:
                lane_cell = 6
            elif lane_pos < 200:
                lane_cell = 7
            elif lane_pos < 350:
                lane_cell = 8
            else:
                lane_cell = 9
            
            # Lane group assignment
            lane_group = -1
            if lane_id in ['W2TL_0', 'W2TL_1', 'W2TL_2']:
                lane_group = 0
            elif lane_id == 'W2TL_3':
                lane_group = 1
            elif lane_id in ['N2TL_0', 'N2TL_1', 'N2TL_2']:
                lane_group = 2
            elif lane_id == 'N2TL_3':
                lane_group = 3
            elif lane_id in ['E2TL_0', 'E2TL_1', 'E2TL_2']:
                lane_group = 4
            elif lane_id == 'E2TL_3':
                lane_group = 5
            elif lane_id in ['S2TL_0', 'S2TL_1', 'S2TL_2']:
                lane_group = 6
            elif lane_id == 'S2TL_3':
                lane_group = 7
            
            if 0 <= lane_group <= 7:
                if lane_group == 0:
                    veh_position = lane_cell
                else:
                    veh_position = int(str(lane_group) + str(lane_cell))
                
                if veh_position < self.num_states:
                    state[veh_position] = 1
        
        return state
    
    def get_state(self):
        """Get current state"""
        return self.current_state
    
    def __del__(self):
        """Cleanup"""
        pass


if __name__ == "__main__":
    # Test mock environment
    print("Testing Mock SUMO Environment...")
    env = MockSumoEnv(max_steps=100)
    
    state = env.start()
    print(f"Initial state shape: {state.shape}")
    print(f"Initial queue: {env.get_intersection_q_per_step()}")
    
    for step in range(10):
        reward, next_state, done = env.step(1)
        print(f"Step {step}: reward={reward:.2f}, queue={env.get_intersection_q_per_step()}, done={done}")
    
    print("✓ Mock environment working!")
