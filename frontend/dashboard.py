
import streamlit as st
import sys
import os
import json
import networkx as nx
import pandas as pd
from pathlib import Path
from PIL import Image

# Add project root to path
current_file = Path(__file__).resolve()
project_root = current_file.parents[2] 
if str(project_root) not in sys.path:
    sys.path.append(str(project_root))

from synthai.backend.app.services.extraction.visual_extractor import extract_assets
from synthai.backend.app.services.extraction.medgemma_extractor import MedGemmaExtractor

# Page Config
st.set_page_config(page_title="HypoAI Research Companion", layout="wide", page_icon="🧬")

# Paths
PAPERS_DIR = project_root / "papers"
ASSETS_DIR = project_root / "temp_batches/assets"
GRAPH_PATH = project_root / "knowledge_graph.graphml"

ASSETS_DIR.mkdir(parents=True, exist_ok=True)
PAPERS_DIR.mkdir(parents=True, exist_ok=True)

def load_graph_data():
    if not GRAPH_PATH.exists():
        return pd.DataFrame(), None
    
    try:
        g = nx.read_graphml(str(GRAPH_PATH))
        rows = []
        for node, data in g.nodes(data=True):
            evidence_str = data.get('evidence', '[]')
            try:
                evidence_list = json.loads(evidence_str)
                if not evidence_list:
                    rows.append({
                        "Variable": node,
                        "Value": "N/A", 
                        "Cohort": "N/A",
                        "Source": "N/A",
                        "Attributes": ""
                    })
                else:
                    for ev in evidence_list:
                        rows.append({
                            "Variable": node,
                            "Original Name": ev.get('original_name'),
                            "Value": ev.get('value'),
                            "Unit": ev.get('unit') or "",
                            "Cohort": ev.get('cohort'),
                            "Source": ev.get('source_paper'),
                            "Attributes": str(ev.get('attributes', {}))
                        })
            except:
                pass
        return pd.DataFrame(rows), g
    except Exception as e:
        st.error(f"Error reading graph: {e}")
        return pd.DataFrame(), None

def main():
    st.title("🧬 HypoAI: Research Companion")
    st.markdown("Accelerate your research from hypothesis to synthetic data.")

    # Sidebar
    st.sidebar.header("Workspace")
    # Added unique key to prevent ID conflicts
    uploaded_files = st.sidebar.file_uploader("Upload Papers (PDF)", type="pdf", accept_multiple_files=True, key="paper_uploader_sidebar")
    if uploaded_files:
        for uf in uploaded_files:
            with open(PAPERS_DIR / uf.name, "wb") as f:
                f.write(uf.getbuffer())
        st.sidebar.success(f"Uploaded {len(uploaded_files)} papers.")

    # Tabs
    tab1, tab2, tab3 = st.tabs(["1. Extraction & Variables", "2. Knowledge Graph", "3. Data Simulation"])

    # --- Tab 1: Extraction & Variables ---
    with tab1:
        col1, col2 = st.columns([1, 3])
        
        with col1:
            st.subheader(" Actions")
            if st.button("🚀 Process Papers", type="primary"):
                with st.spinner("Running Extraction Pipeline... (This may take a minute)"):
                    # Execute the backend script
                    import subprocess
                    result = subprocess.run(["python", "run_extraction_pipeline.py"], capture_output=True, text=True)
                    if result.returncode == 0:
                        st.success("Processing Complete!")
                    else:
                        st.error("Pipeline Failed")
                        st.code(result.stderr)
            
            if st.button("Reload Data"):
                st.rerun()

        with col2:
            st.subheader("Extracted Variables")
            df_vars, _ = load_graph_data()
            
            if not df_vars.empty:
                st.markdown(f"**Found {len(df_vars)} data points across {df_vars['Source'].nunique()} papers.**")
                
                # Filters
                paper_filter = st.multiselect("Filter by Source Paper", df_vars['Source'].unique())
                if paper_filter:
                    df_vars = df_vars[df_vars['Source'].isin(paper_filter)]
                
                st.dataframe(
                    df_vars[["Variable", "Value", "Unit", "Cohort", "Source", "Attributes"]],
                    use_container_width=True,
                    height=500
                )
            else:
                st.info("No variables found yet. Upload papers and click 'Process Papers'.")

    # --- Tab 2: Knowledge Graph ---
    with tab2:
        st.header("Knowledge Graph Visualization")
        _, g = load_graph_data()
        
        if g:
            # Simple PyVis or Streamlit Graph logic could go here.
            # For MVP, we can render statistics or a static view.
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Total Variables", len(g.nodes))
            with col_b:
                st.metric("Relationships", len(g.edges))
            
            # Placeholder for interactive graph
            st.caption("Interactive Graph view coming in next update.")
            
            # Simple list view of connections
            if len(g.edges) > 0:
                st.write("### Discovered Relationships")
                edge_data = [{"Source": u, "Target": v, "Type": d.get('type', 'associated')} for u, v, d in g.edges(data=True)]
                st.dataframe(edge_data)
        else:
            st.warning("Graph not built yet.")

    # --- Tab 3: Simulation ---
    with tab3:
        st.header("Synthetic Data Engine")
        st.info("Coming up in Track 2...")

if __name__ == "__main__":
    main()
