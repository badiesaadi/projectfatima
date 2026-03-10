"""
Traffic Management System - Visualization Module
Provides real-time and post-simulation visualization of traffic metrics.
"""

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.gridspec import GridSpec
import numpy as np
import seaborn as sns
from collections import deque


class TrafficVisualizer:
    """Real-time visualization of traffic metrics."""
    
    def __init__(self, max_history=300):
        """
        Initialize visualizer.
        
        Args:
            max_history (int): Number of steps to keep in rolling window
        """
        self.max_history = max_history
        self.waiting_times = deque(maxlen=max_history)
        self.queue_sizes = deque(maxlen=max_history)
        self.throughput = deque(maxlen=max_history)
        self.timestamps = deque(maxlen=max_history)
        self.step_count = 0
        
        self.fig = None
        self.axes = None
        
    def add_metric(self, waiting_time, queue_size, throughput=0):
        """
        Add metrics from a simulation step.
        
        Args:
            waiting_time (float): Cumulative waiting time
            queue_size (int): Number of vehicles in intersection queue
            throughput (int): Number of vehicles that passed through intersection
        """
        self.waiting_times.append(waiting_time)
        self.queue_sizes.append(queue_size)
        self.throughput.append(throughput)
        self.timestamps.append(self.step_count)
        self.step_count += 1
    
    def create_dashboard(self):
        """Create a dashboard with multiple subplots."""
        self.fig = plt.figure(figsize=(14, 10))
        gs = GridSpec(3, 2, figure=self.fig)
        
        self.ax_wait = self.fig.add_subplot(gs[0, :])
        self.ax_queue = self.fig.add_subplot(gs[1, 0])
        self.ax_throughput = self.fig.add_subplot(gs[1, 1])
        self.ax_heatmap = self.fig.add_subplot(gs[2, :])
        
        self.fig.suptitle('Traffic Management System - Real-time Dashboard', fontsize=16, fontweight='bold')
        
        return self.fig
    
    def update_dashboard(self):
        """Update dashboard with current metrics."""
        if self.fig is None:
            self.create_dashboard()
        
        timestamps = list(self.timestamps)
        
        # Plot 1: Waiting Times (line plot)
        self.ax_wait.clear()
        self.ax_wait.plot(timestamps, list(self.waiting_times), 'b-', linewidth=2, label='Cumulative Waiting Time')
        self.ax_wait.fill_between(timestamps, list(self.waiting_times), alpha=0.3)
        self.ax_wait.set_ylabel('Waiting Time (seconds)', fontsize=10)
        self.ax_wait.set_title('Cumulative Waiting Time Over Time', fontsize=12, fontweight='bold')
        self.ax_wait.grid(True, alpha=0.3)
        self.ax_wait.legend()
        
        # Plot 2: Queue Size (bar chart)
        self.ax_queue.clear()
        colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(self.queue_sizes)))
        self.ax_queue.bar(range(len(self.queue_sizes)), list(self.queue_sizes), color=colors)
        self.ax_queue.set_ylabel('Queue Size (vehicles)', fontsize=10)
        self.ax_queue.set_title('Intersection Queue Size', fontsize=12, fontweight='bold')
        self.ax_queue.grid(True, alpha=0.3, axis='y')
        
        # Plot 3: Throughput (vehicles passing)
        self.ax_throughput.clear()
        self.ax_throughput.plot(timestamps, list(self.throughput), 'g-', linewidth=2, marker='o', label='Throughput')
        self.ax_throughput.set_ylabel('Vehicles Passed', fontsize=10)
        self.ax_throughput.set_title('Vehicle Throughput', fontsize=12, fontweight='bold')
        self.ax_throughput.grid(True, alpha=0.3)
        self.ax_throughput.legend()
        
        # Plot 4: Heatmap of metrics
        self.ax_heatmap.clear()
        if len(self.waiting_times) > 0:
            metrics = np.array([
                list(self.waiting_times),
                list(self.queue_sizes),
                list(self.throughput)
            ])
            im = self.ax_heatmap.imshow(metrics, aspect='auto', cmap='YlOrRd', interpolation='nearest')
            self.ax_heatmap.set_yticks([0, 1, 2])
            self.ax_heatmap.set_yticklabels(['Waiting Time', 'Queue Size', 'Throughput'])
            self.ax_heatmap.set_xlabel('Simulation Step', fontsize=10)
            self.ax_heatmap.set_title('Metrics Heatmap', fontsize=12, fontweight='bold')
            plt.colorbar(im, ax=self.ax_heatmap)
        
        plt.tight_layout()
        return self.fig
    
    def plot_final_report(self, reward_store, queue_store, title_prefix="Traffic Management System"):
        """
        Create final report plots from episode data.
        
        Args:
            reward_store (np.ndarray): 2D array of rewards [experiments, episodes]
            queue_store (np.ndarray): 2D array of queue sizes [experiments, episodes]
            title_prefix (str): Prefix for plot titles
        """
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'{title_prefix} - Final Report', fontsize=16, fontweight='bold')
        
        # Plot 1: Mean rewards per episode
        ax = axes[0, 0]
        mean_rewards = np.mean(reward_store, axis=0)
        std_rewards = np.std(reward_store, axis=0)
        ax.plot(mean_rewards, 'b-', linewidth=2, label='Mean Negative Waiting Time')
        ax.fill_between(range(len(mean_rewards)), 
                         mean_rewards - std_rewards,
                         mean_rewards + std_rewards,
                         alpha=0.3, color='blue', label='±1 STD')
        ax.set_xlabel('Episode')
        ax.set_ylabel('Cumulative Negative Waiting Time (seconds)')
        ax.set_title('Performance: Negative Waiting Time', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Plot 2: Mean queue size per episode
        ax = axes[0, 1]
        mean_queue = np.mean(queue_store, axis=0)
        std_queue = np.std(queue_store, axis=0)
        ax.plot(mean_queue, 'r-', linewidth=2, label='Mean Queue Size')
        ax.fill_between(range(len(mean_queue)),
                         mean_queue - std_queue,
                         mean_queue + std_queue,
                         alpha=0.3, color='red', label='±1 STD')
        ax.set_xlabel('Episode')
        ax.set_ylabel('Average Queue Size (vehicles)')
        ax.set_title('Performance: Intersection Queue', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Plot 3: Distribution of rewards
        ax = axes[1, 0]
        ax.hist(mean_rewards, bins=20, color='blue', alpha=0.7, edgecolor='black')
        ax.axvline(np.mean(mean_rewards), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(mean_rewards):.2f}')
        ax.set_xlabel('Cumulative Negative Waiting Time (seconds)')
        ax.set_ylabel('Frequency')
        ax.set_title('Distribution of Performance Metrics', fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # Plot 4: Distribution of queue sizes
        ax = axes[1, 1]
        ax.hist(mean_queue, bins=20, color='red', alpha=0.7, edgecolor='black')
        ax.axvline(np.mean(mean_queue), color='blue', linestyle='--', linewidth=2, label=f'Mean: {np.mean(mean_queue):.2f}')
        ax.set_xlabel('Average Queue Size (vehicles)')
        ax.set_ylabel('Frequency')
        ax.set_title('Distribution of Queue Sizes', fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        return fig
    
    def show(self):
        """Display all plots."""
        plt.show()
    
    def save(self, filename):
        """Save current figure to file."""
        if self.fig is not None:
            self.fig.savefig(filename, dpi=150, bbox_inches='tight')
            print(f"✓ Visualization saved to {filename}")


class PerformanceComparator:
    """Compare performance between baseline and deep learning control."""
    
    @staticmethod
    def compare_methods(baseline_rewards, baseline_queue, 
                       learning_rewards, learning_queue,
                       method_names=["Baseline", "Deep Learning"]):
        """
        Compare two control methods side-by-side.
        
        Args:
            baseline_rewards: Rewards from baseline control
            baseline_queue: Queue sizes from baseline control
            learning_rewards: Rewards from learning control
            learning_queue: Queue sizes from learning control
            method_names: Names of the two methods
        """
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Traffic Control Methods Comparison', fontsize=16, fontweight='bold')
        
        methods = [method_names[0], method_names[1]]
        baseline_mean_reward = np.mean(baseline_rewards)
        learning_mean_reward = np.mean(learning_rewards)
        baseline_mean_queue = np.mean(baseline_queue)
        learning_mean_queue = np.mean(learning_queue)
        
        # Plot 1: Mean rewards comparison
        ax = axes[0, 0]
        bars = ax.bar(methods, [baseline_mean_reward, learning_mean_reward], 
                     color=['#FF6B6B', '#4ECDC4'], alpha=0.8, edgecolor='black', linewidth=2)
        ax.set_ylabel('Mean Negative Waiting Time (seconds)', fontsize=11)
        ax.set_title('Performance Comparison: Waiting Time', fontweight='bold', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}', ha='center', va='bottom', fontsize=10)
        
        # Plot 2: Mean queue comparison
        ax = axes[0, 1]
        bars = ax.bar(methods, [baseline_mean_queue, learning_mean_queue],
                     color=['#FF6B6B', '#4ECDC4'], alpha=0.8, edgecolor='black', linewidth=2)
        ax.set_ylabel('Mean Queue Size (vehicles)', fontsize=11)
        ax.set_title('Performance Comparison: Queue Size', fontweight='bold', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}', ha='center', va='bottom', fontsize=10)
        
        # Plot 3: Reward trends
        ax = axes[1, 0]
        ax.plot(np.mean(baseline_rewards, axis=0), marker='o', label=method_names[0], linewidth=2)
        ax.plot(np.mean(learning_rewards, axis=0), marker='s', label=method_names[1], linewidth=2)
        ax.set_xlabel('Episode', fontsize=11)
        ax.set_ylabel('Mean Negative Waiting Time', fontsize=11)
        ax.set_title('Waiting Time Trend', fontweight='bold', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=10)
        
        # Plot 4: Queue trends
        ax = axes[1, 1]
        ax.plot(np.mean(baseline_queue, axis=0), marker='o', label=method_names[0], linewidth=2)
        ax.plot(np.mean(learning_queue, axis=0), marker='s', label=method_names[1], linewidth=2)
        ax.set_xlabel('Episode', fontsize=11)
        ax.set_ylabel('Mean Queue Size', fontsize=11)
        ax.set_title('Queue Size Trend', fontweight='bold', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=10)
        
        plt.tight_layout()
        return fig
    
    @staticmethod
    def generate_summary_table(baseline_rewards, baseline_queue,
                              learning_rewards, learning_queue):
        """
        Generate a summary table of performance metrics.
        
        Returns:
            str: Formatted summary table
        """
        
        summary = "\n" + "="*70 + "\n"
        summary += "TRAFFIC MANAGEMENT SYSTEM - PERFORMANCE SUMMARY\n"
        summary += "="*70 + "\n\n"
        
        summary += f"{'Metric':<30} {'Baseline':<20} {'Deep Learning':<20}\n"
        summary += "-"*70 + "\n"
        
        # Waiting time metrics
        bl_wait_mean = np.mean(baseline_rewards)
        dl_wait_mean = np.mean(learning_rewards)
        improvement = ((dl_wait_mean - bl_wait_mean) / abs(bl_wait_mean) * 100) if bl_wait_mean != 0 else 0
        
        summary += f"{'Mean Neg. Waiting Time (s)':<30} {bl_wait_mean:>19.2f} {dl_wait_mean:>19.2f}\n"
        summary += f"{'Improvement (%)':<30} {'-':>19} {improvement:>19.2f}%\n"
        
        # Queue metrics
        bl_queue_mean = np.mean(baseline_queue)
        dl_queue_mean = np.mean(learning_queue)
        queue_improvement = ((bl_queue_mean - dl_queue_mean) / bl_queue_mean * 100) if bl_queue_mean != 0 else 0
        
        summary += f"{'Mean Queue Size (vehicles)':<30} {bl_queue_mean:>19.2f} {dl_queue_mean:>19.2f}\n"
        summary += f"{'Queue Improvement (%)':<30} {'-':>19} {queue_improvement:>19.2f}%\n"
        
        # Variability
        summary += f"{'Waiting Time Std Dev (s)':<30} {np.std(baseline_rewards):>19.2f} {np.std(learning_rewards):>19.2f}\n"
        summary += f"{'Queue Size Std Dev':<30} {np.std(baseline_queue):>19.2f} {np.std(learning_queue):>19.2f}\n"
        
        summary += "\n" + "="*70 + "\n"
        
        return summary
