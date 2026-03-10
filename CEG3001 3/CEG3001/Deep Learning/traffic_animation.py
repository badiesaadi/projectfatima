#!/usr/bin/env python3
"""
Traffic Management System - Animated GUI with Moving Vehicles
Shows real-time traffic flow and management at a 4-way intersection
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon
import numpy as np
from mock_sumo import MockSumoEnv
import random

class Vehicle:
    """Represents a vehicle in the simulation"""
    def __init__(self, x, y, direction, lane_id):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.direction = direction  # 'N', 'S', 'E', 'W'
        self.lane_id = lane_id
        self.speed = 0
        self.waiting = False
        self.passed_intersection = False
        self.distance_traveled = 0
        
    def update_position(self, can_move):
        """Update vehicle position based on traffic light"""
        if can_move and not self.passed_intersection:
            if self.direction == 'N':
                self.y += 2.5
                self.distance_traveled += 2.5
                if self.y > 40:
                    self.passed_intersection = True
            elif self.direction == 'S':
                self.y -= 2.5
                self.distance_traveled += 2.5
                if self.y < -40:
                    self.passed_intersection = True
            elif self.direction == 'E':
                self.x += 2.5
                self.distance_traveled += 2.5
                if self.x > 40:
                    self.passed_intersection = True
            elif self.direction == 'W':
                self.x -= 2.5
                self.distance_traveled += 2.5
                if self.x < -40:
                    self.passed_intersection = True
            self.waiting = False
        else:
            self.waiting = True

class TrafficSimulation:
    def __init__(self):
        self.env = MockSumoEnv(max_steps=600)
        self.state = self.env.start()
        
        # Lane configuration: 3 lanes per direction
        self.lanes = {
            'N': [5, 0, -5],    # North approach lanes
            'S': [5, 0, -5],    # South approach lanes
            'E': [5, 0, -5],    # East approach lanes
            'W': [5, 0, -5]     # West approach lanes
        }
        
        # Vehicles organized by lane
        self.vehicles = {
            'N': {i: [] for i in range(3)},
            'S': {i: [] for i in range(3)},
            'E': {i: [] for i in range(3)},
            'W': {i: [] for i in range(3)}
        }
        
        # Vehicle spawn queues (waiting to enter simulation)
        self.spawn_queues = {
            'N': {i: [] for i in range(3)},
            'S': {i: [] for i in range(3)},
            'E': {i: [] for i in range(3)},
            'W': {i: [] for i in range(3)}
        }
        
        # Pre-generate vehicles in queue
        self._initialize_vehicles()
        
        # Traffic light phase
        self.current_phase = 0
        self.phase_counter = 0
        self.step_count = 0
        self.total_reward = 0
        
        # Colors
        self.color_red = '#FF4444'
        self.color_yellow = '#FFFF00'
        self.color_green = '#44FF44'
        self.color_vehicle = '#FF6B6B'
        self.color_vehicle_wait = '#FF4444'
        
        # Stats
        self.total_vehicles_passed = 0
        self.avg_wait_time = 0
        
        # Setup figure
        self.fig = plt.figure(figsize=(18, 10))
        self.ax1 = plt.subplot(2, 2, (1, 3))
        self.ax2 = plt.subplot(2, 2, 2)
        self.ax3 = plt.subplot(2, 2, 4)
        
        self.fig.suptitle('🚗 TRAFFIC MANAGEMENT SYSTEM - PERFECTLY ARRANGED SIMULATION 🚗', 
                         fontsize=16, fontweight='bold')
    
    def _initialize_vehicles(self):
        """Pre-generate vehicles in organized queues"""
        # Create 8 vehicles per lane for each direction
        for direction in ['N', 'S', 'E', 'W']:
            for lane_idx, lane_offset in enumerate(self.lanes[direction]):
                for queue_pos in range(8):
                    if direction == 'N':
                        x = lane_offset
                        y = -110 + (queue_pos * 15)  # Spaced 15 units apart
                    elif direction == 'S':
                        x = lane_offset
                        y = 110 - (queue_pos * 15)
                    elif direction == 'E':
                        x = 110 - (queue_pos * 15)
                        y = lane_offset
                    else:  # W
                        x = -110 + (queue_pos * 15)
                        y = lane_offset
                    
                    vehicle = Vehicle(x, y, direction, f'{direction}_lane_{lane_idx}_pos_{queue_pos}')
                    self.spawn_queues[direction][lane_idx].append(vehicle)

        
    def get_traffic_light_status(self, direction):
        """Get traffic light status for a direction"""
        # Fixed timing: 10s per phase
        # Phases: 0=NS Green, 4=EW Green, 2=NSL Green, 6=EWL Green
        if self.current_phase in [0]:  # NS moving
            return 'green' if direction in ['N', 'S'] else 'red'
        elif self.current_phase in [4]:  # EW moving
            return 'green' if direction in ['E', 'W'] else 'red'
        else:
            return 'red'
    
    def draw_intersection(self):
        """Draw the 4-way intersection with organized lanes"""
        self.ax1.clear()
        self.ax1.set_xlim(-130, 130)
        self.ax1.set_ylim(-130, 130)
        self.ax1.set_aspect('equal')
        self.ax1.set_facecolor('#1a1a1a')
        
        # Draw roads
        # Horizontal road (East-West) - 3 lanes
        self.ax1.add_patch(Rectangle((-130, -18), 260, 36, 
                                     facecolor='#333333', edgecolor='#888888', linewidth=1))
        # Vertical road (North-South) - 3 lanes
        self.ax1.add_patch(Rectangle((-18, -130), 36, 260, 
                                     facecolor='#333333', edgecolor='#888888', linewidth=1))
        
        # Lane dividers for organized traffic
        # North-South lanes
        self.ax1.plot([-10, -10], [-130, 130], 'white', linewidth=2, linestyle='--', alpha=0.6)
        self.ax1.plot([10, 10], [-130, 130], 'white', linewidth=2, linestyle='--', alpha=0.6)
        
        # East-West lanes
        self.ax1.plot([-130, 130], [-10, -10], 'white', linewidth=2, linestyle='--', alpha=0.6)
        self.ax1.plot([-130, 130], [10, 10], 'white', linewidth=2, linestyle='--', alpha=0.6)
        
        # Grid pattern for better visibility
        for i in range(-100, 120, 20):
            self.ax1.plot([i, i], [-12, -8], 'white', linewidth=0.5, linestyle=':', alpha=0.3)
            self.ax1.plot([i, i], [8, 12], 'white', linewidth=0.5, linestyle=':', alpha=0.3)
            self.ax1.plot([-12, -8], [i, i], 'white', linewidth=0.5, linestyle=':', alpha=0.3)
            self.ax1.plot([8, 12], [i, i], 'white', linewidth=0.5, linestyle=':', alpha=0.3)
        
        # Intersection danger zone
        self.ax1.add_patch(Rectangle((-18, -18), 36, 36, 
                                     facecolor='#FFAA00', edgecolor='#FFFF00', 
                                     linewidth=3, alpha=0.15, linestyle=':'))
        
        # Stop lines (thick white lines)
        self.ax1.plot([-18, 18], [-20, -20], 'white', linewidth=4, zorder=8)  # South
        self.ax1.plot([-18, 18], [20, 20], 'white', linewidth=4, zorder=8)    # North
        self.ax1.plot([-20, -20], [-18, 18], 'white', linewidth=4, zorder=8)  # West
        self.ax1.plot([20, 20], [-18, 18], 'white', linewidth=4, zorder=8)    # East
        
        # Direction labels
        self.ax1.text(0, 115, '↑ NORTH ↑', ha='center', fontsize=11, fontweight='bold', 
                     color='#00FF00', bbox=dict(boxstyle='round', facecolor='#002200', alpha=0.8))
        self.ax1.text(0, -115, '↓ SOUTH ↓', ha='center', fontsize=11, fontweight='bold',
                     color='#00FF00', bbox=dict(boxstyle='round', facecolor='#002200', alpha=0.8))
        self.ax1.text(115, 0, '→ EAST →', ha='center', fontsize=11, fontweight='bold',
                     color='#00FF00', bbox=dict(boxstyle='round', facecolor='#002200', alpha=0.8))
        self.ax1.text(-115, 0, '← WEST ←', ha='center', fontsize=11, fontweight='bold',
                     color='#00FF00', bbox=dict(boxstyle='round', facecolor='#002200', alpha=0.8))
        
        # Draw traffic lights with current status
        self.draw_traffic_lights()
        
        # Draw vehicles
        self.draw_vehicles()
        
        # Draw statistics box
        stats_text = f"""╔═══ TRAFFIC CONTROL ═══╗
Step: {self.step_count:4d} | Reward: {self.total_reward:7.0f}
Vehicles Passed: {self.total_vehicles_passed:3d}
Queue Size: {self.env.get_intersection_q_per_step():3d}
Phase: {self.get_phase_name():20s}
Phase Duration: {self.phase_counter:2d}s
╚═══════════════════════╝"""
        self.ax1.text(-125, -125, stats_text, fontsize=8.5, verticalalignment='top',
                     bbox=dict(boxstyle='round', facecolor='#FFD700', alpha=0.95, pad=0.7),
                     family='monospace', fontweight='bold')
        
        self.ax1.set_xticks([])
        self.ax1.set_yticks([])
        self.ax1.grid(False)
        self.ax1.set_title('4-WAY INTERSECTION - PERFECTLY ARRANGED LANES', 
                          fontsize=12, fontweight='bold', color='white', pad=10)
    
    def get_phase_name(self):
        """Get current phase name"""
        phases = {0: "NS Green", 4: "EW Green", 2: "NSL Green", 6: "EWL Green"}
        return phases.get(self.current_phase, "Mixed")
    
    def draw_traffic_lights(self):
        """Draw traffic lights showing current state"""
        tl_positions = {
            'N': (0, 65),
            'S': (0, -65),
            'E': (65, 0),
            'W': (-65, 0)
        }
        
        for direction, (x, y) in tl_positions.items():
            status = self.get_traffic_light_status(direction)
            
            # Red light
            red_color = self.color_red if status == 'red' else '#442222'
            self.ax1.add_patch(Circle((x, y), 5, color=red_color, zorder=10, ec='white', linewidth=2))
            
            # Green light
            green_color = self.color_green if status == 'green' else '#224422'
            self.ax1.add_patch(Circle((x-12, y), 5, color=green_color, zorder=10, ec='white', linewidth=2))
            
            # Direction label
            self.ax1.text(x-6, y-12, direction, ha='center', fontsize=8, fontweight='bold', 
                         color='white', bbox=dict(boxstyle='round', facecolor='#333333'))
            
            # Status indicator
            status_symbol = '🟢 GO' if status == 'green' else '🔴 STOP'
            self.ax1.text(x, y-18, status_symbol.replace('🟢', 'G').replace('🔴', 'S'), 
                         ha='center', fontsize=7, color='white', fontweight='bold')
    
    def draw_vehicles(self):
        """Draw and update all vehicles in organized lanes"""
        directions = ['N', 'S', 'E', 'W']
        
        for direction in directions:
            can_move = self.get_traffic_light_status(direction) == 'green'
            
            for lane_idx in range(3):
                # Move vehicles from spawn queue to active lanes
                if self.spawn_queues[direction][lane_idx] and len(self.vehicles[direction][lane_idx]) < 5:
                    vehicle = self.spawn_queues[direction][lane_idx].pop(0)
                    self.vehicles[direction][lane_idx].append(vehicle)
                
                # Update and draw vehicles in this lane
                for vehicle in self.vehicles[direction][lane_idx][:]:
                    # Check for collision/stopping (stay behind other vehicles)
                    if len(self.vehicles[direction][lane_idx]) > 1:
                        idx = self.vehicles[direction][lane_idx].index(vehicle)
                        if idx > 0:
                            prev_vehicle = self.vehicles[direction][lane_idx][idx - 1]
                            
                            # Maintain safe distance
                            if direction in ['N', 'S']:
                                distance = abs(vehicle.y - prev_vehicle.y)
                                if distance < 12:
                                    can_move = False
                            else:
                                distance = abs(vehicle.x - prev_vehicle.x)
                                if distance < 12:
                                    can_move = False
                    
                    vehicle.update_position(can_move)
                    
                    # Draw vehicle
                    color = self.color_vehicle_wait if vehicle.waiting else self.color_vehicle
                    
                    if vehicle.direction in ['N', 'S']:
                        # Vertical vehicle
                        rect = Rectangle((vehicle.x - 4, vehicle.y - 6), 8, 12,
                                        facecolor=color, edgecolor='#333333', linewidth=1.5, zorder=5)
                    else:
                        # Horizontal vehicle
                        rect = Rectangle((vehicle.x - 6, vehicle.y - 4), 12, 8,
                                        facecolor=color, edgecolor='#333333', linewidth=1.5, zorder=5)
                    
                    self.ax1.add_patch(rect)
                    
                    # Add headlights
                    if vehicle.direction in ['N', 'S']:
                        self.ax1.plot(vehicle.x - 1.5, vehicle.y + 5, 'o', color='yellow', markersize=2.5, zorder=6)
                        self.ax1.plot(vehicle.x + 1.5, vehicle.y + 5, 'o', color='yellow', markersize=2.5, zorder=6)
                    else:
                        self.ax1.plot(vehicle.x + 5, vehicle.y - 1.5, 'o', color='yellow', markersize=2.5, zorder=6)
                        self.ax1.plot(vehicle.x + 5, vehicle.y + 1.5, 'o', color='yellow', markersize=2.5, zorder=6)
                    
                    # Remove if past intersection
                    if vehicle.passed_intersection:
                        self.vehicles[direction][lane_idx].remove(vehicle)
                        self.total_vehicles_passed += 1
        
        # Draw lane numbers
        for i, offset in enumerate(self.lanes['N']):
            self.ax1.text(offset, -115, f'L{i+1}', ha='center', fontsize=8, color='white', fontweight='bold')
        for i, offset in enumerate(self.lanes['S']):
            self.ax1.text(offset, 115, f'L{i+1}', ha='center', fontsize=8, color='white', fontweight='bold')
        for i, offset in enumerate(self.lanes['E']):
            self.ax1.text(115, offset, f'L{i+1}', ha='center', fontsize=8, color='white', fontweight='bold')
        for i, offset in enumerate(self.lanes['W']):
            self.ax1.text(-115, offset, f'L{i+1}', ha='center', fontsize=8, color='white', fontweight='bold')
    
    def draw_metrics(self):
        """Draw real-time metrics graph"""
        self.ax2.clear()
        
        if not hasattr(self, 'reward_history'):
            self.reward_history = []
            self.queue_history = []
        
        if len(self.reward_history) > 0:
            time_steps = range(len(self.reward_history))
            
            # Reward on left y-axis
            line1 = self.ax2.plot(time_steps, self.reward_history, 'b-', linewidth=2.5, label='Reward', alpha=0.8)
            self.ax2.fill_between(time_steps, self.reward_history, alpha=0.2, color='blue')
            self.ax2.set_xlabel('Time Step', fontsize=10, fontweight='bold')
            self.ax2.set_ylabel('Cumulative Reward', color='b', fontsize=10, fontweight='bold')
            self.ax2.tick_params(axis='y', labelcolor='b')
            self.ax2.grid(True, alpha=0.3, linewidth=0.5)
            
            self.ax2.set_title('Performance Metrics', fontsize=11, fontweight='bold')
            self.ax2.set_facecolor('#f0f0f0')
        else:
            self.ax2.text(0.5, 0.5, 'Collecting data...', ha='center', va='center',
                         transform=self.ax2.transAxes, fontsize=12, fontweight='bold')
            self.ax2.set_facecolor('#f0f0f0')
    
    def draw_queue_chart(self):
        """Draw queue visualization"""
        self.ax3.clear()
        
        if not hasattr(self, 'queue_history'):
            self.queue_history = []
        
        if len(self.queue_history) > 0:
            time_steps = range(len(self.queue_history))
            
            # Queue chart
            self.ax3.plot(time_steps, self.queue_history, 'r-', linewidth=2.5, label='Queue Size', alpha=0.8)
            self.ax3.fill_between(time_steps, self.queue_history, alpha=0.2, color='red')
            self.ax3.set_xlabel('Time Step', fontsize=10, fontweight='bold')
            self.ax3.set_ylabel('Vehicles in Queue', color='r', fontsize=10, fontweight='bold')
            self.ax3.tick_params(axis='y', labelcolor='r')
            self.ax3.grid(True, alpha=0.3, linewidth=0.5)
            
            self.ax3.set_title('Queue Management', fontsize=11, fontweight='bold')
            self.ax3.set_facecolor('#f0f0f0')
        else:
            self.ax3.text(0.5, 0.5, 'Collecting data...', ha='center', va='center',
                         transform=self.ax3.transAxes, fontsize=12, fontweight='bold')
            self.ax3.set_facecolor('#f0f0f0')
    
    def update(self, frame):
        """Update animation frame"""
        # Fixed timing baseline control
        phase_duration = 20  # 20 steps per phase (2 seconds per step with 100ms interval)
        phase_sequence = [0, 4, 2, 6]  # NS, EW, NSL, EWL
        
        # Determine current phase
        cycle_position = (self.step_count // phase_duration) % len(phase_sequence)
        self.current_phase = phase_sequence[cycle_position]
        self.phase_counter = (self.step_count % phase_duration)
        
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
        
        # Draw components
        self.draw_intersection()
        self.draw_metrics()
        self.draw_queue_chart()
        
        return self.ax1, self.ax2, self.ax3

def main():
    print("\n" + "="*80)
    print(" "*20 + "🚗 TRAFFIC MANAGEMENT SYSTEM - ANIMATED SIMULATION 🚗")
    print("="*80)
    print("\n📊 Starting animated traffic simulation with moving vehicles...")
    print("   • Watch vehicles move through the 4-way intersection")
    print("   • See how traffic lights control traffic flow")
    print("   • Monitor real-time performance metrics")
    print("   • Press Ctrl+C to stop\n")
    print("="*80 + "\n")
    
    sim = TrafficSimulation()
    
    # Create animation at 100ms per frame = 10 FPS
    anim = FuncAnimation(sim.fig, sim.update, frames=600, 
                        interval=100, blit=False, repeat=True)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()

if __name__ == "__main__":
    main()
