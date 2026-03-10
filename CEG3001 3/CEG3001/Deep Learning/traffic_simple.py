#!/usr/bin/env python3
"""
Real-Time Traffic Management System - Simple Display Version
Shows clear traffic control with organized vehicles stopping and moving
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib
matplotlib.use('TkAgg')  # Use TkAgg backend for better macOS support
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle, Circle
import time

class RealTimeTrafficSystem:
    def __init__(self):
        self.step_count = 0
        self.total_reward = 0
        
        # Traffic light phases - 20 steps per phase for faster demo
        self.phase_duration = 20
        
        # Car positions and states (4 cars per direction)
        self.cars = {
            'N': self._init_cars('N', 4),
            'S': self._init_cars('S', 4),
            'E': self._init_cars('E', 4),
            'W': self._init_cars('W', 4)
        }
        
        self.passed_count = 0
        
        # Setup figure
        self.fig, self.ax = plt.subplots(figsize=(12, 10))
        self.fig.suptitle('🚨 REAL-TIME TRAFFIC MANAGEMENT - 4 CARS PER SIDE 🚨', 
                         fontsize=16, fontweight='bold', color='darkred')
        
    def _init_cars(self, direction, count):
        """Initialize cars for a direction"""
        cars = []
        if direction == 'N':
            for i in range(count):
                cars.append({'x': 0, 'y': -80 + i*25, 'passed': False, 'stopped': False})
        elif direction == 'S':
            for i in range(count):
                cars.append({'x': 0, 'y': 80 - i*25, 'passed': False, 'stopped': False})
        elif direction == 'E':
            for i in range(count):
                cars.append({'x': 80 - i*25, 'y': 0, 'passed': False, 'stopped': False})
        elif direction == 'W':
            for i in range(count):
                cars.append({'x': -80 + i*25, 'y': 0, 'passed': False, 'stopped': False})
        return cars
    
    def get_phase_info(self):
        """Get current phase info"""
        cycle_pos = (self.step_count // self.phase_duration) % 2
        if cycle_pos == 0:
            return 'NS_GREEN', 'NORTH-SOUTH: GO', ['N', 'S'], ['E', 'W']
        else:
            return 'EW_GREEN', 'EAST-WEST: GO', ['E', 'W'], ['N', 'S']
    
    def update_cars(self, moving_dirs, stopped_dirs):
        """Update car positions based on current phase"""
        for direction in ['N', 'S', 'E', 'W']:
            for car in self.cars[direction]:
                if not car['passed']:
                    if direction in moving_dirs:
                        # Car is moving
                        if direction == 'N':
                            car['y'] += 2.5
                            if car['y'] > 25:
                                car['passed'] = True
                                self.passed_count += 1
                        elif direction == 'S':
                            car['y'] -= 2.5
                            if car['y'] < -25:
                                car['passed'] = True
                                self.passed_count += 1
                        elif direction == 'E':
                            car['x'] += 2.5
                            if car['x'] > 25:
                                car['passed'] = True
                                self.passed_count += 1
                        elif direction == 'W':
                            car['x'] -= 2.5
                            if car['x'] < -25:
                                car['passed'] = True
                                self.passed_count += 1
                        car['stopped'] = False
                    else:
                        # Car is stopped (red light)
                        car['stopped'] = True
    
    def draw(self):
        """Draw the intersection with traffic lights and cars"""
        self.ax.clear()
        self.ax.set_xlim(-120, 120)
        self.ax.set_ylim(-120, 120)
        self.ax.set_aspect('equal')
        self.ax.set_facecolor('#1a1a1a')
        
        # Draw roads
        self.ax.add_patch(Rectangle((-120, -20), 240, 40, facecolor='#2a2a2a', edgecolor='#555555', linewidth=2))
        self.ax.add_patch(Rectangle((-20, -120), 40, 240, facecolor='#2a2a2a', edgecolor='#555555', linewidth=2))
        
        # Intersection
        self.ax.add_patch(Rectangle((-20, -20), 40, 40, facecolor='#444444', edgecolor='#FFFF00', linewidth=3))
        
        # Stop lines
        self.ax.plot([-20, 20], [-22, -22], 'white', linewidth=5)
        self.ax.plot([-20, 20], [22, 22], 'white', linewidth=5)
        self.ax.plot([-22, -22], [-20, 20], 'white', linewidth=5)
        self.ax.plot([22, 22], [-20, 20], 'white', linewidth=5)
        
        # Direction labels
        self.ax.text(0, 105, 'NORTH', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        self.ax.text(0, -105, 'SOUTH', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        self.ax.text(105, 0, 'EAST', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        self.ax.text(-105, 0, 'WEST', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        
        # Draw traffic lights
        phase_name, phase_text, moving, stopped = self.get_phase_info()
        
        for direction in ['N', 'S', 'E', 'W']:
            if direction in moving:
                color = '#00FF00'
                label = 'GO'
            else:
                color = '#FF0000'
                label = 'STOP'
            
            if direction == 'N':
                x, y = 35, 0
            elif direction == 'S':
                x, y = -35, 0
            elif direction == 'E':
                x, y = 0, 35
            else:
                x, y = 0, -35
            
            self.ax.add_patch(Circle((x, y), 6, color=color, ec='white', linewidth=2, zorder=10))
            self.ax.text(x, y-12, label, ha='center', fontsize=8, fontweight='bold', color=color)
        
        # Draw cars
        for direction in ['N', 'S', 'E', 'W']:
            for i, car in enumerate(self.cars[direction]):
                if car['passed']:
                    continue
                
                color = '#00FF00' if not car['stopped'] else '#FF0000'
                
                if direction in ['N', 'S']:
                    car_rect = Rectangle((car['x'] - 5, car['y'] - 8), 10, 16,
                                        facecolor=color, edgecolor='white', linewidth=2, zorder=5)
                else:
                    car_rect = Rectangle((car['x'] - 8, car['y'] - 5), 16, 10,
                                        facecolor=color, edgecolor='white', linewidth=2, zorder=5)
                
                self.ax.add_patch(car_rect)
                
                # Car number
                self.ax.text(car['x'], car['y'], str(i+1), ha='center', va='center', 
                           fontsize=8, fontweight='bold', color='black')
        
        # Info box
        info_text = f"""
SIMULATION: Step {self.step_count}
PASSED: {self.passed_count} vehicles
PHASE: {phase_text}
MOVING: {', '.join(moving)}
STOPPED: {', '.join(stopped)}
        """
        self.ax.text(-115, -115, info_text, fontsize=9, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='#FFD700', alpha=0.9, pad=0.8),
                    family='monospace', fontweight='bold')
        
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.grid(False)
        
    def update(self, frame):
        """Update animation"""
        phase_name, _, moving_dirs, stopped_dirs = self.get_phase_info()
        self.update_cars(moving_dirs, stopped_dirs)
        self.draw()
        self.step_count += 1

def main():
    print("\n" + "="*80)
    print("Starting Real-Time Traffic Management System...")
    print("A window will appear showing 4-way intersection traffic control")
    print("="*80 + "\n")
    
    sim = RealTimeTrafficSystem()
    
    # Create animation
    anim = FuncAnimation(sim.fig, sim.update, frames=200, 
                        interval=200, blit=False, repeat=True)
    
    plt.tight_layout()
    print("Window opening... Please wait...")
    plt.show()
    print("Simulation completed!")

if __name__ == "__main__":
    main()
