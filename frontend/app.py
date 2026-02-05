import streamlit as st
import os
import sys
import pandas as pd

# Ensure backend is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from synthai.backend.services.discovery.discovery_service import DiscoveryService
from synthai.backend.services.extraction.extraction_service import ExtractionService
from synthai.backend.services.discovery.pico_decomposer import PICODecomposer
from synthai.backend.services.simulation.data_simulator import DataSimulator
from synthai.backend.schemas import PICO

# --- Page Configuration ---
st.set_page_config(
    page_title="HypoAI",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Initialize Services ---
if 'discovery_service' not in st.session_state:
    st.session_state.discovery_service = DiscoveryService()

if 'decomposer' not in st.session_state:
    st.session_state.decomposer = PICODecomposer()

if 'extraction_service' not in st.session_state:
    st.session_state.extraction_service = None # Lazy load MedGemma

if 'simulator' not in st.session_state:
    st.session_state.simulator = DataSimulator(n_samples=100)

if 'discovery_results' not in st.session_state:
    st.session_state.discovery_results = []

if 'extracted_variables' not in st.session_state:
    st.session_state.extracted_variables = []

if 'synthetic_df' not in st.session_state:
    st.session_state.synthetic_df = None

if 'pico_data' not in st.session_state:
    st.session_state.pico_data = None

if 'stage' not in st.session_state:
    st.session_state.stage = "input"

# --- CSS Loading ---
def load_css():
    css_file = os.path.join(os.path.dirname(__file__), "style.css")
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# --- Main Layout ---
st.title("Hypothesis Ocean")
st.markdown("### Navigate the depths of medical literature.")

# --- Workflow Stages ---

if st.session_state.stage == "input":
    with st.container():
        st.markdown("#### Enter your Research Hypothesis")
        hypothesis = st.text_area(
            label="Hypothesis",
            placeholder="e.g., In patients with distal femur fractures, does a dual plate approach lead to faster weight bearing compared to lateral plating?",
            value="In patients with distal femur fractures, does a dual plate approach or a lateral plate approach lead to faster time to weight bearing?",
            height=150,
            label_visibility="collapsed"
        )
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("Break Down Hypothesis", use_container_width=True):
                with st.spinner("Analyzing hypothesis structure..."):
                    pico = st.session_state.decomposer.decompose(hypothesis)
                    st.session_state.pico_data = pico
                    st.session_state.stage = "refinement"
                    st.session_state.current_hypothesis = hypothesis
                st.rerun()

elif st.session_state.stage == "refinement":
    st.markdown("#### 🛠️ Refine Research Parameters (PICO)")
    st.markdown("Confirm the extracted parameters to ensure high-accuracy discovery.")
    
    with st.form("pico_refinement"):
        col1, col2 = st.columns(2)
        with col1:
            p = st.text_input("Population (P)", value=st.session_state.pico_data.population)
            i = st.text_input("Intervention (I)", value=st.session_state.pico_data.intervention)
        with col2:
            c = st.text_input("Comparison (C)", value=st.session_state.pico_data.comparison)
            o = st.text_input("Outcome (O)", value=st.session_state.pico_data.outcome)
            
        submitted = st.form_submit_button("Launch Discovery Agent", use_container_width=True)
        if submitted:
            st.session_state.pico_data = PICO(population=p, intervention=i, comparison=c, outcome=o)
            st.session_state.stage = "results"
            st.rerun()
            
    if st.button("← Back to Hypothesis"):
        st.session_state.stage = "input"
        st.rerun()

elif st.session_state.stage == "results":
    st.success(f"Discovery Agent launched for Population: **{st.session_state.pico_data.population}**")
    
    if not st.session_state.discovery_results:
        with st.spinner("Agent is searching the oceans of data..."):
            results = st.session_state.discovery_service.run_discovery(
                st.session_state.current_hypothesis, 
                limit=10, 
                pico=st.session_state.pico_data
            )
            st.session_state.discovery_results = results
    
    if st.button("← Restart New Search"):
        st.session_state.discovery_results = []
        st.session_state.extracted_variables = []
        st.session_state.synthetic_df = None
        st.session_state.stage = "input"
        st.rerun()

# --- Debug / Dev Harness Tabs ---
st.markdown("---")
st.markdown("### 🛠️ Developer Harness")

tab_discovery, tab_extraction, tab_simulation = st.tabs(["🔍 Discovery (Track 3)", "🧬 Extraction (Track 1)", "🎲 Simulation (Track 2)"])

with tab_discovery:
    st.header("Discovery Engine")
    if st.session_state.discovery_results:
        for paper, relevance, path in st.session_state.discovery_results:
            with st.expander(f"{'✅' if relevance.is_relevant else '❌'} {paper.title}"):
                st.write(f"**Authors:** {', '.join(paper.authors)}")
                st.write(f"**Journal:** {paper.journal}")
                st.write(f"**PMCID:** {paper.pmcid}")
                st.write(f"**Relevance Reason:** {relevance.reason}")
                if path:
                    st.write(f"**Local XML Path:** `{path}`")
                    if st.button(f"Run Extraction on {paper.pmcid}", key=f"extract_{paper.pmcid}"):
                        if st.session_state.extraction_service is None:
                            with st.spinner("Loading MedGemma (takes ~1 min)..."):
                                st.session_state.extraction_service = ExtractionService()
                        
                        with st.spinner(f"Extracting Table data from {paper.pmcid}..."):
                            st.session_state.extraction_service.process_paper(paper.pmcid, pico=st.session_state.pico_data)
                            st.session_state.extracted_variables = st.session_state.extraction_service.get_extracted_variables()
                        st.success(f"Extraction complete for {paper.pmcid}")
                st.write("**Abstract:**")
                st.text(paper.abstract)
    else:
        st.code("Waiting for search results...", language="text")

with tab_extraction:
    st.header("Extraction Engine")
    if st.session_state.extracted_variables:
        st.write(f"Found {len(st.session_state.extracted_variables)} valid clinical variables from tables.")
        
        # Convert to display-safe DataFrame
        display_df = pd.DataFrame(st.session_state.extracted_variables)
        # Ensure all values are strings to prevent Arrow errors
        display_df = display_df.astype(str)
        st.table(display_df)
        
        if st.button("Generate Synthetic Dataset"):
            with st.spinner("Simulating dataset based on extracted variables..."):
                df = st.session_state.simulator.generate_dataset(st.session_state.extracted_variables)
                st.session_state.synthetic_df = df
            st.success("Synthetic dataset generated successfully!")
    else:
        st.code("Waiting for clinical variables...", language="text")

with tab_simulation:
    st.header("Data Simulator")
    if st.session_state.synthetic_df is not None:
        st.write("### Preview: Synthetic Dataset")
        st.dataframe(st.session_state.synthetic_df.head(10))
        
        csv = st.session_state.synthetic_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Full CSV",
            data=csv,
            file_name='synthetic_clinical_data.csv',
            mime='text/csv',
        )
        
        st.write("### Statistical Distribution (Sample)")
        if not st.session_state.synthetic_df.empty:
            first_col = st.session_state.synthetic_df.columns[0]
            st.bar_chart(st.session_state.synthetic_df[first_col])
    else:
        st.code("Waiting for generation...", language="text")