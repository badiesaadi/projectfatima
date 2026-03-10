#!/usr/bin/env python3
"""
Traffic Management System - Standalone Test Runner
Tests the system using mock SUMO (no SUMO installation required)
"""

import os
import sys
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import numpy as np
from mock_sumo import MockSumoEnv
from Model import Model
from TrafficGenerator import TrafficGenerator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


class BaselineController:
    """Simplified baseline traffic light controller"""
    
    def __init__(self, green_duration=10, yellow_duration=4):
        self.green_duration = green_duration
        self.yellow_duration = yellow_duration
        self.PHASE_NS_GREEN = 0
        self.PHASE_NS_YELLOW = 1
        self.PHASE_EW_GREEN = 4
        self.PHASE_EW_YELLOW = 5
        self.PHASE_NSL_GREEN = 2
        self.PHASE_NSL_YELLOW = 3
        self.PHASE_EWL_GREEN = 6
        self.PHASE_EWL_YELLOW = 7
        self.current_phase = 0
        self.phase_steps = 0
    
    def get_next_action(self):
        """Get next traffic light action in fixed sequence"""
        # Sequence: NS_Green → EW_Green → NSL_Green → EWL_Green (repeat)
        phase_sequence = [0, 4, 2, 6]  # NS, EW, NSL, EWL
        
        if self.phase_steps >= self.green_duration:
            self.phase_steps = 0
            current_idx = phase_sequence.index(self.current_phase)
            next_idx = (current_idx + 1) % len(phase_sequence)
            self.current_phase = phase_sequence[next_idx]
        
        self.phase_steps += 1
        return self.current_phase


def run_baseline_test(num_episodes=5, mock=True):
    """Run baseline control test"""
    
    print("\n" + "="*70)
    print("TRAFFIC MANAGEMENT SYSTEM - BASELINE CONTROL TEST")
    print("="*70)
    print(f"Mode: {'MOCK' if mock else 'REAL SUMO'}")
    print(f"Episodes: {num_episodes}")
    print("-"*70 + "\n")
    
    # Initialize
    max_steps = 300  # Shorter for testing
    env = MockSumoEnv(max_steps=max_steps) if mock else None
    controller = BaselineController(green_duration=10, yellow_duration=4)
    
    metrics = {
        'rewards': [],
        'queues': [],
        'avg_rewards': [],
        'avg_queues': []
    }
    
    # Run episodes
    for episode in range(num_episodes):
        print(f"Episode {episode + 1}/{num_episodes}")
        
        # Reset
        state = env.start() if mock else None
        controller.current_phase = 0
        controller.phase_steps = 0
        
        episode_rewards = []
        episode_queues = []
        step = 0
        done = False
        
        while not done and step < max_steps:
            # Get action
            action = controller.get_next_action()
            
            # Execute action (10 steps at green, 4 at yellow)
            duration = 10 if action in [0, 2, 4, 6] else 4
            reward, next_state, done = env.step(duration)
            queue = env.get_intersection_q_per_step()
            
            episode_rewards.append(reward)
            episode_queues.append(queue)
            
            step += 1
            
            if step % 10 == 0:
                print(f"  Step {step}: Reward={reward:.1f}, Queue={queue}")
        
        # Store metrics
        total_reward = sum(episode_rewards)
        avg_queue = np.mean(episode_queues)
        
        metrics['rewards'].append(total_reward)
        metrics['queues'].append(avg_queue)
        metrics['avg_rewards'].append(total_reward / len(episode_rewards) if episode_rewards else 0)
        metrics['avg_queues'].append(avg_queue)
        
        print(f"  ✓ Episode complete: Total Reward={total_reward:.1f}, Avg Queue={avg_queue:.1f}\n")
    
    # Print summary
    print("-"*70)
    print("SUMMARY")
    print("-"*70)
    print(f"Mean Total Reward: {np.mean(metrics['rewards']):.2f}")
    print(f"Mean Avg Queue: {np.mean(metrics['avg_queues']):.2f}")
    print(f"Std Reward: {np.std(metrics['rewards']):.2f}")
    print(f"Std Queue: {np.std(metrics['avg_queues']):.2f}")
    
    # Plot results
    print("\n📊 Generating plots...")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
    
    # Plot 1: Total rewards
    ax1.bar(range(num_episodes), metrics['rewards'], color='steelblue', alpha=0.8, edgecolor='black')
    ax1.axhline(np.mean(metrics['rewards']), color='red', linestyle='--', linewidth=2, label='Mean')
    ax1.set_xlabel('Episode')
    ax1.set_ylabel('Total Reward')
    ax1.set_title('Baseline Control: Total Rewards per Episode')
    ax1.grid(True, alpha=0.3, axis='y')
    ax1.legend()
    
    # Plot 2: Average queue size
    ax2.plot(metrics['avg_queues'], marker='o', color='coral', linewidth=2, markersize=8, label='Avg Queue')
    ax2.axhline(np.mean(metrics['avg_queues']), color='red', linestyle='--', linewidth=2, label='Mean')
    ax2.set_xlabel('Episode')
    ax2.set_ylabel('Average Queue Size')
    ax2.set_title('Baseline Control: Queue Size per Episode')
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('baseline_test_results.png', dpi=150, bbox_inches='tight')
    print("✓ Plot saved: baseline_test_results.png")
    
    print("\n" + "="*70)
    print("✅ TEST COMPLETED SUCCESSFULLY")
    print("="*70 + "\n")
    
    return metrics


def main():
    """Main entry point"""
    try:
        metrics = run_baseline_test(num_episodes=5, mock=True)
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
