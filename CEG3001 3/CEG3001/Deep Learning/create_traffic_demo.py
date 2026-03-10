#!/usr/bin/env python3
"""
Traffic Management System - Static Demonstration
Creates numbered frames showing traffic control
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

def create_traffic_display():
    """Create traffic management display"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    
    print("Creating traffic visualization...")
    
    # Create 3 demonstration frames
    scenarios = [
        {
            'title': 'FRAME 1: NORTH-SOUTH GREEN',
            'moving': ['N', 'S'],
            'stopped': ['E', 'W'],
            'desc': 'North and South: GO | East and West: STOP'
        },
        {
            'title': 'FRAME 2: TRANSITION',
            'moving': [],
            'stopped': [],
            'desc': 'Yellow Lights - All cars prepare to stop'
        },
        {
            'title': 'FRAME 3: EAST-WEST GREEN',
            'moving': ['E', 'W'],
            'stopped': ['N', 'S'],
            'desc': 'East and West: GO | North and South: STOP'
        }
    ]
    
    for frame_num, scenario in enumerate(scenarios, 1):
        fig, ax = plt.subplots(figsize=(12, 10))
        fig.suptitle(f"🚨 {scenario['title']} 🚨", 
                    fontsize=14, fontweight='bold', color='darkred')
        
        ax.set_xlim(-120, 120)
        ax.set_ylim(-120, 120)
        ax.set_aspect('equal')
        ax.set_facecolor('#1a1a1a')
        
        # Roads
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
        
        # Traffic lights
        light_pos = {'N': (35, 0), 'S': (-35, 0), 'E': (0, 35), 'W': (0, -35)}
        for direction in ['N', 'S', 'E', 'W']:
            if direction in scenario['moving']:
                color = '#00FF00'
                label = 'GO'
            elif direction in scenario['stopped']:
                color = '#FF0000'
                label = 'STOP'
            else:
                color = '#FFFF00'
                label = 'YELLOW'
            
            x, y = light_pos[direction]
            ax.add_patch(Circle((x, y), 6, color=color, ec='white', linewidth=2, zorder=10))
            ax.text(x, y-12, label, ha='center', fontsize=8, fontweight='bold', color=color)
        
        # 4 cars per direction
        cars = {
            'N': [(0, -80), (0, -55), (0, -30), (0, -5)],
            'S': [(0, 80), (0, 55), (0, 30), (0, 5)],
            'E': [(80, 0), (55, 0), (30, 0), (5, 0)],
            'W': [(-80, 0), (-55, 0), (-30, 0), (-5, 0)]
        }
        
        for direction in ['N', 'S', 'E', 'W']:
            car_color = '#00FF00' if direction in scenario['moving'] else '#FF0000'
            
            for i, (x, y) in enumerate(cars[direction]):
                if direction in ['N', 'S']:
                    car_rect = Rectangle((x - 5, y - 8), 10, 16,
                                        facecolor=car_color, edgecolor='white', linewidth=2, zorder=5)
                else:
                    car_rect = Rectangle((x - 8, y - 5), 16, 10,
                                        facecolor=car_color, edgecolor='white', linewidth=2, zorder=5)
                
                ax.add_patch(car_rect)
                ax.text(x, y, str(i+1), ha='center', va='center', 
                       fontsize=8, fontweight='bold', color='black')
        
        # Info
        info_text = f"""
TRAFFIC CONTROL DEMO
{scenario['desc']}

Moving: {', '.join(scenario['moving']) if scenario['moving'] else 'None'}
Stopped: {', '.join(scenario['stopped']) if scenario['stopped'] else 'All'}
        """
        ax.text(-115, -115, info_text, fontsize=9, verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='#FFD700', alpha=0.9, pad=0.8),
               family='monospace', fontweight='bold')
        
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        
        filename = f'traffic_demo_frame_{frame_num}.png'
        plt.savefig(filename, dpi=100, facecolor='white')
        plt.close()
        print(f"✓ Created: {filename}")
    
    print("\n✅ Traffic Management visualization created!")
    print("Files generated:")
    for i in range(1, 4):
        print(f"   • traffic_demo_frame_{i}.png")
    print("\nOpen these PNG files to see the traffic control system in action!")

if __name__ == "__main__":
    create_traffic_display()
