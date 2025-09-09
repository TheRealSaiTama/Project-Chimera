import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Test import
try:
    from chimera_core import ArchitecturalNode, generate_architectural_node, create_graph_visualization
    print("✅ All imports successful!")
    
    # Test class instantiation
    node = ArchitecturalNode("Test intent")
    print("✅ ArchitecturalNode instantiation successful!")
    print(f"Node name: {node.name}")
    print(f"Node intent: {node.intent}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()