#!/usr/bin/env python3
"""
Traffic Management System - GUI Visualization
Creates an interactive visual simulation of 4-way intersection traffic control
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
import numpy as np
from mock_sumo import MockSumoEnv
import random

class TrafficVisualization:
    def __init__(self):
        self.env = MockSumoEnv(max_steps=300)
        self.state = self.env.start()
        
        # Colors for traffic lights
        self.color_red = '#FF4444'
        self.color_yellow = '#FFFF00'
        self.color_green = '#44FF44'
        
        # Phase names
        self.phases = {
            0: "NS Green",
            1: "NS Yellow", 
            4: "EW Green",
            5: "EW Yellow",
            2: "NSL Green",
            3: "NSL Yellow",
            6: "EWL Green",
            7: "EWL Yellow"
        }
        
        self.current_phase = 0
        self.phase_counter = 0
        self.step_count = 0
        self.total_reward = 0
        
        # Setup figure
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(16, 8))
        self.fig.suptitle('Traffic Management System - Real-time Simulation', fontsize=16, fontweight='bold')
        
    def draw_intersection(self):
        """Draw the 4-way intersection"""
        self.ax1.clear()
        self.ax1.set_xlim(-100, 100)
        self.ax1.set_ylim(-100, 100)
        self.ax1.set_aspect('equal')
        self.ax1.set_title('4-Way Intersection Traffic Simulation', fontsize=12, fontweight='bold')
        
        # Draw roads
        # Horizontal road (East-West)
        self.ax1.add_patch(Rectangle((-100, -15), 200, 30, facecolor='#333333', edgecolor='white', linewidth=2))
        # Vertical road (North-South)
        self.ax1.add_patch(Rectangle((-15, -100), 30, 200, facecolor='#333333', edgecolor='white', linewidth=2))
        
        # Draw lane markings
        for i in range(-90, 100, 20):
            self.ax1.plot([i, i], [-10, -8], 'white', linewidth=1, linestyle=':')
            self.ax1.plot([i, i], [8, 10], 'white', linewidth=1, linestyle=':')
            self.ax1.plot([-10, -8], [i, i], 'white', linewidth=1, linestyle=':')
            self.ax1.plot([8, 10], [i, i], 'white', linewidth=1, linestyle=':')
        
        # Intersection box
        self.ax1.add_patch(Rectangle((-15, -15), 30, 30, facecolor='#666666', edgecolor='yellow', linewidth=2))
        
        # Traffic lights
        tl_size = 8
        # North
        self.draw_traffic_light(-25, 50, self.current_phase, "N")
        # South
        self.draw_traffic_light(25, -50, self.current_phase, "S")
        # East
        self.draw_traffic_light(50, 25, self.current_phase, "E")
        # West
        self.draw_traffic_light(-50, -25, self.current_phase, "W")
        
        # Draw vehicles
        self.draw_vehicles()
        
        # Legend
        legend_text = f"""
        Current Phase: {self.phases.get(self.current_phase, 'Unknown')}
        Phase Counter: {self.phase_counter}s
        Total Reward: {self.total_reward:.1f}
        Queue Size: {self.env.get_intersection_q_per_step()}
        """
        self.ax1.text(-95, -85, legend_text, fontsize=10, verticalalignment='top',
                     bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
                     family='monospace')
        
        self.ax1.set_xticks([])
        self.ax1.set_yticks([])
        self.ax1.grid(False)
        
    def draw_traffic_light(self, x, y, phase, direction):
        """Draw traffic light"""
        size = 6
        
        # Determine which lights are active
        if direction == "N":
            is_green = phase in [0]
            is_yellow = phase in [1]
        elif direction == "S":
            is_green = phase in [0]
            is_yellow = phase in [1]
        elif direction == "E":
            is_green = phase in [4]
            is_yellow = phase in [5]
        elif direction == "W":
            is_green = phase in [4]
            is_yellow = phase in [5]
        else:
            is_green = False
            is_yellow = False
        
        # Red light (always on unless green/yellow)
        red_color = self.color_red if not (is_green or is_yellow) else '#660000'
        self.ax1.add_patch(Circle((x, y), size, color=red_color, zorder=10))
        
        # Yellow light
        yellow_color = self.color_yellow if is_yellow else '#666600'
        self.ax1.add_patch(Circle((x-size*2.5, y), size, color=yellow_color, zorder=10))
        
        # Green light
        green_color = self.color_green if is_green else '#006600'
        self.ax1.add_patch(Circle((x+size*2.5, y), size, color=green_color, zorder=10))
        
        # Direction label
        self.ax1.text(x, y-size*3, direction, ha='center', fontsize=9, fontweight='bold', color='white')
        
    def draw_vehicles(self):
        """Draw vehicles at intersection"""
        # Simulate vehicles in queue
        queue_size = self.env.get_intersection_q_per_step()
        
        # Draw vehicles for each direction
        directions = [
            ('N', [(0, 30), (8, 30), (-8, 30)]),  # North approach
            ('S', [(0, -30), (8, -30), (-8, -30)]),  # South approach
            ('E', [(30, 0), (30, 8), (30, -8)]),  # East approach
            ('W', [(-30, 0), (-30, 8), (-30, -8)])  # West approach
        ]
        
        vehicles_per_lane = queue_size // 4
        
        for direction, positions in directions:
            for i, pos in enumerate(positions):
                if i < vehicles_per_lane:
                    # Vehicle body
                    self.ax1.add_patch(Rectangle((pos[0]-3, pos[1]-4), 6, 8, 
                                                 facecolor='#FF6B6B', edgecolor='black', linewidth=1))
                    # Windows
                    self.ax1.plot(pos[0]-1, pos[1]+1, 'o', color='lightblue', markersize=2)
                    self.ax1.plot(pos[0]+1, pos[1]+1, 'o', color='lightblue', markersize=2)
    
    def draw_metrics(self):
        """Draw performance metrics graph"""
        self.ax2.clear()
        
        # Simulate metric data
        if not hasattr(self, 'reward_history'):
            self.reward_history = []
            self.queue_history = []
        
        if len(self.reward_history) > 0:
            time_steps = range(len(self.reward_history))
            
            # Plot rewards and queue
            ax2_twin = self.ax2.twinx()
            
            line1 = self.ax2.plot(time_steps, self.reward_history, 'b-', linewidth=2, label='Reward (Cumulative)')
            line2 = ax2_twin.plot(time_steps, self.queue_history, 'r-', linewidth=2, label='Queue Size')
            
            self.ax2.set_xlabel('Time Step', fontsize=11, fontweight='bold')
            self.ax2.set_ylabel('Cumulative Reward', color='b', fontsize=11, fontweight='bold')
            ax2_twin.set_ylabel('Queue Size (vehicles)', color='r', fontsize=11, fontweight='bold')
            self.ax2.set_title('Performance Metrics', fontsize=12, fontweight='bold')
            self.ax2.tick_params(axis='y', labelcolor='b')
            ax2_twin.tick_params(axis='y', labelcolor='r')
            self.ax2.grid(True, alpha=0.3)
            
            # Combined legend
            lines = line1 + line2
            labels = [l.get_label() for l in lines]
            self.ax2.legend(lines, labels, loc='upper left', fontsize=10)
        else:
            self.ax2.text(0.5, 0.5, 'Collecting data...', ha='center', va='center',
                         transform=self.ax2.transAxes, fontsize=12)
            self.ax2.set_title('Performance Metrics', fontsize=12, fontweight='bold')
    
    def update(self, frame):
        """Update animation frame"""
        # Fixed timing baseline control
        phase_duration = 10  # 10 seconds per phase
        phase_sequence = [0, 4, 2, 6]  # NS, EW, NSL, EWL
        
        # Determine current phase
        cycle_position = (self.step_count // phase_duration) % len(phase_sequence)
        self.current_phase = phase_sequence[cycle_position]
        self.phase_counter = self.step_count % phase_duration
        
        # Step environment
        reward, state, done = self.env.step(num_steps=1)
        self.total_reward += reward
        
        # Record history
        if not hasattr(self, 'reward_history'):
            self.reward_history = []
            self.queue_history = []
        
        self.reward_history.append(self.total_reward)
        self.queue_history.append(self.env.get_intersection_q_per_step())
        
        self.step_count += 1
        
        # Draw
        self.draw_intersection()
        self.draw_metrics()
        
        # Status message
        status = f"Step {self.step_count} | Phase: {self.phases[self.current_phase]} | Reward: {self.total_reward:.1f}"
        self.fig.text(0.5, 0.02, status, ha='center', fontsize=11, fontweight='bold',
                     bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
        
        return self.ax1, self.ax2

def main():
    print("\n" + "="*70)
    print("TRAFFIC MANAGEMENT SYSTEM - GUI VISUALIZATION")
    print("="*70)
    print("\nStarting traffic simulation with real-time visualization...")
    print("Window will appear in a moment. Press Ctrl+C to stop.\n")
    
    viz = TrafficVisualization()
    
    # Create animation
    anim = FuncAnimation(viz.fig, viz.update, frames=300, interval=100, blit=False, repeat=True)
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    plt.show()

if __name__ == "__main__":
    main()
