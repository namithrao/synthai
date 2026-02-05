import streamlit as st
import pandas as pd
from pathlib import Path
from backend.app.services.simulation.bridge_service import BridgeService
from backend.app.services.simulation.data_simulator import DataSimulator

GRAPH_PATH = Path("knowledge_graph.graphml")

def app():
    st.header("2. Simulation Studio")
    st.markdown("Generate synthetic clinical trial data based on the extracted parameters.")

    if "simulation_config" not in st.session_state:
        st.session_state.simulation_config = None
    if "synthetic_data" not in st.session_state:
        st.session_state.synthetic_data = None

    # --- STEP 1: CONFIGURATION ---
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("1. Setup")
        n_samples = st.number_input("Patient Count (N)", value=100, step=50)
        
        if st.button("🔄 Load Variables from Graph", type="primary"):
            if not GRAPH_PATH.exists():
                st.error("Graph not found.")
            else:
                try:
                    bridge = BridgeService(GRAPH_PATH)
                    config = bridge.convert_to_config(n_samples=n_samples)
                    st.session_state.simulation_config = config
                    st.success("Parameters Loaded")
                except Exception as e:
                    st.error(f"Error: {e}")

    with col2:
        st.subheader("2. Variable Review")
        if st.session_state.simulation_config:
            # Display Variables nicely
            vars_data = []
            for v in st.session_state.simulation_config.variables:
                vars_data.append({
                    "Name": v.name,
                    "Distribution": v.distribution_type.value,
                    "Parameters": str(v.params)
                })
            st.dataframe(pd.DataFrame(vars_data), hide_index=True, use_container_width=True)
        else:
            st.info("Load parameters to view the simulation schema.")

    # --- STEP 3: GENERATION ---
    st.divider()
    if st.session_state.simulation_config:
        col_gen1, col_gen2 = st.columns([1, 2])
        with col_gen1:
            if st.button("🚀 Run Simulation", type="primary", use_container_width=True):
                try:
                    # Update N if changed
                    st.session_state.simulation_config.n_samples = n_samples
                    sim = DataSimulator(st.session_state.simulation_config)
                    df = sim.generate()
                    st.session_state.synthetic_data = df
                except Exception as e:
                    st.error(f"Simulation failed: {e}")

    # --- STEP 4: PREVIEW ---
    if st.session_state.synthetic_data is not None:
        st.subheader("3. Synthetic Cohort Preview")
        
        # Metrics
        df = st.session_state.synthetic_data
        m1, m2, m3 = st.columns(3)
        m1.metric("Patients Generated", len(df))
        m2.metric("Variables", len(df.columns))
        
        # Table
        # Force string conversion to prevent Arrow mixed-type crash
        display_df = df.head(50).astype(str)
        st.dataframe(display_df, use_container_width=True)
        
        # Download
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "Download Full Dataset (.csv)",
            csv,
            "synthetic_patients.csv",
            "text/csv",
            key='download-csv'
        )
