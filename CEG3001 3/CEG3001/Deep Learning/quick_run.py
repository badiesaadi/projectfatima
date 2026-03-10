#!/usr/bin/env python3
"""
Quick test runner for traffic management system
Uses mock SUMO to test without full SUMO installation
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_MLIR_CPU_FEATURES'] = '0'

import sys
import numpy as np

print("=" * 60)
print("TRAFFIC MANAGEMENT SYSTEM - QUICK TEST")
print("=" * 60)

# Test 1: Import mock SUMO
print("\n1. Testing mock SUMO environment...")
try:
    from mock_sumo import MockSumoEnv
    env = MockSumoEnv(max_steps=5400)
    state = env.start()
    print("   ✓ Mock SUMO environment created")
    print(f"   - Initial state shape: {state.shape}")
    print(f"   - Initial queue: {env.get_intersection_q_per_step()}")
except Exception as e:
    print(f"   ✗ Error: {e}")
    sys.exit(1)

# Test 2: Test basic environment step
print("\n2. Testing environment step...")
try:
    reward, next_state, done = env.step(num_steps=1)
    print(f"   ✓ Step executed")
    print(f"   - Next state shape: {next_state.shape if hasattr(next_state, 'shape') else 'N/A'}")
    print(f"   - Reward: {reward:.2f}")
    print(f"   - Done: {done}")
except Exception as e:
    print(f"   ✗ Error: {e}")
    sys.exit(1)

# Test 3: Test TrafficGenerator
print("\n3. Testing TrafficGenerator...")
try:
    from TrafficGenerator import TrafficGenerator
    traffic_gen = TrafficGenerator(5400)
    traffic_gen.generate_routefile(seed=42)
    print("   ✓ TrafficGenerator working")
    print(f"   - Route file generated successfully")
except Exception as e:
    print(f"   ✗ Error: {e}")
    sys.exit(1)

# Test 4: Test Model (lazy import)
print("\n4. Testing Model (importing TensorFlow - this may take a moment)...")
try:
    print("   - Importing TensorFlow...")
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Dense
    from tensorflow.keras.optimizers import Adam
    print("   ✓ TensorFlow imported successfully")
    
    # Create a simple model
    model = Sequential()
    model.add(Dense(400, input_dim=32, activation='relu'))
    model.add(Dense(400, activation='relu'))
    model.add(Dense(8, activation='linear'))
    model.compile(loss='mse', optimizer=Adam(learning_rate=0.001))
    print("   ✓ Model created and compiled")
    
    # Test prediction
    test_state = np.random.randn(1, 32)
    pred = model.predict(test_state, verbose=0)
    print(f"   ✓ Model prediction working: output shape {pred.shape}")
    
except Exception as e:
    print(f"   ✗ Error: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ All tests passed!")
print("=" * 60)
print("\nNext steps:")
print("- Run: python test_baseline.py     # Test with mock SUMO")
print("- Install SUMO: brew install sumo   # For real traffic simulation")
print("- Run: python run_model.py          # Full traffic management system")
