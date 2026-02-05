import streamlit as st
import plotly.express as px
import pandas as pd

def app():
    st.header("3. Analytics Dashboard")
    
    if "synthetic_data" not in st.session_state or st.session_state.synthetic_data is None:
        st.info("⚠️ Please generate a synthetic dataset in the 'Simulation' tab first.")
        return

    df = st.session_state.synthetic_data
    
    # Identify types
    numeric_cols = df.select_dtypes(include=['float', 'int']).columns.tolist()
    categorical_cols = df.select_dtypes(exclude=['float', 'int']).columns.tolist()

    tab1, tab2 = st.tabs(["Distributions", "Correlations"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Numeric Variables")
            if numeric_cols:
                var_num = st.selectbox("Select Variable", numeric_cols)
                fig = px.histogram(df, x=var_num, nbins=20, title=f"{var_num} Distribution")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.write("No numeric variables.")

        with col2:
            st.markdown("#### Categorical Variables")
            if categorical_cols:
                var_cat = st.selectbox("Select Category", categorical_cols)
                fig = px.bar(df[var_cat].value_counts().reset_index(), 
                             x='index', y=var_cat, 
                             labels={'index': var_cat, var_cat: 'Count'},
                             title=f"{var_cat} Counts")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.write("No categorical variables.")

    with tab2:
        st.markdown("#### Correlation Matrix")
        if len(numeric_cols) > 1:
            corr = df[numeric_cols].corr()
            fig_corr = px.imshow(corr, text_auto=True, aspect="auto", color_continuous_scale="RdBu_r")
            st.plotly_chart(fig_corr, use_container_width=True)
        else:
            st.info("Need at least 2 numeric variables to show correlations.")
