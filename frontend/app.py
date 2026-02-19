"""
Interactive dashboard for insurance claims analysis.
Built with Streamlit for rapid UI development.
"""

import streamlit as st
import pandas as pd
import numpy as np
import requests
import json
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Insurance Claims AI",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API endpoint
API_URL = "http://127.0.0.1:8000"

# ============================================================================
# SIDEBAR NAVIGATION
# ============================================================================

st.sidebar.title("📊 Insurance Claims AI")
page = st.sidebar.radio(
    "Select Page:",
    ["Dashboard", "Analyze Claim", "Upload Document", "Batch Analysis", "Analytics"]
)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_URL}/health")
        return response.status_code == 200
    except:
        return False

def analyze_single_claim(claim_data):
    """Call API to analyze claim"""
    try:
        response = requests.post(
            f"{API_URL}/analyze/claim",
            json=claim_data
        )
        return response.json()
    except Exception as e:
        st.error(f"Error analyzing claim: {e}")
        return None

# ============================================================================
# PAGE 1: DASHBOARD
# ============================================================================

if page == "Dashboard":
    st.title("🚗 Insurance Claims AI Dashboard")
    
    # Check API status
    api_status = check_api_health()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("API Status", "🟢 Online" if api_status else "🔴 Offline")
    
    with col2:
        st.metric("Models Loaded", "✓ Ready")
    
    with col3:
        st.metric("System Status", "✓ Running")
    
    st.markdown("---")
    
    # Key Features
    st.header("Key Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("🔍 Analyze Claims")
        st.write("Submit claims for fraud detection and risk assessment")
    
    with col2:
        st.subheader("📄 Upload Documents")
        st.write("Process PDF documents and extract key information")
    
    with col3:
        st.subheader("📊 View Analytics")
        st.write("See trends and patterns in claims data")
    
    st.markdown("---")
    
    # System Overview
    st.header("System Overview")
    
    # Mock statistics (in production, get from API)
    fig = go.Figure(data=[
        go.Bar(name='Approved', x=['Claims'], y=[450]),
        go.Bar(name='Review', x=['Claims'], y=[320]),
        go.Bar(name='Denied', x=['Claims'], y=[130])
    ])
    
    fig.update_layout(
        title="Claims Distribution",
        xaxis_title="",
        yaxis_title="Count",
        barmode='stack',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PAGE 2: ANALYZE CLAIM
# ============================================================================

elif page == "Analyze Claim":
    st.title("Analyze Insurance Claim")
    
    st.markdown("""
    Enter claim details below for fraud risk assessment and decision support.
    """)
    
    # Create form
    with st.form("claim_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            claim_id = st.text_input("Claim ID", value="CLM001")
            policy_number = st.text_input("Policy Number", value="POL123")
            claim_amount = st.number_input("Claim Amount (£)", value=5000, min_value=0)
            vehicle_year = st.slider("Vehicle Year", 2000, 2024, 2020)
        
        with col2:
            previous_claims = st.number_input("Previous Claims", value=0, min_value=0)
            years_customer = st.number_input("Years as Customer", value=1, min_value=0)
            clean_record = st.checkbox("Clean Driving Record", value=True)
            injury_count = st.slider("Number Injured", 0, 5, 0)
        
        repair_cost = st.number_input("Repair Cost (£)", value=0, min_value=0)
        
        # Submit button
        submitted = st.form_submit_button("Analyze Claim")
    
    if submitted:
        # Prepare data
        claim_data = {
            "claim_id": claim_id,
            "policy_number": policy_number,
            "claim_amount": claim_amount,
            "vehicle_year": vehicle_year,
            "previous_claims": previous_claims,
            "years_as_customer": years_customer,
            "clean_driving_record": clean_record,
            "injury_count": injury_count,
            "repair_cost": repair_cost
        }
        
        # Analyze
        with st.spinner("Analyzing claim..."):
            result = analyze_single_claim(claim_data)
        
        if result:
            # Display results
            st.markdown("---")
            st.header("Analysis Results")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Decision with color coding
                decision = result.get("decision", "UNKNOWN")
                if decision == "APPROVE":
                    color = "🟢"
                elif decision == "REVIEW":
                    color = "🟡"
                else:
                    color = "🔴"
                
                st.metric("Decision", f"{color} {decision}")
            
            with col2:
                confidence = result.get("confidence", 0) * 100
                st.metric("Confidence", f"{confidence:.1f}%")
            
            with col3:
                fraud_risk = result.get("fraud_risk", "UNKNOWN")
                st.metric("Fraud Risk", fraud_risk)
            
            # Probability breakdown
            st.subheader("Decision Probabilities")
            probs = result.get("probabilities", {})
            
            fig = go.Figure(data=[
                go.Bar(
                    x=list(probs.keys()),
                    y=[v*100 for v in probs.values()],
                    marker_color=['red', 'yellow', 'green']
                )
            ])
            
            fig.update_layout(
                title="",
                xaxis_title="Decision",
                yaxis_title="Probability (%)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Reasoning
            st.subheader("Reasoning")
            st.write(result.get("reasoning", "N/A"))

# ============================================================================
# PAGE 3: UPLOAD DOCUMENT
# ============================================================================

elif page == "Upload Document":
    st.title("Upload Insurance Document")
    
    st.markdown("""
    Upload a PDF document to extract claims information and index for search.
    """)
    
    uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
    
    if uploaded_file is not None:
        st.write(f"File: **{uploaded_file.name}**")
        st.write(f"Size: {uploaded_file.size / 1024:.2f} KB")
        
        if st.button("Process Document"):
            with st.spinner("Processing PDF..."):
                try:
                    # Send to API
                    files = {"file": uploaded_file}
                    response = requests.post(
                        f"{API_URL}/upload/pdf",
                        files=files
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.success("✓ Document processed successfully!")
                        
                        # Show results
                        st.subheader("Extracted Information")
                        
                        extracted_info = result.get("claims_information", {})
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Claim ID", extracted_info.get("claim_id", "N/A"))
                        with col2:
                            st.metric("Amount", f"£{extracted_info.get('claim_amount', 0):,.0f}")
                        with col3:
                            st.metric("Date", extracted_info.get("incident_date", "N/A"))
                        
                        # Preview
                        st.subheader("Document Preview")
                        preview_text = result.get("extracted_text", "")[:500]
                        st.text(preview_text + "...")
                        
                        # Status
                        if result.get("indexed"):
                            st.info("✓ Document indexed and searchable")
                    
                    else:
                        st.error(f"Error: {response.status_code}")
                
                except Exception as e:
                    st.error(f"Error processing document: {e}")

# ============================================================================
# PAGE 4: BATCH ANALYSIS
# ============================================================================

elif page == "Batch Analysis":
    st.title("Batch Claims Analysis")
    
    st.markdown("""
    Upload a CSV file with multiple claims for batch analysis.
    """)
    
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])
    
    if uploaded_file is not None:
        # Load and display data
        df = pd.read_csv(uploaded_file)
        
        st.write(f"Loaded {len(df)} claims")
        st.dataframe(df.head())
        
        if st.button("Analyze All Claims"):
            with st.spinner(f"Analyzing {len(df)} claims..."):
                # Simulate batch processing
                results = []
                
                progress_bar = st.progress(0)
                
                for idx, row in df.iterrows():
                    # Prepare claim data
                    claim_data = {
                        "claim_id": str(row.get("claim_id", f"CLM{idx:04d}")),
                        "policy_number": str(row.get("policy_number", f"POL{idx:04d}")),
                        "claim_amount": float(row.get("claim_amount", 0)),
                        "vehicle_year": int(row.get("vehicle_year", 2020)),
                        "previous_claims": int(row.get("previous_claims", 0)),
                        "years_as_customer": int(row.get("years_as_customer", 1)),
                        "clean_driving_record": bool(row.get("clean_driving_record", True)),
                        "injury_count": int(row.get("injury_count", 0)),
                        "repair_cost": float(row.get("repair_cost", 0))
                    }
                    
                    # Analyze
                    result = analyze_single_claim(claim_data)
                    if result:
                        results.append(result)
                    
                    # Update progress
                    progress_bar.progress((idx + 1) / len(df))
                
                # Create results dataframe
                results_df = pd.DataFrame(results)
                
                st.success(f"✓ Analyzed {len(results)} claims")
                
                # Summary statistics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    approved = len(results_df[results_df["decision"] == "APPROVE"])
                    st.metric("Approved", approved)
                
                with col2:
                    review = len(results_df[results_df["decision"] == "REVIEW"])
                    st.metric("Review", review)
                
                with col3:
                    denied = len(results_df[results_df["decision"] == "DENY"])
                    st.metric("Denied", denied)
                
                # Show results table
                st.subheader("Analysis Results")
                st.dataframe(results_df)
                
                # Download results
                csv = results_df.to_csv(index=False)
                st.download_button(
                    label="Download Results",
                    data=csv,
                    file_name="batch_analysis_results.csv",
                    mime="text/csv"
                )

# ============================================================================
# PAGE 5: ANALYTICS
# ============================================================================

elif page == "Analytics":
    st.title("Claims Analytics")
    
    st.markdown("""
    Overview of claims data and trends.
    """)
    
    # Create sample data for visualization
    sample_data = {
        "Decision": ["Approve", "Review", "Deny"],
        "Count": [450, 320, 130],
        "Percentage": [54, 38, 16]
    }
    df = pd.DataFrame(sample_data)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie chart
        fig = px.pie(df, values="Count", names="Decision", title="Claims by Decision")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Bar chart
        fig = px.bar(df, x="Decision", y="Count", title="Claims Count by Decision")
        st.plotly_chart(fig, use_container_width=True)
    
    # Trends
    st.subheader("Claim Amount Distribution")
    
    amounts = np.random.normal(7500, 4000, 200)
    amounts = amounts[amounts > 0]
    
    fig = px.histogram(x=amounts, nbins=30, title="Claim Amount Distribution")
    fig.update_xaxes(title_text="Claim Amount (£)")
    fig.update_yaxes(title_text="Frequency")
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; font-size: 12px;'>
Insurance Claims AI System | Powered by FastAPI & Streamlit | v1.0
</div>
""", unsafe_allow_html=True)