#!/usr/bin/env python3
"""
Real-Time Traffic Management System - File Output Version
Generates and displays traffic simulation frames
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib
matplotlib.use('Agg')  # Use Agg backend for file output
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np

class TrafficSystemVisualizer:
    def __init__(self):
        self.passed_count = 0
        self.cars = {
            'N': [{'x': 0, 'y': -80 + i*25} for i in range(4)],
            'S': [{'x': 0, 'y': 80 - i*25} for i in range(4)],
            'E': [{'x': 80 - i*25, 'y': 0} for i in range(4)],
            'W': [{'x': -80 + i*25, 'y': 0} for i in range(4)]
        }
        
    def draw_frame(self, step, moving_dirs, stopped_dirs, filename):
        """Draw a single frame"""
        fig, ax = plt.subplots(figsize=(12, 10))
        fig.suptitle('🚨 REAL-TIME TRAFFIC MANAGEMENT SYSTEM 🚨', 
                     fontsize=16, fontweight='bold', color='darkred')
        
        ax.set_xlim(-120, 120)
        ax.set_ylim(-120, 120)
        ax.set_aspect('equal')
        ax.set_facecolor('#1a1a1a')
        
        # Draw roads
        ax.add_patch(Rectangle((-120, -20), 240, 40, facecolor='#2a2a2a', edgecolor='#555555', linewidth=2))
        ax.add_patch(Rectangle((-20, -120), 40, 240, facecolor='#2a2a2a', edgecolor='#555555', linewidth=2))
        
        # Intersection
        ax.add_patch(Rectangle((-20, -20), 40, 40, facecolor='#444444', edgecolor='#FFFF00', linewidth=3))
        
        # Stop lines
        ax.plot([-20, 20], [-22, -22], 'white', linewidth=5)
        ax.plot([-20, 20], [22, 22], 'white', linewidth=5)
        ax.plot([-22, -22], [-20, 20], 'white', linewidth=5)
        ax.plot([22, 22], [-20, 20], 'white', linewidth=5)
        
        # Direction labels
        ax.text(0, 105, 'NORTH', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        ax.text(0, -105, 'SOUTH', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        ax.text(105, 0, 'EAST', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        ax.text(-105, 0, 'WEST', ha='center', fontsize=11, fontweight='bold', color='#00FF00')
        
        # Draw traffic lights and cars
        for direction in ['N', 'S', 'E', 'W']:
            # Determine light status
            is_green = direction in moving_dirs
            color = '#00FF00' if is_green else '#FF0000'
            label = 'GO' if is_green else 'STOP'
            
            # Traffic light position
            if direction == 'N':
                light_x, light_y = 35, 0
            elif direction == 'S':
                light_x, light_y = -35, 0
            elif direction == 'E':
                light_x, light_y = 0, 35
            else:
                light_x, light_y = 0, -35
            
            # Draw light
            ax.add_patch(Circle((light_x, light_y), 6, color=color, ec='white', linewidth=2, zorder=10))
            ax.text(light_x, light_y-12, label, ha='center', fontsize=8, fontweight='bold', color=color)
            
            # Draw cars
            for i, car in enumerate(self.cars[direction]):
                car_color = '#00FF00' if is_green else '#FF0000'
                
                if direction in ['N', 'S']:
                    car_rect = Rectangle((car['x'] - 5, car['y'] - 8), 10, 16,
                                        facecolor=car_color, edgecolor='white', linewidth=2, zorder=5)
                else:
                    car_rect = Rectangle((car['x'] - 8, car['y'] - 5), 16, 10,
                                        facecolor=car_color, edgecolor='white', linewidth=2, zorder=5)
                
                ax.add_patch(car_rect)
                ax.text(car['x'], car['y'], str(i+1), ha='center', va='center', 
                       fontsize=8, fontweight='bold', color='black')
        
        # Info box
        info_text = f"""
STEP: {step}
MOVING: {', '.join(moving_dirs)}
STOPPED: {', '.join(stopped_dirs)}
        """
        ax.text(-115, -115, info_text, fontsize=10, verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='#FFD700', alpha=0.9, pad=0.8),
               family='monospace', fontweight='bold')
        
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        
        plt.tight_layout()
        plt.savefig(filename, dpi=100, facecolor='white')
        plt.close()

def main():
    print("\n" + "="*80)
    print("Creating Real-Time Traffic Management System Visualization")
    print("="*80 + "\n")
    
    viz = TrafficSystemVisualizer()
    
    # Generate frames showing traffic control in action
    frames_data = [
        (0, ['N', 'S'], ['E', 'W'], 'GREEN for NORTH-SOUTH'),
        (1, ['N', 'S'], ['E', 'W'], 'GREEN for NORTH-SOUTH'),
        (2, ['N', 'S'], ['E', 'W'], 'GREEN for NORTH-SOUTH - Cars moving'),
        (3, ['E', 'W'], ['N', 'S'], 'CHANGED to GREEN for EAST-WEST'),
        (4, ['E', 'W'], ['N', 'S'], 'GREEN for EAST-WEST - Cars moving'),
        (5, ['E', 'W'], ['N', 'S'], 'GREEN for EAST-WEST - Cars passing'),
    ]
    
    for step, moving, stopped, description in frames_data:
        filename = f'traffic_frame_{step:02d}.png'
        viz.draw_frame(step, moving, stopped, filename)
        print(f"✓ Frame {step}: {filename} - {description}")
    
    print("\n" + "="*80)
    print("✅ Traffic visualization frames created successfully!")
    print("\nGenerated files:")
    for i in range(6):
        print(f"   • traffic_frame_{i:02d}.png")
    
    print("\n📊 TRAFFIC MANAGEMENT SYSTEM DEMONSTRATION:")
    print("   • Shows 4-way intersection with traffic lights")
    print("   • 4 cars per direction (North, South, East, West)")
    print("   • GREEN lights = Cars moving (green squares)")
    print("   • RED lights = Cars stopped (red squares)")
    print("   • Frames show traffic switching between N-S and E-W")
    print("\nOpen the .png files to see the simulation!")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
