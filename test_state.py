import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Test state management functions
try:
    from chimera_core import save_system_state, load_system_state, ArchitecturalNode
    
    # Create a test node
    node = ArchitecturalNode("Test intent")
    node.name = "test_service"
    node.artifacts = {"app.py": "print('Hello World')"}
    node.dependencies = ["flask", "requests"]
    
    # Test save
    test_state = {"nodes": [node]}
    save_system_state(test_state)
    print("✅ Save system state test passed!")
    
    # Test load
    loaded_state = load_system_state()
    print(f"✅ Load system state test passed! Loaded {len(loaded_state['nodes'])} nodes.")
    
    # Cleanup
    if os.path.exists("chimera_state.json"):
        os.remove("chimera_state.json")
        print("✅ Cleanup completed.")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()