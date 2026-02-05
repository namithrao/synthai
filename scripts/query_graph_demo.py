import os
import sys
from dotenv import load_dotenv

# Ensure we can import synthai
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_env_path = os.path.join(current_dir, "synthai", "backend", ".env")
load_dotenv(backend_env_path)

from synthai.hypothesis_analyzer.hypothesis_analyzer import analyze_hypothesis
from synthai.graph_querier.graph_querier import GraphQuerier

def main():
    if len(sys.argv) > 1:
        hypothesis = sys.argv[1]
    else:
        hypothesis = input("Enter your research hypothesis: ")
    
    print(f"Hypothesis: {hypothesis}")
    
    print("\n🔍 Analyzing Hypothesis...")
    pico = analyze_hypothesis(hypothesis)
    print(f"  PICO Structure: {pico}")
    
    intervention = pico.get("intervention")
    if not intervention:
        print("❌ Could not identify an intervention in the hypothesis.")
        return

    print(f"\n🌐 Querying Knowledge Graph for '{intervention}'...")
    # Load the graph built by main.py
    graph_path = "knowledge_graph.graphml" 
    
    if not os.path.exists(graph_path):
        print(f"❌ Graph file not found at {graph_path}. Please run synthai/main_processor/main.py first.")
        return
        
    querier = GraphQuerier(graph_path=graph_path)
    results = querier.query_variables(intervention)
    
    if results:
        print(f"\n✅ Found {len(results)} related variables:")
        for res in results:
            print(f"  - {res['name']} ({res['type']})")
            if res.get('statistical_metadata'):
                print(f"    📊 Stats: {res['statistical_metadata']}")
            if res.get('variable_type'):
                print(f"    📏 Type: {res['variable_type']}")
    else:
        print("⚠️ No related variables found in the graph.")

if __name__ == "__main__":
    main()

