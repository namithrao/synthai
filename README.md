# SynthAI: AI-Powered Research Assistant

SynthAI is an interactive tool that accelerates medical research by automating hypothesis validation, literature discovery, data extraction, and synthetic dataset generation.

## Features

-   **Hypothesis Ocean:** An immersive UI for refining research questions using PICO (Population, Intervention, Comparison, Outcome).
-   **Agentic Discovery:** Automatically searches PubMed and PMC for full-text papers relevant to your PICO parameters.
-   **Intelligent Extraction:** Uses LLMs (Claude 3.5 Haiku) and multimodal models (MedGemma) to extract clinical variables from tables and figures.
-   **Data Simulation:** Generates statistically valid synthetic datasets based on extracted metadata.

## Setup

1.  **Install Dependencies:**
    ```bash
    pip install -r backend/requirements.txt
    ```

2.  **Environment Variables:**
    Create a `backend/.env` file with your API keys:
    ```env
    ANTHROPIC_API_KEY=your_key_here
    GEMINI_API_KEY=your_key_here
    UMLS_API_KEY=your_key_here
    ```

3.  **Run the App:**
    ```bash
    streamlit run frontend/app.py
    ```

## Architecture

-   **Frontend:** Streamlit
-   **Backend:** Python Services
    -   `discovery`: Search & PICO decomposition
    -   `extraction`: XML/PDF parsing & Variable validation
    -   `simulation`: Statistical data generation
    -   `graph`: Knowledge graph management