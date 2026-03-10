#!/usr/bin/env python3
"""
Enhanced Traffic Management GUI with Animation
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Wedge
import numpy as np

class TrafficSimulation:
    def __init__(self):
        self.step_count = 0
        self.phase_duration = 80  # Shorter phases for more movement
        self.phases = ['NORTH', 'SOUTH', 'EAST', 'WEST']
        self.cycle_step = 0
        
        self.cars_by_lane = {'N': [], 'S': [], 'E': [], 'W': []}
        self.passed_vehicles = 0
        self.total_wait_time = 0
        
        # Figure setup
        self.fig = plt.figure(figsize=(16, 12))
        self.ax_main = self.fig.add_subplot(111)
        
    def get_current_phase(self):
        """Get current traffic phase"""
        cycle_position = self.cycle_step % (self.phase_duration * 4)
        phase_index = (cycle_position // self.phase_duration) % 4
        moving_direction = self.phases[phase_index]
        moving_dirs = [moving_direction]
        stopped_dirs = [d for d in ['N', 'S', 'E', 'W'] if d != moving_direction]
        return moving_direction, moving_dirs, stopped_dirs
    
    def spawn_vehicle(self, direction):
        """Spawn new vehicle"""
        lane_offset = np.random.choice([-15, 0, 15])
        
        positions = {
            'N': {'x': lane_offset, 'y': -150},
            'S': {'x': lane_offset, 'y': 150},
            'E': {'x': 150, 'y': lane_offset},
            'W': {'x': -150, 'y': lane_offset}
        }
        
        pos = positions[direction]
        new_car = {
            'id': f'{direction}_{len(self.cars_by_lane[direction])}',
            'x': pos['x'],
            'y': pos['y'],
            'direction': direction,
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
                
                min_distance = 20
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
                
                # Move vehicle
                if can_proceed and not is_at_stop_line and not car_ahead_blocking:
                    speed = 5.0
                    if direction == 'N':
                        car['y'] += speed
                    elif direction == 'S':
                        car['y'] -= speed
                    elif direction == 'E':
                        car['x'] += speed
                    elif direction == 'W':
                        car['x'] -= speed
                    car['stopped'] = False
                
                elif can_proceed and is_at_stop_line and not car_ahead_blocking:
                    speed = 5.5
                    if direction == 'N':
                        car['y'] += speed
                        if car['y'] > 60:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    elif direction == 'S':
                        car['y'] -= speed
                        if car['y'] < -60:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    elif direction == 'E':
                        car['x'] += speed
                        if car['x'] > 60:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    elif direction == 'W':
                        car['x'] -= speed
                        if car['x'] < -60:
                            car['passed'] = True
                            self.passed_vehicles += 1
                    car['stopped'] = False
                else:
                    if is_at_stop_line or car_ahead_blocking:
                        car['stopped'] = True
                        car['wait_time'] += 1
                        self.total_wait_time += 1
    
    def draw_frame(self, frame_num):
        """Draw complete frame with GUI"""
        self.ax_main.clear()
        
        # Set up axes
        self.ax_main.set_xlim(-280, 280)
        self.ax_main.set_ylim(-280, 280)
        self.ax_main.set_aspect('equal')
        self.ax_main.set_facecolor('#FFFFFF')
        self.ax_main.axis('off')
        
        # Draw grass background
        self.ax_main.add_patch(Rectangle((-280, -280), 560, 560, facecolor='#90EE90', edgecolor='none'))
        
        # Draw roads
        self.ax_main.add_patch(Rectangle((-40, -280), 80, 560, facecolor='#333333', edgecolor='none'))
        self.ax_main.add_patch(Rectangle((-280, -40), 560, 80, facecolor='#333333', edgecolor='none'))
        
        # Road markings - yellow center lines
        for y in range(-250, 280, 40):
            self.ax_main.plot([-2, 2], [y, y], color='#FFFF00', linewidth=2)
        for x in range(-250, 280, 40):
            self.ax_main.plot([x, x], [-2, 2], color='#FFFF00', linewidth=2)
        
        # Stop lines - thick white
        self.ax_main.plot([-40, 40], [-25, -25], color='white', linewidth=8)  # S
        self.ax_main.plot([-40, 40], [25, 25], color='white', linewidth=8)    # N
        self.ax_main.plot([-25, -25], [-40, 40], color='white', linewidth=8)  # W
        self.ax_main.plot([25, 25], [-40, 40], color='white', linewidth=8)    # E
        
        # Junction - crosswalk
        self.ax_main.add_patch(Rectangle((-25, -25), 50, 50, facecolor='#CCCCCC', edgecolor='white', linewidth=2))
        
        # Get current phase
        phase_name, moving_dirs, stopped_dirs = self.get_current_phase()
        
        # Draw traffic lights - LARGE and VISIBLE
        light_positions = {
            'N': (-70, 0),    # North facing south
            'S': (70, 0),     # South facing north
            'E': (0, 70),     # East facing west
            'W': (0, -70)     # West facing east
        }
        
        for direction, (lx, ly) in light_positions.items():
            if direction in moving_dirs:
                # Green light - GO
                self.ax_main.add_patch(Circle((lx, ly), 15, color='#00FF00', ec='black', linewidth=3, zorder=50))
                self.ax_main.text(lx, ly, 'GO', ha='center', va='center', fontsize=14, fontweight='bold', color='black', zorder=51)
            else:
                # Red light - STOP
                self.ax_main.add_patch(Circle((lx, ly), 15, color='#FF0000', ec='black', linewidth=3, zorder=50))
                self.ax_main.text(lx, ly, 'STOP', ha='center', va='center', fontsize=10, fontweight='bold', color='white', zorder=51)
        
        # Draw vehicles - LARGE and VISIBLE
        for direction in ['N', 'S', 'E', 'W']:
            for car in self.cars_by_lane[direction]:
                if car['passed']:
                    continue
                
                # Color based on state
                if car['stopped']:
                    color = '#FF3333'  # Bright red
                    edge_color = '#990000'
                else:
                    color = '#33FF33'  # Bright green
                    edge_color = '#009900'
                
                # Draw car body - larger
                if direction in ['N', 'S']:
                    # Vertical car (taller)
                    rect = Rectangle((car['x'] - 8, car['y'] - 15), 16, 30,
                                   facecolor=color, edgecolor=edge_color, linewidth=2, zorder=30)
                    self.ax_main.add_patch(rect)
                    # Headlights
                    self.ax_main.plot(car['x'] - 3, car['y'] + 12, 'o', color='yellow', markersize=3, zorder=31)
                    self.ax_main.plot(car['x'] + 3, car['y'] + 12, 'o', color='yellow', markersize=3, zorder=31)
                else:
                    # Horizontal car (wider)
                    rect = Rectangle((car['x'] - 15, car['y'] - 8), 30, 16,
                                   facecolor=color, edgecolor=edge_color, linewidth=2, zorder=30)
                    self.ax_main.add_patch(rect)
                    # Headlights
                    self.ax_main.plot(car['x'] + 12, car['y'] - 3, 'o', color='yellow', markersize=3, zorder=31)
                    self.ax_main.plot(car['x'] + 12, car['y'] + 3, 'o', color='yellow', markersize=3, zorder=31)
        
        # Draw direction labels
        directions_info = [
            (0, 240, 'NORTH', 'black'),
            (0, -240, 'SOUTH', 'black'),
            (240, 0, 'EAST', 'black'),
            (-240, 0, 'WEST', 'black')
        ]
        
        for x, y, label, color in directions_info:
            self.ax_main.text(x, y, label, ha='center', va='center', fontsize=16, fontweight='bold', 
                            color=color, bbox=dict(boxstyle='round', facecolor='#FFFFCC', alpha=0.8, pad=0.5))
        
        # Draw info panel - large and clear
        info_text = f"""
TRAFFIC MANAGEMENT SYSTEM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Current Phase: {phase_name} (GREEN)
Moving: {', '.join(moving_dirs)}
Stopped: {', '.join(stopped_dirs)}

Statistics:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Vehicles Passed: {self.passed_vehicles}
Current Step: {self.step_count}
Queue Sizes:
  N: {len([c for c in self.cars_by_lane['N'] if not c['passed']])} cars
  S: {len([c for c in self.cars_by_lane['S'] if not c['passed']])} cars
  E: {len([c for c in self.cars_by_lane['E'] if not c['passed']])} cars
  W: {len([c for c in self.cars_by_lane['W'] if not c['passed']])} cars
        """
        
        self.ax_main.text(-280, 260, info_text, fontsize=11, verticalalignment='top',
                        family='monospace', fontweight='bold',
                        bbox=dict(boxstyle='round', facecolor='#FFFFDD', alpha=0.95, 
                                 edgecolor='#FF6600', linewidth=3, pad=1))
        
        # Title
        self.fig.suptitle('Traffic Light Control System - Real-time Simulation', 
                         fontsize=18, fontweight='bold', y=0.98)

    def update_animation(self, frame):
        """Update for animation"""
        # Spawn vehicles
        if self.step_count % 15 == 0:
            for direction in ['N', 'S', 'E', 'W']:
                self.spawn_vehicle(direction)
        
        # Get phase and update
        phase_name, moving_dirs, stopped_dirs = self.get_current_phase()
        self.update_vehicles(moving_dirs, stopped_dirs)
        
        # Draw frame
        self.draw_frame(frame)
        
        self.cycle_step += 1
        self.step_count += 1
        
        return self.ax_main,

def main():
    print("\n" + "="*80)
    print("TRAFFIC MANAGEMENT SYSTEM - ENHANCED GUI")
    print("="*80)
    print("""
    Creating high-quality animated traffic simulation...
    
    Features:
    ✓ Large, clear vehicle representation
    ✓ Real-time vehicle movement visible
    ✓ Traffic light status display
    ✓ Queue statistics
    ✓ Smooth animation with 30 FPS
    ✓ One-at-a-time traffic control
    
    Generating animation (200 frames)...
    """)
    print("="*80 + "\n")
    
    sim = TrafficSimulation()
    
    # Create animation - more frames for smooth playback
    anim = FuncAnimation(sim.fig, sim.update_animation, frames=200, 
                        interval=100, blit=True, repeat=True)
    
    # Save as GIF
    print("Saving animation...")
    writer = PillowWriter(fps=20)
    anim.save('traffic_simulation.gif', writer=writer)
    
    print("\n" + "="*80)
    print("SUCCESS!")
    print("="*80)
    print("Animation saved: traffic_simulation.gif")
    print(f"Total vehicles passed: {sim.passed_vehicles}")
    print(f"Total simulation steps: {sim.step_count}")
    print(f"Final queue sizes: N:{len(sim.cars_by_lane['N'])} S:{len(sim.cars_by_lane['S'])} E:{len(sim.cars_by_lane['E'])} W:{len(sim.cars_by_lane['W'])}")
    print("\nView at: http://localhost:9000/traffic_simulation.gif")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
