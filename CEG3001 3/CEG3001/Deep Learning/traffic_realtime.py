#!/usr/bin/env python3
"""
Real-Time Traffic Management System - 4 Cars Per Side
Shows clear traffic control with organized vehicles stopping and moving
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
import numpy as np

class RealTimeTrafficSystem:
    def __init__(self):
        self.step_count = 0
        self.total_reward = 0
        
        # Traffic light phases
        self.phase_duration = 30  # 30 steps per phase
        self.phases = {
            'NS_GREEN': 0,    # North-South moving
            'NS_YELLOW': 1,   # North-South yellow
            'EW_GREEN': 2,    # East-West moving
            'EW_YELLOW': 3    # East-West yellow
        }
        
        # Car positions and states (4 cars per direction)
        self.cars = {
            'N': self._init_cars('N', 4),  # North approach
            'S': self._init_cars('S', 4),  # South approach
            'E': self._init_cars('E', 4),  # East approach
            'W': self._init_cars('W', 4)   # West approach
        }
        
        self.queue_sizes = {'N': 4, 'S': 4, 'E': 4, 'W': 4}
        self.passed_count = 0
        
        # Setup figure
        self.fig, (self.ax_main, self.ax_info) = plt.subplots(1, 2, figsize=(16, 9))
        self.fig.suptitle('🚨 REAL-TIME TRAFFIC MANAGEMENT SYSTEM 🚨', 
                         fontsize=18, fontweight='bold', color='darkred')
        
    def _init_cars(self, direction, count):
        """Initialize cars for a direction"""
        cars = []
        if direction == 'N':
            for i in range(count):
                cars.append({'x': 0, 'y': -80 + i*20, 'passed': False, 'stopped': False})
        elif direction == 'S':
            for i in range(count):
                cars.append({'x': 0, 'y': 80 - i*20, 'passed': False, 'stopped': False})
        elif direction == 'E':
            for i in range(count):
                cars.append({'x': 80 - i*20, 'y': 0, 'passed': False, 'stopped': False})
        elif direction == 'W':
            for i in range(count):
                cars.append({'x': -80 + i*20, 'y': 0, 'passed': False, 'stopped': False})
        return cars
    
    def get_phase_info(self):
        """Get current phase info"""
        cycle_pos = (self.step_count // self.phase_duration) % 4
        if cycle_pos == 0:
            return 'NS_GREEN', f'🟢 NORTH-SOUTH: GO ({self.phase_duration - (self.step_count % self.phase_duration)}s)', ['N', 'S'], ['E', 'W']
        elif cycle_pos == 1:
            return 'NS_YELLOW', f'🟡 NORTH-SOUTH: PREPARE STOP ({self.phase_duration - (self.step_count % self.phase_duration)}s)', [], []
        elif cycle_pos == 2:
            return 'EW_GREEN', f'🟢 EAST-WEST: GO ({self.phase_duration - (self.step_count % self.phase_duration)}s)', ['E', 'W'], ['N', 'S']
        else:
            return 'EW_YELLOW', f'🟡 EAST-WEST: PREPARE STOP ({self.phase_duration - (self.step_count % self.phase_duration)}s)', [], []
    
    def update_cars(self, moving_dirs, stopped_dirs):
        """Update car positions based on current phase"""
        for direction in ['N', 'S', 'E', 'W']:
            for car in self.cars[direction]:
                if not car['passed']:
                    if direction in moving_dirs:
                        # Car is moving
                        if direction == 'N':
                            car['y'] += 2
                            if car['y'] > 25:
                                car['passed'] = True
                                self.passed_count += 1
                        elif direction == 'S':
                            car['y'] -= 2
                            if car['y'] < -25:
                                car['passed'] = True
                                self.passed_count += 1
                        elif direction == 'E':
                            car['x'] += 2
                            if car['x'] > 25:
                                car['passed'] = True
                                self.passed_count += 1
                        elif direction == 'W':
                            car['x'] -= 2
                            if car['x'] < -25:
                                car['passed'] = True
                                self.passed_count += 1
                        car['stopped'] = False
                    else:
                        # Car is stopped (red light)
                        car['stopped'] = True
    
    def draw_intersection(self):
        """Draw the intersection with traffic lights and cars"""
        self.ax_main.clear()
        self.ax_main.set_xlim(-120, 120)
        self.ax_main.set_ylim(-120, 120)
        self.ax_main.set_aspect('equal')
        self.ax_main.set_facecolor('#1a1a1a')
        
        # Draw roads
        # Horizontal road (East-West)
        self.ax_main.add_patch(Rectangle((-120, -20), 240, 40, 
                                         facecolor='#2a2a2a', edgecolor='#555555', linewidth=2))
        # Vertical road (North-South)
        self.ax_main.add_patch(Rectangle((-20, -120), 40, 240, 
                                         facecolor='#2a2a2a', edgecolor='#555555', linewidth=2))
        
        # Intersection
        self.ax_main.add_patch(Rectangle((-20, -20), 40, 40, 
                                         facecolor='#444444', edgecolor='#FFFF00', linewidth=3))
        
        # Stop lines
        self.ax_main.plot([-20, 20], [-22, -22], 'white', linewidth=5)  # South stop line
        self.ax_main.plot([-20, 20], [22, 22], 'white', linewidth=5)    # North stop line
        self.ax_main.plot([-22, -22], [-20, 20], 'white', linewidth=5)  # West stop line
        self.ax_main.plot([22, 22], [-20, 20], 'white', linewidth=5)    # East stop line
        
        # Direction labels with arrows
        self.ax_main.text(0, 105, '↑ NORTH ↑', ha='center', fontsize=12, fontweight='bold',
                         color='#00FF00', bbox=dict(boxstyle='round', facecolor='#003300', alpha=0.9, pad=0.5))
        self.ax_main.text(0, -105, '↓ SOUTH ↓', ha='center', fontsize=12, fontweight='bold',
                         color='#00FF00', bbox=dict(boxstyle='round', facecolor='#003300', alpha=0.9, pad=0.5))
        self.ax_main.text(105, 0, '→ EAST →', ha='center', fontsize=12, fontweight='bold',
                         color='#00FF00', bbox=dict(boxstyle='round', facecolor='#003300', alpha=0.9, pad=0.5))
        self.ax_main.text(-105, 0, '← WEST ←', ha='center', fontsize=12, fontweight='bold',
                         color='#00FF00', bbox=dict(boxstyle='round', facecolor='#003300', alpha=0.9, pad=0.5))
        
        # Draw traffic lights
        phase_name, phase_text, moving, stopped = self.get_phase_info()
        self.draw_traffic_lights(moving, stopped)
        
        # Draw cars
        self.draw_all_cars()
        
        # Draw phase info box
        self.ax_main.text(0, -115, phase_text, ha='center', fontsize=13, fontweight='bold',
                         color='white', bbox=dict(boxstyle='round', facecolor='#000000', alpha=0.9, pad=0.8))
        
        self.ax_main.set_xticks([])
        self.ax_main.set_yticks([])
        self.ax_main.grid(False)
        self.ax_main.set_title('4-WAY INTERSECTION TRAFFIC CONTROL', fontsize=13, fontweight='bold', 
                              color='#FFFF00', pad=15)
    
    def draw_traffic_lights(self, moving_dirs, stopped_dirs):
        """Draw traffic lights"""
        # Traffic light positions
        light_pos = {
            'N': (35, 0),
            'S': (-35, 0),
            'E': (0, 35),
            'W': (0, -35)
        }
        
        for direction, (x, y) in light_pos.items():
            if direction in moving_dirs:
                # GREEN light
                self.ax_main.add_patch(Circle((x, y), 6, color='#00FF00', ec='white', linewidth=2, zorder=10))
                self.ax_main.text(x, y-12, '🟢 GO', ha='center', fontsize=9, fontweight='bold', color='#00FF00')
            elif direction in stopped_dirs:
                # RED light
                self.ax_main.add_patch(Circle((x, y), 6, color='#FF0000', ec='white', linewidth=2, zorder=10))
                self.ax_main.text(x, y-12, '🔴 STOP', ha='center', fontsize=9, fontweight='bold', color='#FF0000')
            else:
                # YELLOW/OFF
                self.ax_main.add_patch(Circle((x, y), 6, color='#444444', ec='white', linewidth=2, zorder=10))
                self.ax_main.text(x, y-12, '•', ha='center', fontsize=16, fontweight='bold', color='#777777')
    
    def draw_all_cars(self):
        """Draw all cars with their status"""
        colors = {
            'moving': '#00FF00',  # Green = moving
            'stopped': '#FF0000', # Red = stopped
            'passed': '#666666'   # Gray = passed
        }
        
        for direction in ['N', 'S', 'E', 'W']:
            for i, car in enumerate(self.cars[direction]):
                if car['passed']:
                    continue  # Don't draw passed cars
                
                # Determine color based on status
                if car['stopped']:
                    color = colors['stopped']
                    status = '⚠ STOP'
                else:
                    color = colors['moving']
                    status = '▶ MOVE'
                
                # Draw car body
                if direction in ['N', 'S']:
                    # Vertical cars
                    car_rect = Rectangle((car['x'] - 5, car['y'] - 8), 10, 16,
                                        facecolor=color, edgecolor='white', linewidth=2, zorder=5)
                else:
                    # Horizontal cars
                    car_rect = Rectangle((car['x'] - 8, car['y'] - 5), 16, 10,
                                        facecolor=color, edgecolor='white', linewidth=2, zorder=5)
                
                self.ax_main.add_patch(car_rect)
                
                # Draw windows (headlights)
                if direction in ['N', 'S']:
                    self.ax_main.plot(car['x'] - 1.5, car['y'] + 6, 'o', color='#FFFF00', markersize=2.5, zorder=6)
                    self.ax_main.plot(car['x'] + 1.5, car['y'] + 6, 'o', color='#FFFF00', markersize=2.5, zorder=6)
                else:
                    self.ax_main.plot(car['x'] + 6, car['y'] - 1.5, 'o', color='#FFFF00', markersize=2.5, zorder=6)
                    self.ax_main.plot(car['x'] + 6, car['y'] + 1.5, 'o', color='#FFFF00', markersize=2.5, zorder=6)
    
    def draw_info_panel(self):
        """Draw information panel"""
        self.ax_info.clear()
        self.ax_info.set_xlim(0, 10)
        self.ax_info.set_ylim(0, 10)
        self.ax_info.axis('off')
        
        phase_name, phase_text, moving, stopped = self.get_phase_info()
        
        # Title
        self.ax_info.text(5, 9.5, '📊 TRAFFIC STATUS', ha='center', fontsize=14, fontweight='bold',
                         bbox=dict(boxstyle='round', facecolor='#FFD700', alpha=0.95, pad=0.5))
        
        # Current phase
        self.ax_info.text(5, 8.5, phase_text.replace(' ', '\n'), ha='center', fontsize=11, fontweight='bold',
                         bbox=dict(boxstyle='round', facecolor='#333333', alpha=0.9, pad=0.5), 
                         color='white', family='monospace')
        
        # Statistics
        info_text = f"""
╔════════════════════════════╗
║  REAL-TIME STATISTICS      ║
╠════════════════════════════╣
║ Simulation Step:     {self.step_count:6d}   ║
║ Vehicles Passed:     {self.passed_count:6d}   ║
║                            ║
║ CURRENT QUEUE SIZES:       ║
║ • North:  {'🚗 ' * min(4, self.queue_sizes['N'])}        ║
║ • South:  {'🚗 ' * min(4, self.queue_sizes['S'])}        ║
║ • East:   {'🚗 ' * min(4, self.queue_sizes['E'])}        ║
║ • West:   {'🚗 ' * min(4, self.queue_sizes['W'])}        ║
║                            ║
║ LIGHT STATUS:              ║
║ Moving: {', '.join(moving) if moving else 'None':14s}   ║
║ Stopped: {', '.join(stopped) if stopped else 'None':13s}  ║
╚════════════════════════════╝
        """
        
        self.ax_info.text(5, 4.5, info_text, ha='center', fontsize=9, fontweight='bold',
                         bbox=dict(boxstyle='round', facecolor='#1a1a1a', alpha=0.95, pad=0.8, edgecolor='#00FF00', linewidth=2),
                         color='#00FF00', family='monospace')
        
        # Legend
        legend_text = """
LEGEND:
🟢 GREEN = Cars can move
🔴 RED = Cars must stop
🚗 = Car waiting/moving
⚠ = Stopped by traffic light
        """
        self.ax_info.text(5, 0.5, legend_text, ha='center', fontsize=8,
                         bbox=dict(boxstyle='round', facecolor='#333333', alpha=0.9, pad=0.4),
                         color='#00FF00', family='monospace')
    
    def update(self, frame):
        """Update animation"""
        phase_name, _, moving_dirs, stopped_dirs = self.get_phase_info()
        
        # Update car positions
        self.update_cars(moving_dirs, stopped_dirs)
        
        # Update reward (simulated)
        if moving_dirs:
            self.total_reward += 10
        else:
            self.total_reward -= 5
        
        # Draw components
        self.draw_intersection()
        self.draw_info_panel()
        
        self.step_count += 1

def main():
    print("\n" + "="*80)
    print(" "*15 + "🚨 REAL-TIME TRAFFIC MANAGEMENT SYSTEM - 4 CARS PER SIDE 🚨")
    print("="*80)
    print("""
    SIMULATION FEATURES:
    ✓ 4 cars approaching from each direction (N, S, E, W)
    ✓ Traffic lights control when cars move or stop
    ✓ Real-time visualization of traffic state
    ✓ Green light: Cars move through intersection
    ✓ Red light: Cars stop and wait
    ✓ Live statistics dashboard
    
    WHAT TO WATCH:
    • Cars change color: GREEN when moving, RED when stopped
    • Traffic lights alternate: first NS then EW
    • Watch vehicles pass through the intersection
    • Monitor real-time queue sizes and statistics
    
    Press Ctrl+C to stop the simulation
    """)
    print("="*80 + "\n")
    
    sim = RealTimeTrafficSystem()
    
    # Create animation
    anim = FuncAnimation(sim.fig, sim.update, frames=600, 
                        interval=100, blit=False, repeat=True)
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
