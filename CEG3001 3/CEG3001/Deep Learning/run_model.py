#!/usr/bin/env python3
"""
Traffic Management System - Baseline Control Runner
This module runs the traffic light control system with baseline (fixed-timing) control.
Outputs: metrics tracking and visualization of system performance.
"""

import os
import sys

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import numpy as np
import platform
from SumoEnv import SumoEnv
from TrafficGenerator import TrafficGenerator
from tl_main import TLAgent
import utils
import copy
import argparse


def get_sumo_binary(gui=False):
    """Get the correct SUMO binary for the current operating system."""
    system = platform.system()
    
    if system == "Windows":
        return 'sumo-gui.exe' if gui else 'sumo.exe'
    elif system == "Darwin":  # macOS
        return 'sumo-gui' if gui else 'sumo'
    else:  # Linux
        return 'sumo-gui' if gui else 'sumo'


def verify_setup():
    """Verify that the required files exist."""
    required_files = [
        'Intersection/ts.4L.sumocfg',
        'Intersection/intersection.4L.net.xml',
        'seed.npy',
        'Model.py',
        'SumoEnv.py',
        'TrafficGenerator.py',
        'tl_main.py'
    ]
    
    missing = []
    for file in required_files:
        if not os.path.exists(file):
            missing.append(file)
    
    if missing:
        print("ERROR: Missing required files:")
        for f in missing:
            print(f"  - {f}")
        return False
    
    print("✓ Setup verification passed. All required files present.")
    return True


def run_baseline_control(num_episodes=100, gui=False, verbose=True):
    """
    Run baseline (fixed-timing) traffic light control.
    
    Args:
        num_episodes (int): Number of episodes to run
        gui (bool): Whether to use SUMO GUI
        verbose (bool): Whether to print detailed output
    """
    
    print("\n" + "="*60)
    print("TRAFFIC MANAGEMENT SYSTEM - BASELINE CONTROL")
    print("="*60)
    
    # Verify setup
    if not verify_setup():
        return False
    
    # Configuration
    max_steps = 5400  # seconds (1.5 hours per episode)
    num_experiments = 1
    
    # Get SUMO binary
    sumo_binary = get_sumo_binary(gui)
    
    print(f"\nConfiguration:")
    print(f"  - Max steps per episode: {max_steps} seconds")
    print(f"  - Number of episodes: {num_episodes}")
    print(f"  - SUMO binary: {sumo_binary}")
    print(f"  - GUI mode: {gui}")
    print(f"  - System: {platform.system()}")
    
    # Initialize components
    print(f"\nInitializing components...")
    traffic_gen = TrafficGenerator(max_steps)
    qmodel_filename, stats_filename = utils.get_file_names()
    init_experiment, init_epoch = utils.get_init_epoch(stats_filename, num_episodes)
    
    print(f"  - Init experiment: {init_experiment}")
    print(f"  - Init epoch: {init_epoch}")
    
    # Load or create stats
    stats = utils.get_stats(stats_filename, num_experiments, num_episodes, learn=False)
    
    # Load seed for reproducible traffic generation
    if os.path.exists('seed.npy'):
        seeds = np.load('seed.npy')
        print(f"  - Seeds loaded: {len(seeds)} random seeds")
    else:
        print("  - WARNING: seed.npy not found. Generating random seeds...")
        seeds = np.arange(num_episodes)
    
    print("\n" + "-"*60)
    print("BASELINE CONTROL - Fixed Timing Traffic Light Control")
    print("-"*60)
    print("Action sequence: NS_Green → NS_Yellow → EW_Green → EW_Yellow (repeat)")
    print("Green duration: 10 seconds | Yellow duration: 4 seconds")
    print("-"*60 + "\n")
    
    # Run baseline control
    try:
        for experiment in range(init_experiment, num_experiments):
            print(f"\nExperiment {experiment}")
            
            env = SumoEnv(sumo_binary, max_steps, gui=gui)
            tl = TLAgent(
                env, traffic_gen, max_steps, num_experiments, num_episodes,
                qmodel_filename, stats_filename, stats, init_epoch, learn=False
            )
            
            # Run baseline (fixed timing) control
            tl.execute_classical(experiment, seeds)
            
            # Prepare for next experiment
            stats = copy.deepcopy(tl.stats)
            
            if verbose:
                print("\nPerformance Summary:")
                print(f"  Total negative waiting time: {np.sum(stats['rewards'])} seconds")
                print(f"  Total intersection queue: {np.sum(stats['intersection_queue'])} vehicles")
                print(f"  Average queue size per episode: {np.mean(stats['intersection_queue'])} vehicles")
            
            # Plot results
            print("\nGenerating performance plots...")
            utils.plot_rewards(stats['rewards'][0:experiment+1, :])
            utils.plot_intersection_queue_size(stats['intersection_queue'][0:experiment+1, :])
            
            del env
            del tl
            
            print(f"✓ Experiment {experiment} complete")
        
        print("\n" + "="*60)
        print("BASELINE CONTROL RUN COMPLETED SUCCESSFULLY")
        print("="*60)
        return True
        
    except Exception as e:
        print(f"\nERROR during execution: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_deep_learning_evaluation(num_episodes=100, gui=False, verbose=True):
    """
    Run learned Deep Learning model evaluation.
    
    Args:
        num_episodes (int): Number of episodes to run
        gui (bool): Whether to use SUMO GUI
        verbose (bool): Whether to print detailed output
    """
    
    print("\n" + "="*60)
    print("TRAFFIC MANAGEMENT SYSTEM - DEEP LEARNING EVALUATION")
    print("="*60)
    
    # Verify setup
    if not verify_setup():
        return False
    
    max_steps = 5400
    num_experiments = 1
    sumo_binary = get_sumo_binary(gui)
    
    print(f"\nConfiguration:")
    print(f"  - SUMO binary: {sumo_binary}")
    print(f"  - GUI mode: {gui}")
    
    # Initialize components
    traffic_gen = TrafficGenerator(max_steps)
    qmodel_filename, stats_filename = utils.get_file_names()
    init_experiment, init_epoch = utils.get_init_epoch(stats_filename, num_episodes)
    stats = utils.get_stats(stats_filename, num_experiments, num_episodes, learn=False)
    
    if os.path.exists('seed.npy'):
        seeds = np.load('seed.npy')
    else:
        seeds = np.arange(num_episodes)
    
    try:
        for experiment in range(init_experiment, num_experiments):
            print(f"\nExperiment {experiment} - Deep Learning Evaluation")
            
            env = SumoEnv(sumo_binary, max_steps, gui=gui)
            tl = TLAgent(
                env, traffic_gen, max_steps, num_experiments, num_episodes,
                qmodel_filename, stats_filename, stats, init_epoch, learn=False
            )
            
            # Run learned model evaluation
            tl.evaluate_model(experiment, seeds)
            
            stats = copy.deepcopy(tl.stats)
            
            if verbose:
                print("\nPerformance Summary:")
                print(f"  Total negative waiting time: {np.sum(stats['rewards'])} seconds")
                print(f"  Total intersection queue: {np.sum(stats['intersection_queue'])} vehicles")
            
            utils.plot_rewards(stats['rewards'][0:experiment+1, :])
            utils.plot_intersection_queue_size(stats['intersection_queue'][0:experiment+1, :])
            
            del env
            del tl
            
            print(f"✓ Experiment {experiment} complete")
        
        print("\n" + "="*60)
        print("DEEP LEARNING EVALUATION COMPLETED SUCCESSFULLY")
        print("="*60)
        return True
        
    except Exception as e:
        print(f"\nERROR during execution: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Traffic Management System Runner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_model.py baseline                    # Run baseline control
  python run_model.py baseline --gui              # Run with SUMO GUI
  python run_model.py baseline --episodes 50      # Run 50 episodes
  python run_model.py learning                    # Run DL evaluation
        """
    )
    
    parser.add_argument(
        'mode',
        choices=['baseline', 'learning'],
        help='Control mode: baseline (fixed-timing) or learning (deep learning)'
    )
    parser.add_argument(
        '--episodes', type=int, default=100,
        help='Number of episodes to run (default: 100)'
    )
    parser.add_argument(
        '--gui', action='store_true',
        help='Enable SUMO GUI visualization'
    )
    parser.add_argument(
        '--quiet', action='store_true',
        help='Suppress verbose output'
    )
    
    args = parser.parse_args()
    
    if args.mode == 'baseline':
        success = run_baseline_control(
            num_episodes=args.episodes,
            gui=args.gui,
            verbose=not args.quiet
        )
    else:  # learning
        success = run_deep_learning_evaluation(
            num_episodes=args.episodes,
            gui=args.gui,
            verbose=not args.quiet
        )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
