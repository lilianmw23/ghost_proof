#!/usr/bin/env python3
"""
Test runner for GhostProof AI backend
Runs all tests with coverage reporting
"""
import subprocess
import sys
import os

def run_tests():
    """Run all tests with pytest"""
    print("🧪 Running GhostProof AI Backend Tests...")
    print("=" * 50)
    
    # Change to the backend directory (parent of tests directory)
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(backend_dir)
    
    # Install test dependencies if needed
    print("📦 Installing test dependencies...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "tests/requirements-test.txt"
        ], check=True, capture_output=True)
        print("✅ Test dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Warning: Could not install all test dependencies: {e}")
        print("Continuing with available packages...")
    
    # Run tests with coverage
    print("\n🚀 Running tests with coverage...")
    test_args = [
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "--tb=short",
        "--cov=.",
        "--cov-report=term-missing",
        "--cov-report=html:htmlcov",
        "--cov-fail-under=80",
        "--disable-warnings"
    ]
    
    try:
        result = subprocess.run(test_args, check=False)
        
        if result.returncode == 0:
            print("\n🎉 All tests passed!")
            print("📊 Coverage report generated in htmlcov/")
        else:
            print(f"\n❌ Tests failed with exit code {result.returncode}")
            
        return result.returncode
        
    except FileNotFoundError:
        print("❌ Error: pytest not found. Please install pytest first:")
        print("   pip install pytest pytest-cov")
        return 1
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return 1

def run_specific_test(test_file):
    """Run a specific test file"""
    print(f"🧪 Running specific test: {test_file}")
    
    # Change to the backend directory (parent of tests directory)
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(backend_dir)
    
    test_args = [
        sys.executable, "-m", "pytest",
        f"tests/{test_file}",
        "-v",
        "--tb=short"
    ]
    
    try:
        result = subprocess.run(test_args, check=False)
        return result.returncode
    except Exception as e:
        print(f"❌ Error running test {test_file}: {e}")
        return 1

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Run specific test file
        test_file = sys.argv[1]
        exit_code = run_specific_test(test_file)
    else:
        # Run all tests
        exit_code = run_tests()
    
    sys.exit(exit_code)
