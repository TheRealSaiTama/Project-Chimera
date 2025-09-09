# chimera_core.py
import os
import ast
import json
import networkx as nx
import matplotlib.pyplot as plt
from openai import OpenAI
import requests

STATE_FILE = "chimera_state.json"

# User-specified high-performance roster for Groq (Sept 2025)
TRUSTED_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3-32b",
    "moonshotai/kimi-k2-instruct-0905",
    "openai/gpt-oss-20b",
]

class ModelSelector:
    def __init__(self):
        self.models = []
        self.fetch_models()

    def fetch_models(self):
        """Fetches and filters for a curated list of trusted models."""
        try:
            print("📡 Contacting OpenRouter for available models...")
            response = requests.get("https://openrouter.ai/api/v1/models")
            response.raise_for_status()
            all_models_data = response.json().get('data', [])
            
            # Create a dictionary for quick lookups
            all_models_dict = {model['id']: model for model in all_models_data}

            # Filter for our trusted models that are currently available
            self.models = [
                all_models_dict[model_id] 
                for model_id in TRUSTED_MODELS 
                if model_id in all_models_dict
            ]
            
            print(f"✅ Found {len(self.models)} trusted, high-compatibility models.")
        except Exception as e:
            print(f"❌ Could not fetch models from OpenRouter: {e}")
            self.models = [] # Ensure models list is empty on failure

    def select_model_interactively(self) -> str | None:
        """Presents a menu for the user to select a model."""
        if not self.models:
            print("⚠️  No models available for selection. Using fallback.")
            # Provide a reliable default if the API fails
            return "google/gemma-7b-it" 
        
        print("\nPlease select a model for this session:")
        for i, model in enumerate(self.models):
            # Limit the list to the top 15 for readability
            if i >= 15:
                print(f"  ...and {len(self.models) - 15} more.")
                break
            print(f"  [{i+1}] {model['id']}")
        
        while True:
            try:
                choice_str = input(f"> Choice (1-{min(15, len(self.models))}): ")
                if not choice_str: # Default to first choice on empty input
                    choice = 0
                else:
                    choice = int(choice_str) - 1
                
                if 0 <= choice < len(self.models):
                    selected_model = self.models[choice]['id']
                    print(f"👍 Model selected: {selected_model}")
                    return selected_model
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Invalid input. Please enter a number.")

def save_system_state(state: dict):
    """Saves the current system state to a file."""
    # Convert node objects to dictionaries for JSON serialization
    serializable_nodes = []
    for node in state["nodes"]:
        # Create a copy of the node's __dict__ and handle non-serializable objects
        node_dict = node.__dict__.copy()
        # Convert networkx graph to a serializable format
        if 'graph' in node_dict and hasattr(node_dict['graph'], 'nodes') and hasattr(node_dict['graph'], 'edges'):
            node_dict['graph'] = {
                'nodes': list(node_dict['graph'].nodes(data=True)),
                'edges': list(node_dict['graph'].edges(data=True))
            }
        serializable_nodes.append(node_dict)
    
    with open(STATE_FILE, 'w') as f:
        json.dump({"nodes": serializable_nodes}, f, indent=2)
    print("🧠 System state saved.")

def load_system_state() -> dict:
    """Loads the system state from a file if it exists."""
    if not os.path.exists(STATE_FILE):
        return {"nodes": []}  # Return a fresh state
    
    try:
        with open(STATE_FILE, 'r') as f:
            state_data = json.load(f)
            # Convert dictionaries back into ArchitecturalNode objects
            nodes = []
            for node_data in state_data["nodes"]:
                node = ArchitecturalNode(node_data['intent'])
                # Handle the graph reconstruction
                if 'graph' in node_data:
                    graph_data = node_data.pop('graph')
                    node.__dict__.update(node_data)
                    # Reconstruct the networkx graph
                    if isinstance(graph_data, dict) and 'nodes' in graph_data and 'edges' in graph_data:
                        node.graph = nx.DiGraph()
                        node.graph.add_nodes_from(graph_data['nodes'])
                        node.graph.add_edges_from(graph_data['edges'])
                else:
                    node.__dict__.update(node_data)
                nodes.append(node)
            print("🧠 System state loaded from file.")
            return {"nodes": nodes}
    except Exception as e:
        print(f"⚠️  Could not load state file: {e}. Starting with fresh state.")
        return {"nodes": []}

class ArchitecturalNode:
    def __init__(self, intent: str):
        self.intent = intent
        self.name: str = "untitled_service"
        self.artifacts: dict[str, str] = {} # e.g., {"app.py": "code...", "Dockerfile": "..."}
        self.dependencies: list[str] = []
        self.graph = nx.DiGraph()
        self.sentinel_report: str = "No analysis performed."

def planner_agent(intent: str, model_name: str) -> dict | None:
    """
    Takes a high-level user intent and breaks it down into a structured JSON plan.
    """
    print("🧠 Planner agent engaged. Formulating strategy...")
    
    planner_prompt = f"""
    You are a master AI architect. Your job is to decompose a complex user request into a series of simple, atomic actions.
    The available actions are: "CREATE_NODE", "MODIFY_NODE", "GENERATE_SYSTEM_FILE".
    User Intent: "{intent}"

    Analyze the intent and respond with ONLY a JSON object containing a single key "steps". "steps" should be a list of action objects.
    - For CREATE_NODE, provide a detailed "intent" for the new service.
    - For MODIFY_NODE, provide the "target_node" name and the "intent" for the modification.
    - For GENERATE_SYSTEM_FILE, provide the "file_type" (e.g., "docker-compose.yml") and a "context" list of the services involved.
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": planner_prompt}],
            response_format={"type": "json_object"},
            temperature=0.0,
        )
        plan = json.loads(response.choices[0].message.content)
        print("✅ Strategic plan formulated.")
        return plan
    except Exception as e:
        print(f"❌ Error during strategic planning: {e}")
        return None

def refactorer_agent(target_node_name: str, intent: str, system_state: dict, model_name: str):
    """
    Modifies an existing node's source code based on a given intent.
    """
    print(f"✍️  Refactorer agent engaged. Modifying '{target_node_name}'...")
    
    # Find the target node in our system state to get its path
    # (For now, we assume the directory name is the node name)
    target_dir = target_node_name
    
    try:
        # --- Refactor the main application file ---
        # Try app.py first (Flask), fallback to main.py (FastAPI)
        app_file_path = os.path.join(target_dir, 'app.py')
        if not os.path.exists(app_file_path):
            app_file_path = os.path.join(target_dir, 'main.py')
        
        with open(app_file_path, 'r') as f:
            original_code = f.read()

        refactor_prompt = f"""
        You are a senior software engineer performing a code refactoring.
        Your task is to modify the following Python code based on a specific requirement.
        You must return the COMPLETE, updated code for the file. Do not use markdown.

        ORIGINAL CODE:
        ```python
        {original_code}
        ```

        MODIFICATION INTENT:
        "{intent}"

        SYSTEM CONTEXT: The system also contains these services: {list(node.name for node in system_state['nodes'])}.
        The service to call is named 'notifier' and runs on a different port. Use service discovery name 'http://notifier:8000' for API calls.
        """
        
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": refactor_prompt}],
            temperature=0.0,
        )
        
        new_code = response.choices[0].message.content.strip()
        with open(app_file_path, 'w') as f:
            f.write(new_code)
        
        print(f"✅ Successfully refactored '{app_file_path}'")

        # --- Update requirements.txt ---
        req_file_path = os.path.join(target_dir, 'requirements.txt')
        # This simple agent just ensures 'requests' is present
        if "requests" in intent.lower():
            with open(req_file_path, 'r+') as f:
                content = f.read()
                if 'requests' not in content:
                    f.write('\nrequests')
            print(f"✅ Updated '{req_file_path}' with necessary dependencies.")

        return True

    except Exception as e:
        print(f"❌ Error during refactoring of '{target_node_name}': {e}")
        return False

def system_weaver_agent(file_type: str, system_state: dict, model_name: str) -> str | None:
    """
    Generates system-level files like docker-compose.yml based on the overall system state.
    """
    print(f" weaver engaged. Generating '{file_type}'...")
    
    service_names = [node.name for node in system_state["nodes"]]
    if not service_names:
        print("⚠️ No services in state to orchestrate.")
        return None

    weaver_prompt = f"""
    You are a DevOps expert specializing in container orchestration.
    Your task is to generate a complete and valid '{file_type}' file to run the following microservices together: {service_names}.

    - The services are located in directories named after themselves.
    - Assume standard ports (e.g., 5000 for Flask, 8000 for FastAPI).
    - Ensure the services are on the same network so they can communicate using their service names as hostnames (e.g., 'http://email_validator_service:5000').
    - Return ONLY the raw YAML content for the file. Do not include any explanations or markdown.
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name, # Now uses the dynamically selected model
            messages=[{"role": "user", "content": weaver_prompt}],
            temperature=0.0,
        )
        
        generated_yaml = response.choices[0].message.content.strip()
        if generated_yaml.startswith("```") and generated_yaml.endswith("```"):
            generated_yaml = "\n".join(generated_yaml.split('\n')[1:-1])
            
        print(f"✅ Successfully generated content for '{file_type}'")
        return generated_yaml

    except Exception as e:
        print(f"❌ Error during system file generation: {e}")
        return None



# Re-pointed to the high-speed Groq API
client = OpenAI(
  base_url="https://api.groq.com/openai/v1",
  api_key=os.getenv("GROQ_API_KEY"),
)

def generate_architectural_node(intent: str, model_name: str) -> ArchitecturalNode | None:
    """
    Orchestrates the creation of a complete ArchitecturalNode from a high-level intent.
    """
    node = ArchitecturalNode(intent)
    print(f"🏛️  Interpreting architectural intent...")

    # STAGE 1: THE ARCHITECT
    architect_prompt = f"""
    You are a principal software architect. Based on the user's intent, define the structure for a new microservice.
    Intent: "{intent}"
    
    Respond with ONLY a JSON object with three keys:
    1. "service_name": A short, filesystem-friendly name for the service (e.g., "email_validator").
    2. "artifacts": A list of strings for the necessary file names.
    3. "dependencies": A list of strings for the main Python libraries needed (e.g., ["flask", "pytest", "requests"])
    """
    
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": architect_prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
        )
        plan = json.loads(response.choices[0].message.content)
        node.name = plan.get("service_name", "untitled_service")
        artifacts_to_generate = plan.get("artifacts", [])
        
        # --- ADD THIS LINE ---
        node.dependencies = plan.get("dependencies", []) 
        # --- END ADDITION ---

        print(f"✅ Plan received for service: '{node.name}' with artifacts: {artifacts_to_generate} and dependencies: {node.dependencies}")
    except Exception as e:
        print(f"❌ Error during architectural planning: {e}")
        return None

    # STAGE 2: THE CODER (LOOP)
    # Generate code for each planned artifact.
    for artifact_name in artifacts_to_generate:
        print(f"✍️  Generating artifact: {artifact_name}...")
        coder_prompt = f"""
        You are an expert programmer. Your task is to generate the code for the file named '{artifact_name}'.
        This file is part of a microservice named '{node.name}' with the overall intent: "{intent}".
        
        Generate ONLY the raw code for '{artifact_name}'. Do not include any explanations or markdown.
        """
        code_response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": coder_prompt}],
            temperature=0.1,
        )
        generated_code = code_response.choices[0].message.content.strip()
        # A simple cleanup to remove markdown code blocks if the LLM adds them
        if generated_code.startswith("```") and generated_code.endswith("```"):
            generated_code = "\n".join(generated_code.split('\n')[1:-1])
        
        node.artifacts[artifact_name] = generated_code

    # STAGE 3: THE SENTINEL (STUB)
    # This is where future analysis will go. For now, it's a placeholder.
    print("🛡️  Sentinel analysis stub...")
    node.sentinel_report = "Analysis pending. All systems nominal."
    
    return node

def create_graph_visualization(node: ArchitecturalNode):
    """
    Creates a graph visualization of the architectural node using matplotlib.
    """
    # Add the service as a node
    node.graph.add_node(node.name, type="service")
    
    # Add dependencies as nodes and edges
    for dep in node.dependencies:
        node.graph.add_node(dep, type="dependency")
        node.graph.add_edge(node.name, dep)
    
    # Create a visual representation
    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(node.graph)
    
    # Draw nodes with different colors based on type
    service_nodes = [n for n, attr in node.graph.nodes(data=True) if attr.get('type') == 'service']
    dependency_nodes = [n for n, attr in node.graph.nodes(data=True) if attr.get('type') == 'dependency']
    
    nx.draw_networkx_nodes(node.graph, pos, nodelist=service_nodes, node_color='lightblue', node_size=3000)
    nx.draw_networkx_nodes(node.graph, pos, nodelist=dependency_nodes, node_color='lightgreen', node_size=2000)
    
    # Draw edges and labels
    nx.draw_networkx_edges(node.graph, pos, width=2, alpha=0.5, edge_color='gray')
    nx.draw_networkx_labels(node.graph, pos, font_size=12, font_family='sans-serif')
    
    plt.title(f"Architecture Diagram for {node.name}")
    plt.axis('off')
    
    # Save the visualization
    filename = f"{node.name}_architecture.png"
    plt.savefig(filename)
    plt.close()
    
    print(f"✅ Architecture diagram saved as '{filename}'")

# NEW CLI / CONDUCTOR (v5.0 - Final)
# NEW CLI / CONDUCTOR (v5.2 - Final, Corrected)
if __name__ == "__main__":
    system_state = load_system_state()

    selector = ModelSelector()
    selected_model_name = selector.select_model_interactively()
    if not selected_model_name:
        print("❌ Aborting. No model was selected.")
        exit()

    intent = input("> Describe the desired system state: ")
    build_plan = planner_agent(intent, model_name=selected_model_name)

    if not build_plan or "steps" not in build_plan:
        print("❌ Mission aborted. Could not formulate a valid plan.")
    else:
        last_created_node_name = None
        for i, step in enumerate(build_plan["steps"]):
            print(f"\nExecuting Step {i+1}/{len(build_plan['steps'])}: {step['action']}...")
            
            action = step.get("action")
            step_intent = step.get("intent")

            if action == "CREATE_NODE":
                generated_node = generate_architectural_node(step_intent, model_name=selected_model_name)
                if generated_node:
                    system_state["nodes"].append(generated_node)
                    last_created_node_name = generated_node.name
                    
                    # --- RESTORED FILE WRITING LOGIC ---
                    print(f"✍️  Writing artifacts for '{generated_node.name}' to disk...")
                    for file_path, code in generated_node.artifacts.items():
                        # Use the node's name as the base directory
                        full_path = os.path.join(generated_node.name, file_path)
                        directory = os.path.dirname(full_path)
                        
                        if directory:
                            os.makedirs(directory, exist_ok=True)
                        
                        with open(full_path, 'w') as f:
                            f.write(code)
                    # --- END RESTORED LOGIC ---
                            
                    print(f"✅ Node '{generated_node.name}' created.")
            
            elif action == "MODIFY_NODE":
                planned_target = step.get("target_node")
                final_target = None
                
                if planned_target and any(node.name == planned_target for node in system_state["nodes"]):
                    final_target = planned_target
                elif last_created_node_name and any(node.name == last_created_node_name for node in system_state["nodes"]):
                    print(f"⚠️  Planner specified an invalid target '{planned_target}'. Self-correcting to '{last_created_node_name}'.")
                    final_target = last_created_node_name
                
                if final_target:
                    refactorer_agent(final_target, step_intent, system_state, model_name=selected_model_name)
                else:
                    print(f"❌ Refactor failed: No valid target found in plan or recent actions.")
            
            elif action == "GENERATE_SYSTEM_FILE":
                file_type = step.get("file_type")
                if file_type == "docker-compose.yml":
                    file_content = system_weaver_agent(file_type, system_state, model_name=selected_model_name)
                    if file_content:
                        with open("docker-compose.yml", 'w') as f:
                            f.write(file_content)
                        print(f"✅ System file '{file_type}' written to disk.")

        save_system_state(system_state)
        print("\n✅ Build plan execution complete.")
