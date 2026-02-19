#!/usr/bin/env python3
"""Simple Insurance Claims Dashboard"""
import streamlit as st
import json
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Insurance Claims", page_icon="🚗", layout="wide")
st.title("🚗 Insurance Claims Dashboard")

# Load data
with open("data/raw/synthetic_claims.json") as f:
    claims = json.load(f)

df = pd.DataFrame(claims)

# Sidebar
page = st.sidebar.radio("Select Page", ["Dashboard", "Analyze", "Data"])

if page == "Dashboard":
    st.header("Overview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Claims", len(claims))
    with col2:
        approved = len([c for c in claims if c["claim_status"] == "approved"])
        st.metric("Approved", approved)
    with col3:
        rejected = len([c for c in claims if c["claim_status"] == "rejected"])
        st.metric("Rejected", rejected)
    
    status_counts = df["claim_status"].value_counts()
    fig = px.bar(x=status_counts.index, y=status_counts.values, 
                 title="Claims by Status")
    st.plotly_chart(fig, use_container_width=True)

elif page == "Analyze":
    st.header("Analyze Claim")
    claim_id = st.selectbox("Select Claim", [c["claim_id"] for c in claims])
    
    if claim_id:
        claim = next(c for c in claims if c["claim_id"] == claim_id)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Amount", f"£{claim['claim_amount']:,.0f}")
        with col2:
            st.metric("Previous Claims", claim['previous_claims'])
        with col3:
            st.metric("Status", claim['claim_status'].upper())
        
        st.write(claim)

else:
    st.header("Raw Data")
    st.dataframe(df)
    
    st.download_button(
        "Download CSV",
        df.to_csv(index=False),
        "claims.csv",
        "text/csv"
    )

st.markdown("---")
st.markdown("v1.0 | Insurance Claims System")