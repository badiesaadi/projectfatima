#!/usr/bin/env python3
"""
Traffic Management System - Setup & Verification Script
Checks for required dependencies and provides installation guidance.
"""

import os
import sys
import subprocess
import platform
import shutil

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7+ required (you have {}.{})".format(version.major, version.minor))
        return False
    print("✓ Python {}.{} - OK".format(version.major, version.minor))
    return True

def check_sumo():
    """Check if SUMO is installed."""
    sumo_binary = shutil.which('sumo')
    if sumo_binary:
        try:
            result = subprocess.run(['sumo', '--version'], capture_output=True, text=True, timeout=5)
            print(f"✓ SUMO found at: {sumo_binary}")
            print(f"  Version: {result.stdout.strip().split('Version')[0] if 'Version' in result.stdout else 'OK'}")
            return True
        except:
            pass
    
    print("❌ SUMO not found")
    print("\n   Installation instructions for your OS:")
    system = platform.system()
    if system == "Darwin":
        print("   macOS (Homebrew):")
        print("     brew install sumo")
    elif system == "Windows":
        print("   Windows (Chocolatey):")
        print("     choco install sumo")
        print("   Or download from: https://sumo.dlr.de/wiki/Downloads")
    else:
        print("   Linux (Ubuntu/Debian):")
        print("     sudo apt-get install sumo sumo-tools sumo-doc")
    return False

def check_python_packages():
    """Check if required Python packages are installed."""
    packages = {
        'numpy': 'NumPy',
        'tensorflow': 'TensorFlow',
        'keras': 'Keras',
        'matplotlib': 'Matplotlib',
        'traci': 'SUMO TraCI'
    }
    
    missing = []
    for package, name in packages.items():
        try:
            __import__(package)
            print(f"✓ {name} - OK")
        except ImportError:
            print(f"❌ {name} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n   Install missing packages:")
        print(f"   pip install -r requirements.txt")
        return False
    return True

def check_required_files():
    """Check if required project files exist."""
    required = {
        'Model.py': 'Neural network model',
        'SumoEnv.py': 'SUMO environment wrapper',
        'TrafficGenerator.py': 'Traffic generator',
        'tl_main.py': 'Traffic light agent',
        'utils.py': 'Utilities',
        'run_model.py': 'Main runner',
        'seed.npy': 'Random seeds',
        'Intersection/intersection.4L.net.xml': 'Network definition',
        'Intersection/ts.4L.sumocfg': 'SUMO configuration'
    }
    
    missing = []
    for filename, description in required.items():
        if os.path.exists(filename):
            print(f"✓ {filename} - OK ({description})")
        else:
            print(f"❌ {filename} - MISSING ({description})")
            missing.append(filename)
    
    return len(missing) == 0

def main():
    """Run all checks."""
    print("\n" + "="*70)
    print("TRAFFIC MANAGEMENT SYSTEM - SETUP VERIFICATION")
    print("="*70 + "\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Required Packages", check_python_packages),
        ("Required Files", check_required_files),
        ("SUMO Installation", check_sumo),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\nChecking {name}...")
        print("-" * 70)
        result = check_func()
        results.append((name, result))
        print()
    
    print("="*70)
    print("SUMMARY")
    print("="*70)
    
    all_pass = True
    for name, result in results:
        status = "✓ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
        if not result:
            all_pass = False
    
    print("="*70)
    
    if all_pass:
        print("\n✅ All checks passed! System is ready.\n")
        print("To start the traffic management system, run:")
        print("  python run_model.py baseline --episodes 5\n")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
