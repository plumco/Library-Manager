#!/usr/bin/env python3
"""
Quick installation test for PDF Library Manager
Run this to verify your setup is working correctly
"""

import sys
import subprocess

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing Python imports...")
    
    tests = {
        'tkinter': 'GUI framework',
        'sqlite3': 'Database',
        'hashlib': 'Duplicate detection',
        'threading': 'Background scanning',
        'pathlib': 'File path handling',
    }
    
    failed = []
    
    for module, description in tests.items():
        try:
            __import__(module)
            print(f"  ✓ {module:15} - {description}")
        except ImportError:
            print(f"  ✗ {module:15} - {description} (MISSING)")
            failed.append(module)
    
    return failed

def test_pypdf():
    """Test pypdf installation"""
    print("\nTesting pypdf (for page count feature)...")
    try:
        import pypdf
        print(f"  ✓ pypdf installed (version: {pypdf.__version__})")
        return True
    except ImportError:
        print("  ⚠ pypdf not installed (optional - install with: pip install pypdf)")
        return False

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    print(f"\nPython version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 7:
        print("  ✓ Python version OK (3.7+)")
        return True
    else:
        print("  ✗ Python 3.7+ required!")
        return False

def main():
    print("=" * 60)
    print("PDF Library Manager - Installation Test")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Please upgrade to Python 3.7 or higher")
        return False
    
    # Test imports
    print()
    failed = test_imports()
    
    # Test pypdf
    has_pypdf = test_pypdf()
    
    print("\n" + "=" * 60)
    
    if failed:
        print("❌ SETUP INCOMPLETE")
        print(f"\nMissing modules: {', '.join(failed)}")
        if 'tkinter' in failed:
            print("\nTo install tkinter:")
            print("  Ubuntu/Debian: sudo apt-get install python3-tk")
            print("  Fedora: sudo dnf install python3-tkinter")
            print("  macOS: Usually included with Python")
            print("  Windows: Usually included with Python")
        return False
    else:
        print("✓ ALL CORE MODULES AVAILABLE")
        
        if not has_pypdf:
            print("\nOptional: Install pypdf for page count feature:")
            print("  pip install pypdf")
            print("  (or: pip install -r requirements.txt)")
        
        print("\n✓ YOU'RE READY TO RUN THE APPLICATION!")
        print("\nStart the application with:")
        print("  python pdf_library_manager.py")
        
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
