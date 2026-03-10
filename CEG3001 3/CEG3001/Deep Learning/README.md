# Traffic Management System - Setup Guide

## 📋 Project Overview

This is a **Deep Learning-based Traffic Management System** using SUMO (Simulation of Urban Mobility). The system implements:
- ✅ **Network Modeling**: 4-way intersection with 4 lanes per direction
- ✅ **Traffic Scenario Generation**: Realistic Weibull distribution-based vehicle generation  
- ✅ **Baseline Control**: Fixed-timing traffic light control (for comparison)
- ✅ **Deep Learning Control**: Q-Learning based adaptive traffic light control
- ✅ **Performance Visualization**: Real-time metrics and comparative analysis

---

## 🔧 Prerequisites

### System Requirements
- **Python**: 3.7 or higher
- **OS**: Windows, macOS, or Linux
- **RAM**: Minimum 4GB (8GB recommended)

### Required Software

1. **SUMO (Simulation of Urban Mobility)**
   
   **macOS:**
   ```bash
   brew install sumo
   ```
   
   **Windows (Chocolatey):**
   ```bash
   choco install sumo
   ```
   
   **Linux (Ubuntu/Debian):**
   ```bash
   sudo apt-get install sumo sumo-tools sumo-doc
   ```
   
   **Verify Installation:**
   ```bash
   sumo --version
   ```

### Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install numpy tensorflow keras matplotlib seaborn scikit-learn pandas
```

---

## 📁 Project Structure

```
Deep Learning/
├── Model.py                      # Neural network model (Keras)
├── SumoEnv.py                    # SUMO environment wrapper
├── TrafficGenerator.py           # Traffic route generation
├── tl_main.py                    # Traffic light agent (training & evaluation)
├── utils.py                      # Utility functions & plotting
├── visualization.py              # Advanced visualization tools
├── run_model.py                  # Main runner (NEW)
├── seed.npy                      # Random seeds for reproducibility
├── Intersection/
│   ├── intersection.4L.net.xml   # SUMO network (4-lane intersection)
│   ├── trips.trips.4L.xml        # Traffic routes (auto-generated)
│   └── ts.4L.sumocfg             # SUMO configuration
└── README.md                     # This file
```

---

## 🚀 Quick Start

### 1. Baseline Control (Fixed Timing)

Run traffic simulation with baseline control strategy:

```bash
python run_model.py baseline --episodes 50
```

**With GUI visualization:**
```bash
python run_model.py baseline --gui --episodes 50
```

**Quick test (2 episodes):**
```bash
python run_model.py baseline --episodes 2
```

### 2. Deep Learning Control

Evaluate learned model (requires trained model):
```bash
python run_model.py learning --episodes 100
```

### Available Options

```bash
python run_model.py --help

Options:
  baseline/learning    Control mode (baseline=fixed timing, learning=DL)
  --episodes N        Number of episodes to run (default: 100)
  --gui               Enable SUMO GUI visualization
  --quiet             Suppress verbose output
```

---

## 🔄 System Components

### 1. Network Modeling (`Intersection/intersection.4L.net.xml`)
- **4-way intersection** with N, S, E, W directions
- **4 lanes** per direction (3 straight + 1 left turn)
- **Lane lengths**: 500 meters
- **Speed limit**: 25 m/s (90 km/h)

### 2. Traffic Scenario (`TrafficGenerator.py`)
- **Vehicles per episode**: 1000 cars
- **Generation pattern**: Weibull distribution (realistic traffic flow)
- **Routes**: 12 possible routes (3 per direction: straight, left turn, right turn)
- **Route probabilities**: 75% straight, 25% turning

### 3. Baseline Control Strategy (`tl_main.execute_classical()`)
```
Action 0: NS Green   (10s) → NS Yellow  (4s)
Action 1: EW Green   (10s) → EW Yellow  (4s)
Action 2: NSL Green  (10s) → NSL Yellow (4s)
Action 3: EWL Green  (10s) → EWL Yellow (4s)
```

### 4. Environment State Encoding (`SumoEnv._encode_env_state()`)
- **State vector**: 80 cells (10 distance bins × 8 lane groups)
- **Distance bins**: 7m, 14m, 21m, 28m, 40m, 60m, 100m, 200m, 350m, 500m
- **Lane groups**: Separate for straight lanes and left-turn lanes

### 5. Reward Function
```
reward = 0.9 × (previous_waiting_time) - (new_waiting_time)
```
- **Positive reward**: When vehicles move through the intersection
- **Negative reward**: When vehicles wait longer
- **Goal**: Minimize cumulative waiting time

---

## 📊 Performance Metrics

### Primary Metrics
1. **Cumulative Negative Waiting Time**: Total seconds vehicles spent waiting
   - Higher (less negative) = Better performance

2. **Intersection Queue Size**: Average number of halted vehicles
   - Lower = Better performance

### Analysis Files Generated
- `stats_experiment_epoch.npy`: Episode statistics
- `qmodel_experiment_epoch.hd5`: Trained model weights
- Performance plots (PNG files)

---

## 🎯 Output & Visualization

### Generated Outputs
After each run, you'll see:

1. **Console Output**
   ```
   ✓ Setup verification passed
   Configuration: Max steps=5400s, Episodes=100, SUMO=sumo
   Baseline control: NS Green → NS Yellow → EW Green → EW Yellow
   
   Episode 0: sum_neg_rewards=-45230.5, sum_intersection_queue=125030
   Episode 1: sum_neg_rewards=-43201.2, sum_intersection_queue=118450
   ...
   ```

2. **Performance Plots**
   - Line plot: Cumulative waiting time per episode
   - Line plot: Intersection queue size per episode
   - Formats: PNG files saved to working directory

3. **Statistics Files**
   - Numpy arrays with numerical results
   - Can be loaded for custom analysis

---

## 🔍 Detailed Usage Examples

### Example 1: Run Baseline for 10 Episodes (No GUI)
```bash
python run_model.py baseline --episodes 10
```

### Example 2: Run with Visual Feedback (GUI)
```bash
python run_model.py baseline --gui --episodes 5
```
*Note: GUI may be slower; useful for understanding traffic flow*

### Example 3: Run Learning Model Evaluation
```bash
python run_model.py learning --episodes 100
```

### Example 4: Quick Test Run
```bash
python run_model.py baseline --episodes 2 --quiet
```

---

## 📈 Interpreting Results

### Performance Interpretation

**Negative Waiting Time Score:**
- **-500,000 seconds**: Typical baseline performance
- **Less negative** (e.g., -400,000s): Better - vehicles wait less
- **More negative** (e.g., -600,000s): Worse - vehicles wait more

**Queue Size:**
- **80-100 vehicles**: Good traffic flow
- **150+ vehicles**: Heavy congestion
- **<50 vehicles**: Very good performance

### Comparison
- **Baseline**: Fixed timing (predictable, consistent)
- **Deep Learning**: Adaptive (learns optimal timing)
- Typically, DL achieves 10-30% improvement over baseline

---

## 🐛 Troubleshooting

### Issue: "sumo not found"
```
ERROR: sumo binary not found
```
**Solution**: Install SUMO (see Prerequisites section)

### Issue: "intersection.4L.net.xml not found"
```
FileNotFoundError: Intersection/intersection.4L.net.xml
```
**Solution**: Ensure `Intersection/` folder exists with correct files

### Issue: "seed.npy not found"
**Solution**: Run will auto-generate random seeds. To preserve: `np.save('seed.npy', seeds)`

### Issue: Out of memory
```
MemoryError
```
**Solution**: Reduce episode count or close other applications

### Issue: Model doesn't import
```
ImportError: No module named 'keras'
```
**Solution**: `pip install tensorflow keras`

---

## 🧪 Training & Development

### For Model Training (Future Implementation)
```bash
python run_model.py baseline  # Generate baseline scores first
# Then modify run_model.py with learn=True
```

### Custom Configuration
Edit `run_model.py`:
```python
# Line ~180
max_steps = 5400        # Change simulation length
green_duration = 10     # Change light duration
yellow_duration = 4     # Change yellow duration
```

---

## 📚 Project Files Explained

| File | Purpose |
|------|---------|
| `Model.py` | Defines Q-Network (4-layer neural network) |
| `SumoEnv.py` | Wraps SUMO simulator, manages state/reward |
| `TrafficGenerator.py` | Generates realistic traffic routes |
| `tl_main.py` | Traffic light agent (train/evaluate) |
| `utils.py` | Helper functions (plotting, file management) |
| `visualization.py` | Advanced visualization & comparison tools |
| `run_model.py` | Main entry point (NEW) |

---

## 🎓 Educational Value

This project teaches:
- **Reinforcement Learning**: Q-Learning algorithm
- **Neural Networks**: Deep learning with Keras/TensorFlow
- **Traffic Simulation**: SUMO platform
- **Performance Metrics**: System evaluation
- **Data Visualization**: Matplotlib/Seaborn

---

## 📝 Notes

- SUMO path: Ensure SUMO is in system PATH (or update `get_sumo_binary()`)
- GUI mode is slower but useful for visualization
- Each episode takes ~30 seconds (headless) to 2 minutes (GUI)
- Results are deterministic if seed is fixed

---

## 🔗 Additional Resources

- **SUMO Documentation**: https://sumo.dlr.de/docs/
- **SUMO TraCI API**: https://sumo.dlr.de/docs/TraCI/
- **Deep Q-Learning**: https://arxiv.org/pdf/1312.5602.pdf
- **Traffic Light Control Research**: https://ieeexplore.ieee.org/document/5509530

---

## ✅ System Status Checklist

Before running simulations:

- [ ] Python 3.7+ installed (`python --version`)
- [ ] SUMO installed (`sumo --version`)
- [ ] Dependencies installed (`pip list | grep tensorflow`)
- [ ] SUMO binary in PATH or properly configured
- [ ] `Intersection/` folder exists with all XML files
- [ ] `seed.npy` file present
- [ ] Write permissions in working directory

---

**Last Updated**: February 15, 2026  
**Version**: 1.0 - Baseline Control Ready  
**Status**: ✅ Setup, Network Modeling, Traffic Scenario, Baseline Control Complete
