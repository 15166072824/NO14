# -*- coding: UTF-8 -*-
import sys
import os

# Print current directory
print("Current directory:", os.getcwd())

# Try to import the module
sys.path.insert(0, 'api')
try:
    from index import list_split, getdata, handler
    print("Successfully imported index module")
    
    # Test list_split
    result = list_split([1, 2, 3, 4], 2)
    print("list_split test result:", result)
    
except Exception as e:
    print(f"Import error: {e}")
    import traceback
    traceback.print_exc()
