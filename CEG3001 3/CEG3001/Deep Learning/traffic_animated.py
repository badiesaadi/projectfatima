#!/usr/bin/env python3
"""
Animated Traffic Management System
Real-time visualization with matplotlib
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle, Circle
import numpy as np

class AnimatedTrafficSystem:
    def __init__(self):
        self.step_count = 0
        self.phase_duration = 100
        self.phases = ['NORTH', 'SOUTH', 'EAST', 'WEST']
        self.cycle_step = 0
        
        self.cars_by_lane = {
            'N': [],
            'S': [],
            'E': [],
            'W': []
        }
        
        self.spawn_counter = {'N': 0, 'S': 0, 'E': 0, 'W': 0}
        self.passed_vehicles = 0
        self.total_wait_time = 0
        
        # Setup figure
        self.fig, self.ax = plt.subplots(figsize=(12, 10))
        self.fig.suptitle('Traffic Management System - Animated', fontsize=14, fontweight='bold')
    
    def get_current_phase(self):
        """Get current traffic phase"""
        cycle_position = self.cycle_step % (self.phase_duration * 4)
        phase_index = (cycle_position // self.phase_duration) % 4
        moving_direction = self.phases[phase_index]
        moving_dirs = [moving_direction]
        stopped_dirs = [d for d in ['N', 'S', 'E', 'W'] if d != moving_direction]
        return moving_direction, moving_dirs, stopped_dirs
    
    def spawn_vehicle(self, direction):
        """Spawn a new vehicle"""
        lane_offset = np.random.choice([-15, 0, 15])
        
        if direction == 'N':
            new_car = {
                'id': f'N_{len(self.cars_by_lane["N"])}',
                'x': lane_offset,
                'y': -100,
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
        """Update vehicle positions"""
        for direction in ['N', 'S', 'E', 'W']:
            for car in self.cars_by_lane[direction][:]:
                if car['passed']:
                    continue
                
                stop_line_pos = 25
                
                if direction == 'N':
                    is_at_stop_line = car['y'] >= stop_line_pos - 5
                elif direction == 'S':
                    is_at_stop_line = car['y'] <= -stop_line_pos + 5
                elif direction == 'E':
                    is_at_stop_line = car['x'] >= stop_line_pos - 5
                else:
                    is_at_stop_line = car['x'] <= -stop_line_pos + 5
                
                can_proceed = direction in moving_dirs
                
                min_distance = 18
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
                    MOVEMENT_SPEED = 4.5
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
                    JUNCTION_SPEED = 5.0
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
                    if is_at_stop_line or car_ahead_blocking:
                        car['stopped'] = True
                        car['wait_time'] += 1
                        self.total_wait_time += 1
                    else:
                        car['stopped'] = False
    
    def draw_frame(self):
        """Draw current frame"""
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
        
        # Junction
        self.ax.add_patch(Rectangle((-25, -25), 50, 50, facecolor='#FFD700', alpha=0.2))
        
        # Get traffic phase
        phase_name, moving_dirs, stopped_dirs = self.get_current_phase()
        
        # Draw traffic lights
        light_pos = {
            'N': (-35, 0),
            'S': (45, 0),
            'E': (0, 45),
            'W': (0, -45)
        }
        
        for direction, (x, y) in light_pos.items():
            if direction in moving_dirs:
                self.ax.add_patch(Circle((x, y), 8, color='#00DD00', ec='black', linewidth=2))
                self.ax.text(x, y-18, 'GO', ha='center', fontsize=8, fontweight='bold', color='#00AA00')
            else:
                self.ax.add_patch(Circle((x, y), 8, color='#FF2200', ec='black', linewidth=2))
                self.ax.text(x, y-18, 'STOP', ha='center', fontsize=8, fontweight='bold', color='#CC0000')
        
        # Draw vehicles
        for direction in ['N', 'S', 'E', 'W']:
            for car in self.cars_by_lane[direction]:
                if car['passed']:
                    continue
                
                if car['stopped']:
                    color = '#FF4444'
                else:
                    color = '#44DD44'
                
                if direction in ['N', 'S']:
                    rect = Rectangle((car['x'] - 6, car['y'] - 10), 12, 20,
                                   facecolor=color, edgecolor='black', linewidth=0.5)
                    self.ax.add_patch(rect)
                else:
                    rect = Rectangle((car['x'] - 10, car['y'] - 6), 20, 12,
                                   facecolor=color, edgecolor='black', linewidth=0.5)
                    self.ax.add_patch(rect)
        
        # Info text
        info = f"Phase: {phase_name} | Passed: {self.passed_vehicles} | Step: {self.step_count}"
        self.ax.text(0, 210, info, ha='center', fontsize=10, fontweight='bold',
                    bbox=dict(boxstyle='round', facecolor='#FFFFCC', alpha=0.9))
    
    def update_frame(self, frame):
        """Update animation frame"""
        spawn_interval = 12
        if self.step_count % spawn_interval == 0:
            for direction in ['N', 'S', 'E', 'W']:
                self.spawn_vehicle(direction)
        
        # Get phase and update
        phase_name, moving_dirs, stopped_dirs = self.get_current_phase()
        self.update_vehicles(moving_dirs, stopped_dirs)
        
        # Draw
        self.draw_frame()
        
        self.cycle_step += 1
        self.step_count += 1
        
        return self.ax,

def main():
    print("\n" + "="*80)
    print("ANIMATED TRAFFIC MANAGEMENT SYSTEM")
    print("="*80)
    print("""
    Creating animated traffic simulation...
    Generating animation.gif with vehicles moving through intersection
    
    Features:
    - Real-time vehicle movement
    - One direction at a time traffic control
    - Queue formation at stop lines
    - Unlimited vehicle spawning
    - Dynamic traffic light phases
    """)
    print("="*80 + "\n")
    
    sim = AnimatedTrafficSystem()
    
    # Create animation
    print("Creating animation (this may take a moment)...")
    anim = FuncAnimation(sim.fig, sim.update_frame, frames=400, 
                        interval=50, blit=True, repeat=True)
    
    # Save as gif
    writer = PillowWriter(fps=20)
    anim.save('traffic_animation.gif', writer=writer)
    
    print("SUCCESS! Animation saved to: traffic_animation.gif")
    print(f"Total vehicles passed: {sim.passed_vehicles}")
    print(f"Total wait time: {sim.total_wait_time} steps\n")

if __name__ == "__main__":
    main()
