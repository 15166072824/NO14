# -*- coding: UTF-8 -*-
import sys
import os

# Add the project directory to the path
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)
sys.path.insert(0, os.path.join(project_dir, 'api'))

# Import and run the tests
try:
    import test_index
    print("Successfully imported test module")
    
    # Run the tests
    success = test_index.run_all_tests()
    sys.exit(0 if success else 1)
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
