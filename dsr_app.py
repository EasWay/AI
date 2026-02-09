import streamlit as st
import pandas as pd
from datetime import date

# --- CONFIGURATION & TARGETS ---
[span_1](start_span)SALES_TARGET_MONTHLY = 12  # Schedule 3[span_1](end_span)
[span_2](start_span)MAX_PCR_RISK = 10          # Maximum 10% customers at risk[span_2](end_span)

st.set_page_config(page_title="DSR Companion", page_icon="📱")

st.title("📱 M-KOPA DSR Companion")
st.write(f"**Date:** {date.today().strftime('%B %d, %Y')}")

# --- SIDEBAR: MONTHLY PROGRESS ---
st.sidebar.header("📊 Performance Tracker")
current_sales = st.sidebar.number_input("Sales this Month", min_value=0, step=1)
progress = min(current_sales / SALES_TARGET_MONTHLY, 1.0)
st.sidebar.progress(progress)
st.sidebar.write(f"Target: {current_sales}/{SALES_TARGET_MONTHLY} Sales")

if current_sales < SALES_TARGET_MONTHLY:
    [span_3](start_span)st.sidebar.warning(f"⚠️ You need {SALES_TARGET_MONTHLY - current_sales} more sales to keep your contract[span_3](end_span)!")
else:
    st.sidebar.success("✅ Monthly Target Met!")

# --- SECTION 1: MORNING COMPLIANCE ---
st.header("1. Morning Protocol")
[span_4](start_span)st.info("Failure to secure stock results in financial liability[span_4](end_span).")

col1, col2 = st.columns(2)
with col1:
    inventory = st.checkbox("marketing Kit Verified (Phones, Shirts, Cap)")
    uniform = st.checkbox("Wearing M-KOPA Gear")
with col2:
    [span_5](start_span)security = st.checkbox("Phone Security Active (Remote Lock On)[span_5](end_span)")
    [span_6](start_span)route = st.checkbox("Located in Assigned Cluster[span_6](end_span)")

if inventory and uniform and security and route:
    st.success("✅ Ready to work")
else:
    st.error("❌ Compliance checks pending")

# --- SECTION 2: DIGITAL PROSPECTING SHEET ---
st.header("2. Prospecting Work Sheet")
[span_7](start_span)st.write("Contract requires daily updates to this sheet[span_7](end_span).")

# Simple form to add a prospect
with st.form("prospect_form"):
    c1, c2 = st.columns(2)
    name = c1.text_input("Customer Name")
    # [span_8](start_span)Note: Contract warns against keeping data longer than needed[span_8](end_span)
    status = c2.selectbox("Status", ["Interested", "Not Interested", "Follow Up"])
    
    # Critical Education Check
    st.markdown("---")
    [span_9](start_span)st.caption("Mandatory Education Checks to avoid 'First Payment Default' (Target 0%)[span_9](end_span):")
    [span_10](start_span)edu_1 = st.checkbox("Explained: NO Cash Payments to me[span_10](end_span)")
    [span_11](start_span)edu_2 = st.checkbox("Explained: Product Warranty voids if tampered[span_11](end_span)")
    
    submitted = st.form_submit_button("Log Prospect")
    
    if submitted:
        if edu_1 and edu_2:
            st.toast(f"Prospect {name} logged successfully!", icon="📝")
        else:
            st.error("⛔ You must educate the customer on No Cash & Warranty before logging.")

# --- SECTION 3: END OF DAY CLOSING ---
st.header("3. EOD Compliance")

with st.expander("End of Day Checklist", expanded=True):
    st.write("Close your day properly to avoid immediate termination.")
    
    # [span_12](start_span)Data Privacy Clause[span_12](end_span)
    data_clean = st.checkbox("🗑️ CLEARED sensitive customer data (IDs/Photos) from my phone")
    
    # [span_13](start_span)Inventory Safety[span_13](end_span)
    stock_safe = st.checkbox("🔒 Stock secure & reported any issues to Manager")
    
    if data_clean and stock_safe:
        st.success("Day Closed Successfully. Good job!")

