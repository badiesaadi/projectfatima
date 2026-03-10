#!/usr/bin/env python3
"""
Quick test to verify system works without TensorFlow lag
"""
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

print("=" * 60)
print("TRAFFIC MANAGEMENT SYSTEM - CORE TEST")
print("=" * 60)

# Test 1: Mock SUMO
print("\n✓ Test 1: Mock SUMO Environment")
from mock_sumo import MockSumoEnv
env = MockSumoEnv(max_steps=5400)
state = env.start()
print(f"  - State shape: {state.shape}")
print(f"  - Queue: {env.get_intersection_q_per_step()}")

# Test 2: Steps
print("\n✓ Test 2: Simulation Steps")
for i in range(5):
    reward, next_state, done = env.step(num_steps=1)
print(f"  - Completed 5 steps")
print(f"  - Last reward: {reward:.2f}")

# Test 3: TrafficGenerator
print("\n✓ Test 3: Traffic Generator")
from TrafficGenerator import TrafficGenerator
tg = TrafficGenerator(5400)
tg.generate_routefile(seed=42)
print(f"  - Route file generated")

# Test 4: Parse utils
print("\n✓ Test 4: Utilities")
import utils
print(f"  - Utils module loaded")

print("\n" + "=" * 60)
print("✅ SUCCESS: All basic tests passed!")
print("=" * 60)
print("\nSystem is ready. To use the full system:")
print("1. Install SUMO: brew install sumo xerces-c")
print("2. Run: python run_model.py")
