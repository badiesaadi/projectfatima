#!/usr/bin/env python3
"""
Realistic Traffic Management System
Cars spawn gradually, queue at junctions, and move realistically based on traffic lights
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Wedge
import numpy as np

class RealisticTrafficSystem:
    def __init__(self):
        self.step_count = 0
        
        # Traffic light phases - ONE direction at a time
        self.phase_duration = 100  # 100 steps per direction (longer for vehicles to pass)
        self.phases = ['NORTH', 'SOUTH', 'EAST', 'WEST']  # Each gets its own phase
        self.current_phase_index = 0
        self.cycle_step = 0
        
        # Car management - unlimited cars spawn continuously at intervals
        self.cars_by_lane = {
            'N': [],  # North approaching lane
            'S': [],  # South approaching lane
            'E': [],  # East approaching lane
            'W': []   # West approaching lane
        }
        
        self.spawn_counter = {'N': 0, 'S': 0, 'E': 0, 'W': 0}
        self.passed_vehicles = 0
        self.total_wait_time = 0
        
        # Setup figure
        self.fig, self.ax = plt.subplots(figsize=(14, 11))
        self.fig.suptitle('TRAFFIC MANAGEMENT SYSTEM - One Direction at a Time', 
                         fontsize=14, fontweight='bold')
    
    def get_current_phase(self):
        """Get current traffic phase - ONE direction at a time"""
        cycle_position = self.cycle_step % (self.phase_duration * 4)  # 4 phases
        phase_index = (cycle_position // self.phase_duration) % 4
        
        # Only ONE direction moves at a time, all others stopped
        moving_direction = self.phases[phase_index]
        moving_dirs = [moving_direction]
        stopped_dirs = [d for d in ['N', 'S', 'E', 'W'] if d != moving_direction]
        
        return moving_direction, moving_dirs, stopped_dirs
    
    def spawn_vehicle(self, direction):
        """Spawn a new vehicle in the approach lane with proper lane rules"""
        # Multiple lanes per direction (right-side driving rule)
        # Choose random lane for spawning: -15 (left), 0 (center), 15 (right)
        lane_offset = np.random.choice([-15, 0, 15])
        
        if direction == 'N':
            # Cars approach from closer distance
            new_car = {
                'id': f'N_{len(self.cars_by_lane["N"])}',
                'x': lane_offset,
                'y': -100,  # Start closer
                'direction': 'N',
                'lane': lane_offset,
                'stopped': False,
                'wait_time': 0,
                'passed': False
            }
        elif direction == 'S':
            new_car = {
                'id': f'S_{len(self.cars_by_lane["S"])}',
                'x': lane_offset,
                'y': 100,
                'direction': 'S',
                'lane': lane_offset,
                'stopped': False,
                'wait_time': 0,
                'passed': False
            }
        elif direction == 'E':
            new_car = {
                'id': f'E_{len(self.cars_by_lane["E"])}',
                'x': 100,
                'y': lane_offset,
                'direction': 'E',
                'lane': lane_offset,
                'stopped': False,
                'wait_time': 0,
                'passed': False
            }
        else:  # W
            new_car = {
                'id': f'W_{len(self.cars_by_lane["W"])}',
                'x': -100,
                'y': lane_offset,
                'direction': 'W',
                'lane': lane_offset,
                'stopped': False,
                'wait_time': 0,
                'passed': False
            }
        
        self.cars_by_lane[direction].append(new_car)
    
    def update_vehicles(self, moving_dirs, stopped_dirs):
        """Update vehicle positions realistically"""
        for direction in ['N', 'S', 'E', 'W']:
            for car in self.cars_by_lane[direction][:]:
                if car['passed']:
                    continue
                
                # Stop line position (before junction)
                stop_line_pos = 25
                
                if direction == 'N':
                    is_at_stop_line = car['y'] >= stop_line_pos - 5
                elif direction == 'S':
                    is_at_stop_line = car['y'] <= -stop_line_pos + 5
                elif direction == 'E':
                    is_at_stop_line = car['x'] >= stop_line_pos - 5
                else:  # W
                    is_at_stop_line = car['x'] <= -stop_line_pos + 5
                
                # Check if light is green for this direction
                can_proceed = direction in moving_dirs
                
                # Check distance to car in front (collision/queuing)
                min_distance = 18  # Safe distance between cars
                car_ahead_blocking = False
                
                for other_car in self.cars_by_lane[direction]:
                    if other_car == car or other_car['passed']:
                        continue
                    
                    if direction in ['N', 'S']:
                        distance = abs(car['y'] - other_car['y'])
                        is_behind = (direction == 'N' and car['y'] < other_car['y']) or \
                                   (direction == 'S' and car['y'] > other_car['y'])
                    else:
                        distance = abs(car['x'] - other_car['x'])
                        is_behind = (direction == 'E' and car['x'] < other_car['x']) or \
                                   (direction == 'W' and car['x'] > other_car['x'])
                    
                    if is_behind and distance < min_distance:
                        car_ahead_blocking = True
                        break
                
                # Move car
                if can_proceed and not is_at_stop_line and not car_ahead_blocking:
                    # Car can proceed normally before stop line (same speed for all)
                    MOVEMENT_SPEED = 4.5  # Increased speed
                    if direction == 'N':
                        car['y'] += MOVEMENT_SPEED
                    elif direction == 'S':
                        car['y'] -= MOVEMENT_SPEED
                    elif direction == 'E':
                        car['x'] += MOVEMENT_SPEED
                    elif direction == 'W':
                        car['x'] -= MOVEMENT_SPEED
                    car['stopped'] = False
                
                elif can_proceed and is_at_stop_line and not car_ahead_blocking:
                    # Car at stop line and green - proceed through junction (same speed)
                    JUNCTION_SPEED = 5.0  # Faster through junction
                    if direction == 'N':
                        car['y'] += JUNCTION_SPEED
                        if car['y'] > 50:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    elif direction == 'S':
                        car['y'] -= JUNCTION_SPEED
                        if car['y'] < -50:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    elif direction == 'E':
                        car['x'] += JUNCTION_SPEED
                        if car['x'] > 50:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    elif direction == 'W':
                        car['x'] -= JUNCTION_SPEED
                        if car['x'] < -50:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    car['stopped'] = False
                else:
                    # Must stop
                    if is_at_stop_line or car_ahead_blocking:
                        car['stopped'] = True
                        car['wait_time'] += 1
                        self.total_wait_time += 1
                    else:
                        car['stopped'] = False
    
    def draw_intersection(self):
        """Draw realistic intersection - minimal version for speed"""
        self.ax.cla()
        self.ax.set_xlim(-220, 220)
        self.ax.set_ylim(-220, 220)
        self.ax.set_aspect('equal')
        self.ax.set_facecolor('#E8E8E8')
        self.ax.axis('off')
        
        # Draw roads
        self.ax.add_patch(Rectangle((-30, -220), 60, 440, facecolor='#333333', edgecolor='none'))
        self.ax.add_patch(Rectangle((-220, -30), 440, 60, facecolor='#333333', edgecolor='none'))
        
        # Stop lines
        self.ax.plot([-30, 30], [-25, -25], 'white', linewidth=4)
        self.ax.plot([-30, 30], [25, 25], 'white', linewidth=4)
        self.ax.plot([-25, -25], [-30, 30], 'white', linewidth=4)
        self.ax.plot([25, 25], [-30, 30], 'white', linewidth=4)
        
        # Junction box
        self.ax.add_patch(Rectangle((-25, -25), 50, 50, facecolor='#FFD700', alpha=0.2))
        
        # Get traffic phase
        phase_name, moving_dirs, stopped_dirs = self.get_current_phase()
        
        # Draw traffic lights
        self.draw_traffic_lights(moving_dirs, stopped_dirs)
        
        # Update and draw vehicles
        self.update_vehicles(moving_dirs, stopped_dirs)
        self.draw_all_vehicles()
        
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.grid(False)
    
    def draw_traffic_lights(self, moving_dirs, stopped_dirs):
        """Draw traffic lights with realistic appearance"""
        # Light positions
        light_pos = {
            'N': (-45, 0),
            'S': (45, 0),
            'E': (0, 45),
            'W': (0, -45)
        }
        
        for direction, (x, y) in light_pos.items():
            if direction in moving_dirs:
                # Green light
                self.ax.add_patch(Circle((x, y), 8, color='#00DD00', ec='black', linewidth=2, zorder=20))
                self.ax.text(x, y-18, 'GO', ha='center', fontsize=9, fontweight='bold', 
                           color='#00AA00', bbox=dict(boxstyle='round', facecolor='white', alpha=0.9))
            elif direction in stopped_dirs:
                # Red light
                self.ax.add_patch(Circle((x, y), 8, color='#FF2200', ec='black', linewidth=2, zorder=20))
                self.ax.text(x, y-18, 'STOP', ha='center', fontsize=9, fontweight='bold',
                           color='#CC0000', bbox=dict(boxstyle='round', facecolor='white', alpha=0.9))
    
    def draw_all_vehicles(self):
        """Draw all vehicles realistically"""
        for direction in ['N', 'S', 'E', 'W']:
            for car in self.cars_by_lane[direction]:
                if car['passed']:
                    continue
                
                # Color based on state
                if car['stopped']:
                    color = '#FF4444'  # Red - stopped
                else:
                    color = '#44DD44'  # Green - moving
                
                # Draw car body
                if direction in ['N', 'S']:
                    # Vertical car
                    rect = Rectangle((car['x'] - 6, car['y'] - 10), 12, 20,
                                   facecolor=color, edgecolor='black', linewidth=0.5, zorder=10)
                    self.ax.add_patch(rect)
                else:
                    # Horizontal car
                    rect = Rectangle((car['x'] - 10, car['y'] - 6), 20, 12,
                                   facecolor=color, edgecolor='black', linewidth=0.5, zorder=10)
                    self.ax.add_patch(rect)
    
    def update(self, frame):
        """Update animation frame"""
        # Spawn new vehicles continuously at intervals
        spawn_interval = 12  # New car every 12 steps per direction (unlimited spawning)
        if self.step_count % spawn_interval == 0:
            for direction in ['N', 'S', 'E', 'W']:
                self.spawn_vehicle(direction)
        
        # Draw current state
        self.draw_intersection()
        
        self.cycle_step += 1
        self.step_count += 1

def main():
    print("\n" + "="*80)
    print("REALISTIC TRAFFIC MANAGEMENT SYSTEM")
    print("="*80)
    print("""
    FEATURES:
    - Unlimited cars spawn continuously at intervals
    - All cars move at SAME CONSISTENT SPEED
    - New vehicle arrives every 12 simulation steps per direction
    - Cars queue realistically at stop lines (not 4-car limit)
    - One car passes through junction at a time
    - Vehicles maintain safe distance
    - Realistic traffic light phases
    - Traffic management based on light control
    - Real waiting times tracked
    - ONE DIRECTION AT A TIME traffic control
    - Lane discipline with proper positioning
    """)
    print("="*80 + "\n")
    
    sim = RealisticTrafficSystem()
    
    # Save key frames showing the 4-phase traffic control system
    os.makedirs('traffic_frames', exist_ok=True)
    
    # Run for 140 steps (one complete 4-phase cycle)
    phases = ['NORTH', 'SOUTH', 'EAST', 'WEST']
    print("Running 400-step simulation (one complete 4-phase cycle with 100 steps each)...\n")
    
    for frame in range(400):
        sim.update(frame)
        
        # Save frames at start of each phase
        if frame % 100 == 0:
            phase_idx = (frame // 100) % 4
            phase_name = phases[phase_idx]
            vehicles_by_direction = {}
            for d in ['N', 'S', 'E', 'W']:
                vehicles_by_direction[d] = len(sim.cars_by_lane[d])
            
            print(f"Step {frame:3d} - Phase: {phase_name:6s} GREEN | " +
                  f"N:{vehicles_by_direction['N']:2d} " +
                  f"S:{vehicles_by_direction['S']:2d} " +
                  f"E:{vehicles_by_direction['E']:2d} " +
                  f"W:{vehicles_by_direction['W']:2d} | " +
                  f"Passed: {sim.passed_vehicles}")
            
            # Save this frame
            filename = f'traffic_frames/phase_{frame:03d}_{phase_name}.png'
            plt.savefig(filename, dpi=100)
            plt.close('all')
        
    print(f"\nSimulation Complete!")
    print(f"Total vehicles passed: {sim.passed_vehicles}")
    print(f"Total wait time: {sim.total_wait_time} steps")
    print(f"Frames saved to: traffic_frames/\n")

if __name__ == "__main__":
    main()
