#!/usr/bin/env python3
import tkinter as tk
from tkinter import Canvas, Frame, Label
import numpy as np
import threading
import time

class TrafficSimulationGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Traffic Management System - Live Simulation")
        self.root.geometry("1000x700")
        
        # Simulation parameters
        self.phase_duration = 100
        self.cycle_step = 0
        self.step_count = 0
        self.running = True
        
        # Vehicle storage
        self.vehicles = {'N': [], 'S': [], 'E': [], 'W': []}
        self.vehicles_passed = {'N': 0, 'S': 0, 'E': 0, 'W': 0}
        
        # Setup UI
        self.setup_ui()
        
        # Start simulation in background thread
        self.sim_thread = threading.Thread(target=self.simulation_loop, daemon=True)
        self.sim_thread.start()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def setup_ui(self):
        """Setup the user interface"""
        title = Label(self.root, text="TRAFFIC MANAGEMENT SYSTEM - LIVE SIMULATION", 
                     font=("Arial", 16, "bold"), bg='#f0f0f0', fg='#FF6600')
        title.pack(pady=10)
        
        main_frame = Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Canvas (left side)
        self.canvas = Canvas(main_frame, width=650, height=650, bg='#90EE90', 
                            highlightthickness=2, highlightbackground='black')
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Info Frame (right side)
        info_frame = Frame(main_frame, bg='white', relief=tk.RIDGE, borderwidth=2)
        info_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Title
        info_title = Label(info_frame, text="TRAFFIC STATUS", font=("Arial", 12, "bold"),
                          bg='white', fg='#FF6600')
        info_title.pack(pady=10)
        
        # Phase label
        self.phase_label = Label(info_frame, text="PHASE: NORTH", font=("Arial", 14, "bold"), 
                                bg='white', fg='#00AA00')
        self.phase_label.pack(pady=5)
        
        # Directions status
        self.status_label = Label(info_frame, text="Moving: NORTH\nStopped: SOUTH, EAST, WEST",
                                 font=("Arial", 11), bg='white', justify=tk.LEFT)
        self.status_label.pack(pady=10, padx=10, anchor=tk.W)
        
        # Statistics
        sep1 = Label(info_frame, text="─" * 30, bg='white', fg='#999999')
        sep1.pack()
        
        self.passed_label = Label(info_frame, text="Vehicles Passed: 0", 
                                 font=("Arial", 10), bg='white')
        self.passed_label.pack(pady=5, anchor=tk.W, padx=10)
        
        self.step_label = Label(info_frame, text="Step: 0", font=("Arial", 10), bg='white')
        self.step_label.pack(pady=2, anchor=tk.W, padx=10)
        
        sep2 = Label(info_frame, text="─" * 30, bg='white', fg='#999999')
        sep2.pack(pady=5)
        
        self.queue_label = Label(info_frame, text="Queue Sizes:\nN: 0  S: 0\nE: 0  W: 0",
                                font=("Courier", 10), bg='white')
        self.queue_label.pack(pady=10, padx=10)        
        sep3 = Label(info_frame, text="─" * 30, bg='white', fg='#999999')
        sep3.pack(pady=5)
        
        self.cycle_label = Label(info_frame, text="Cycle Step: 0/100", font=("Arial", 10), bg='white')
        self.cycle_label.pack(pady=5, anchor=tk.W, padx=10)
    
    def get_current_phase(self):
        """Get current traffic phase (ONE direction at a time)"""
        phase_index = (self.cycle_step // self.phase_duration) % 4
        directions = ['N', 'S', 'E', 'W']
        moving_dir = directions[phase_index]
        stopped_dirs = [d for d in directions if d != moving_dir]
        
        phase_names = ['NORTH', 'SOUTH', 'EAST', 'WEST']
        return phase_names[phase_index], [moving_dir], stopped_dirs
    
    def spawn_vehicle(self, direction):
        """Spawn a new vehicle in the given direction with right-side rule"""
        if direction == 'N':
            # North: coming from top, moving DOWN
            # Right lane = EAST side = positive x
            x, y = 325 + 15, 150
        elif direction == 'S':
            # South: coming from bottom, moving UP
            # Right lane = WEST side = negative x
            x, y = 325 - 15, 500
        elif direction == 'E':
            # East: coming from right, moving LEFT
            # Right lane = SOUTH side = positive y
            x, y = 500, 325 + 15
        else:  # 'W'
            # West: coming from left, moving RIGHT
            # Right lane = NORTH side = negative y
            x, y = 150, 325 - 15
        
        vehicle = {
            'x': x,
            'y': y,
            'direction': direction,
            'stopped': False,
            'passed': False,
            'wait_time': 0
        }
        self.vehicles[direction].append(vehicle)
    
    def update_vehicles(self, moving_dirs, stopped_dirs):
        """Update vehicle positions"""
        for direction in self.vehicles:
            for vehicle in self.vehicles[direction]:
                if direction in moving_dirs:
                    # Moving toward junction
                    if direction == 'N':
                        # Coming from North (y=150), moving DOWN (south) toward junction (y=300-350)
                        if 300 <= vehicle['y'] < 350:  # In junction
                            vehicle['y'] += 5.5  # Faster through junction
                        else:
                            vehicle['y'] += 5.0  # Normal speed approaching
                    elif direction == 'S':
                        # Coming from South (y=500), moving UP (north) toward junction (y=300-350)
                        if 300 < vehicle['y'] <= 350:  # In junction
                            vehicle['y'] -= 5.5  # Faster through junction
                        else:
                            vehicle['y'] -= 5.0  # Normal speed approaching
                    elif direction == 'E':
                        # Coming from East (x=500), moving LEFT (west) toward junction (x=300-350)
                        if 300 < vehicle['x'] <= 350:  # In junction
                            vehicle['x'] -= 5.5  # Faster through junction
                        else:
                            vehicle['x'] -= 5.0  # Normal speed approaching
                    else:  # 'W'
                        # Coming from West (x=150), moving RIGHT (east) toward junction (x=300-350)
                        if 300 <= vehicle['x'] < 350:  # In junction
                            vehicle['x'] += 5.5  # Faster through junction
                        else:
                            vehicle['x'] += 5.0  # Normal speed approaching
                    
                    vehicle['stopped'] = False
                    
                else:
                    # Stopped at stop line - don't move
                    vehicle['stopped'] = True
                    vehicle['wait_time'] += 1
        
        # Remove vehicles that have exited
        for direction in self.vehicles:
            self.vehicles[direction] = [v for v in self.vehicles[direction] 
                                        if not self.is_vehicle_exited(v, direction)]
    
    def is_vehicle_exited(self, vehicle, direction):
        """Check if vehicle has exited the intersection"""
        if direction == 'N' and vehicle['y'] > 650:
            # Northbound traffic exited south side
            self.vehicles_passed[direction] += 1
            return True
        elif direction == 'S' and vehicle['y'] < 0:
            # Southbound traffic exited north side
            self.vehicles_passed[direction] += 1
            return True
        elif direction == 'E' and vehicle['x'] < 0:
            # Eastbound traffic exited west side
            self.vehicles_passed[direction] += 1
            return True
        elif direction == 'W' and vehicle['x'] > 650:
            # Westbound traffic exited east side
            self.vehicles_passed[direction] += 1
            return True
        return False
    
    def draw_canvas(self):
        """Draw the intersection and vehicles"""
        self.canvas.delete("all")
        
        # Draw grass background
        self.canvas.create_rectangle(0, 0, 650, 650, fill='#90EE90', outline='#90EE90')
        
        # Draw roads
        self.canvas.create_rectangle(300, 0, 350, 650, fill='#555555', outline='#555555')  # N-S road
        self.canvas.create_rectangle(0, 300, 650, 350, fill='#555555', outline='#555555')  # E-W road
        
        # Draw center lines
        self.canvas.create_line(325, 0, 325, 300, fill='#FFFF00', width=2, dash=(4, 4))
        self.canvas.create_line(325, 350, 325, 650, fill='#FFFF00', width=2, dash=(4, 4))
        self.canvas.create_line(0, 325, 300, 325, fill='#FFFF00', width=2, dash=(4, 4))
        self.canvas.create_line(350, 325, 650, 325, fill='#FFFF00', width=2, dash=(4, 4))
        
        # Draw stop lines (white)
        self.canvas.create_line(300, 300, 350, 300, fill='white', width=3)
        self.canvas.create_line(300, 350, 350, 350, fill='white', width=3)
        self.canvas.create_line(300, 300, 300, 350, fill='white', width=3)
        self.canvas.create_line(350, 300, 350, 350, fill='white', width=3)
        
        # Draw junction
        self.canvas.create_rectangle(300, 300, 350, 350, fill='#CCCCCC', outline='white', width=2)
        
        # Draw vehicles
        for direction in self.vehicles:
            for vehicle in self.vehicles[direction]:
                x, y = vehicle['x'], vehicle['y']
                size = 12
                color = '#00DD00' if not vehicle['stopped'] else '#DD0000'
                self.canvas.create_rectangle(x - size/2, y - size/2, x + size/2, y + size/2, 
                                            fill=color, outline='black', width=1)
        
        # Draw traffic lights
        phase_name, moving_dirs, stopped_dirs = self.get_current_phase()
        
        # North light
        north_color = '#00DD00' if 'N' in moving_dirs else '#DD0000'
        self.canvas.create_oval(320, 20, 330, 30, fill=north_color, outline='black', width=2)
        
        # South light
        south_color = '#00DD00' if 'S' in moving_dirs else '#DD0000'
        self.canvas.create_oval(320, 620, 330, 630, fill=south_color, outline='black', width=2)
        
        # East light
        east_color = '#00DD00' if 'E' in moving_dirs else '#DD0000'
        self.canvas.create_oval(620, 320, 630, 330, fill=east_color, outline='black', width=2)
        
        # West light
        west_color = '#00DD00' if 'W' in moving_dirs else '#DD0000'
        self.canvas.create_oval(20, 320, 30, 330, fill=west_color, outline='black', width=2)
        
        # Update info panel
        total_passed = sum(self.vehicles_passed.values())
        self.phase_label.config(text=f"PHASE: {phase_name}")
        self.status_label.config(text=f"Moving: {moving_dirs[0]}\nStopped: {', '.join(stopped_dirs)}")
        self.passed_label.config(text=f"Vehicles Passed: {total_passed}")
        self.step_label.config(text=f"Step: {self.step_count}")
        
        queue_text = f"Queue Sizes:\nN: {len(self.vehicles['N'])}  S: {len(self.vehicles['S'])}\nE: {len(self.vehicles['E'])}  W: {len(self.vehicles['W'])}"
        self.queue_label.config(text=queue_text)
        
        self.cycle_label.config(text=f"Cycle Step: {self.cycle_step % self.phase_duration}/{self.phase_duration}")
    
    def simulation_loop(self):
        """Main simulation loop"""
        while self.running:
            # Spawn vehicles
            if self.step_count % 15 == 0:
                for direction in ['N', 'S', 'E', 'W']:
                    self.spawn_vehicle(direction)
            
            # Get current phase
            phase_name, moving_dirs, stopped_dirs = self.get_current_phase()
            
            # Update vehicles
            self.update_vehicles(moving_dirs, stopped_dirs)
            
            # Draw canvas (GUI runs in main thread, so we need to use after)
            self.root.after(0, self.draw_canvas)
            
            # Increment counters
            self.cycle_step += 1
            self.step_count += 1
            
            # 20 FPS
            time.sleep(0.05)
    
    def on_closing(self):
        """Handle window closing"""
        self.running = False
        self.root.destroy()

if __name__ == "__main__":
    print("=" * 80)
    print("TRAFFIC MANAGEMENT SYSTEM - LIVE GUI")
    print("=" * 80)
    print("Starting live simulation with visual interface...")
    print("=" * 80)
    app = TrafficSimulationGUI()
