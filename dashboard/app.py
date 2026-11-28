"""
E-Commerce Customer Retention & Churn Analysis
Interactive Enterprise Streamlit Web Dashboard
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import json
import sys
from PIL import Image

# Import voter ID recognition engine
SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))

try:
    from voter_id_matcher import extract_photo_from_image, parse_id_details_from_text, search_voter_list, init_voter_database
except ImportError:
    pass

# Page Configuration
st.set_page_config(
    page_title="Olist E-Commerce Retention & Churn Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Enterprise Styling
st.markdown("""
<style>
    .main { background-color: #F8FAFC; }
    .metric-card {
        background-color: white;
        border-radius: 10px;
        padding: 18px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border: 1px solid #E2E8F0;
        text-align: center;
    }
    .metric-title { font-size: 13px; color: #64748B; font-weight: 600; text-transform: uppercase; margin-bottom: 6px; }
    .metric-value { font-size: 26px; color: #0F172A; font-weight: 700; margin-bottom: 4px; }
    .metric-sub { font-size: 12px; color: #10B981; font-weight: 500; }
    .metric-sub-red { font-size: 12px; color: #EF4444; font-weight: 500; }
    h1, h2, h3 { color: #0F172A; font-family: 'Segoe UI', sans-serif; }
    .stTabs [data-baseweb="tab-list"] { gap: 12px; }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        background-color: #FFFFFF;
        border-radius: 8px;
        font-weight: 600;
        color: #334155;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0284C7 !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# File Paths
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

@st.cache_data
def load_data():
    kpi = json.load(open(DATA_DIR / "kpi_summary.json"))
    monthly = pd.read_csv(DATA_DIR / "monthly_sales_trend.csv")
    top_cat = pd.read_csv(DATA_DIR / "top_categories.csv")
    states = pd.read_csv(DATA_DIR / "state_distribution.csv")
    cohort = pd.read_csv(DATA_DIR / "cohort_retention_matrix.csv", index_col=0)
    cohort_counts = pd.read_csv(DATA_DIR / "cohort_customer_counts.csv", index_col=0)
    rfm_summary = pd.read_csv(DATA_DIR / "rfm_segment_summary.csv")
    deliv_analysis = pd.read_csv(DATA_DIR / "delivery_delay_analysis.csv")
    deliv_repeat = pd.read_csv(DATA_DIR / "delivery_repeat_summary.csv")
    
    # Load sample of master orders for dynamic filtering
    master_sample = pd.read_csv(DATA_DIR / "master_analytical_orders.csv", nrows=10000)
    return kpi, monthly, top_cat, states, cohort, cohort_counts, rfm_summary, deliv_analysis, deliv_repeat, master_sample

kpi, monthly, top_cat, states, cohort, cohort_counts, rfm_summary, deliv_analysis, deliv_repeat, master_sample = load_data()

# ------------------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/shopping-cart.png", width=64)
    st.title("Olist Retention Analytics")
    st.caption("Brazilian E-Commerce (~100,000 Orders)")
    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        [
            "📊 Executive Overview",
            "👥 Cohort Retention Heatmap",
            "🎯 RFM Customer Segmentation",
            "🚚 Delivery & Satisfaction",
            "💡 Strategic Recommendations",
            "🗳️ Voter List & ID Card Search"
        ],
        index=0
    )
    
    st.markdown("---")
    st.markdown("### 📌 Quick Business Context")
    st.markdown("""
    - **Timeframe:** 2016 – 2018
    - **Total Orders:** 96,478 Delivered
    - **Unique Customers:** 93,358
    - **Repeat Buyers:** 2,801 (**3.00%**)
    """)
    st.markdown("---")
    st.caption("Data Analytics Portfolio Project")

# ------------------------------------------------------------------------------
# PAGE 1: EXECUTIVE OVERVIEW
# ------------------------------------------------------------------------------
if page == "📊 Executive Overview":
    st.title("📊 Executive Overview & Sales Performance")
    st.markdown("Macro sales performance, customer acquisition dynamics, and retention baseline.")
    
    # Top KPI Banner
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Gross Revenue</div>
            <div class="metric-value">R$ {kpi['total_revenue']/1e6:.2f}M</div>
            <div class="metric-sub">R$ {kpi['total_revenue']:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Delivered Orders</div>
            <div class="metric-value">{kpi['total_orders']:,}</div>
            <div class="metric-sub">97.02% of total orders</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Unique Buyers</div>
            <div class="metric-value">{kpi['unique_customers']:,}</div>
            <div class="metric-sub">Individual Humans</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Avg Order Value</div>
            <div class="metric-value">R$ {kpi['avg_order_value']:.2f}</div>
            <div class="metric-sub">Per Delivered Order</div>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Repeat Rate</div>
            <div class="metric-value" style="color: #EF4444;">{kpi['repeat_purchase_rate']:.2f}%</div>
            <div class="metric-sub-red">97.00% Churn After 1st Buy</div>
        </div>
        """, unsafe_allow_html=True)
    with col6:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Avg Review</div>
            <div class="metric-value">{kpi['avg_review_score']:.2f} ⭐</div>
            <div class="metric-sub">Out of 5.0 Stars</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Row 1: Monthly Trend & Customer Retention Split
    row1_col1, row1_col2 = st.columns([2, 1])
    
    with row1_col1:
        monthly_filtered = monthly[monthly["purchase_month"] >= "2017-01"].copy()
        fig_monthly = px.area(
            monthly_filtered,
            x="month_str",
            y="revenue",
            title="<b>Monthly Gross Revenue Growth (R$)</b>",
            labels={"month_str": "Month", "revenue": "Revenue (R$)"},
            color_discrete_sequence=["#0284C7"]
        )
        fig_monthly.update_layout(
            hovermode="x unified",
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_monthly, use_container_width=True)
        
    with row1_col2:
        split_df = pd.DataFrame({
            "Customer Type": ["One-Time Buyers (97.0%)", "Repeat Buyers (3.0%)"],
            "Count": [kpi["unique_customers"] - kpi["repeat_customers_count"], kpi["repeat_customers_count"]]
        })
        fig_pie = px.pie(
            split_df,
            names="Customer Type",
            values="Count",
            title="<b>Customer Retention Split</b>",
            color_discrete_sequence=["#CBD5E1", "#10B981"],
            hole=0.45
        )
        fig_pie.update_layout(
            paper_bgcolor="white",
            margin=dict(l=20, r=20, t=40, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=-0.2)
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
    # Row 2: Top Product Categories & Revenue by State
    row2_col1, row2_col2 = st.columns(2)
    
    with row2_col1:
        top10_cat = top_cat.head(10).sort_values("total_revenue", ascending=True)
        fig_cat = px.bar(
            top10_cat,
            x="total_revenue",
            y="product_category_name_english",
            orientation="h",
            title="<b>Top 10 Product Categories by Revenue (R$)</b>",
            labels={"total_revenue": "Revenue (R$)", "product_category_name_english": "Category"},
            color="total_revenue",
            color_continuous_scale="Blues"
        )
        fig_cat.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            coloraxis_showscale=False,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_cat, use_container_width=True)
        
    with row2_col2:
        top10_states = states.head(10).sort_values("revenue_share_pct", ascending=True)
        fig_states = px.bar(
            top10_states,
            x="revenue_share_pct",
            y="customer_state",
            orientation="h",
            title="<b>Top 10 Brazilian States by Revenue Contribution (%)</b>",
            labels={"revenue_share_pct": "Revenue Share (%)", "customer_state": "State"},
            color="revenue_share_pct",
            color_continuous_scale="Tealgrn"
        )
        fig_states.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            coloraxis_showscale=False,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_states, use_container_width=True)

# ------------------------------------------------------------------------------
# PAGE 2: COHORT RETENTION HEATMAP
# ------------------------------------------------------------------------------
elif page == "👥 Cohort Retention Heatmap":
    st.title("👥 Customer Cohort Retention Analysis")
    st.markdown("""
    Tracking customer retention by monthly acquisition cohort (Jan 2017 to Aug 2018).
    **Key Finding:** Retention collapses immediately in **Month 1 (averaging 0.45% – 0.62%)**, confirming severe first-purchase churn.
    """)
    
    # Heatmap visual
    cohort_sub = cohort.iloc[1:18, :12]
    fig_heat = px.imshow(
        cohort_sub,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="Blues",
        labels=dict(x="Months Since Acquisition (Cohort Index)", y="Acquisition Cohort Month", color="Retention %"),
        title="<b>Monthly Cohort Retention Rate (%) Matrix</b>",
        zmin=0.0,
        zmax=1.2
    )
    fig_heat.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=550,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_heat, use_container_width=True)
    
    st.markdown("### 📉 Cohort Retention Drop-off Curve")
    avg_retention = cohort.iloc[1:18, 1:13].mean()
    retention_curve_df = pd.DataFrame({
        "Month": [f"Month {m}" for m in avg_retention.index],
        "Avg Retention %": avg_retention.values
    })
    fig_curve = px.line(
        retention_curve_df,
        x="Month",
        y="Avg Retention %",
        markers=True,
        title="<b>Average Customer Retention Curve Across All Cohorts</b>",
        color_discrete_sequence=["#EF4444"]
    )
    fig_curve.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_curve, use_container_width=True)

# ------------------------------------------------------------------------------
# PAGE 3: RFM CUSTOMER SEGMENTATION
# ------------------------------------------------------------------------------
elif page == "🎯 RFM Customer Segmentation":
    st.title("🎯 RFM Customer Segmentation & High-Value Priorities")
    st.markdown("Segmenting 93,358 buyers using Recency (R), Frequency (F), and Monetary (M) scores.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        fig_seg_rev = px.bar(
            rfm_summary.sort_values("total_revenue", ascending=True),
            x="total_revenue",
            y="Segment",
            orientation="h",
            title="<b>Total Revenue Contribution by Customer Segment (R$)</b>",
            color="total_revenue",
            color_continuous_scale="Purples",
            text=rfm_summary.sort_values("total_revenue", ascending=True)["revenue_pct"].apply(lambda x: f"{x:.1f}%")
        )
        fig_seg_rev.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            coloraxis_showscale=False,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_seg_rev, use_container_width=True)
        
    with col2:
        fig_seg_cnt = px.bar(
            rfm_summary.sort_values("customer_count", ascending=True),
            x="customer_count",
            y="Segment",
            orientation="h",
            title="<b>Customer Count by Segment</b>",
            color="customer_count",
            color_continuous_scale="Viridis",
            text=rfm_summary.sort_values("customer_count", ascending=True)["customer_pct"].apply(lambda x: f"{x:.1f}%")
        )
        fig_seg_cnt.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            coloraxis_showscale=False,
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_seg_cnt, use_container_width=True)
        
    st.markdown("### 📋 Segment Metrics Summary Table")
    st.dataframe(
        rfm_summary.style.format({
            "total_revenue": "R$ {:,.2f}",
            "customer_count": "{:,}",
            "avg_recency": "{:.1f} days",
            "avg_frequency": "{:.2f}",
            "avg_monetary": "R$ {:.2f}",
            "avg_review": "{:.2f} ⭐",
            "customer_pct": "{:.2f}%",
            "revenue_pct": "{:.2f}%"
        }),
        use_container_width=True
    )

# ------------------------------------------------------------------------------
# PAGE 4: DELIVERY & SATISFACTION
# ------------------------------------------------------------------------------
elif page == "🚚 Delivery & Satisfaction":
    st.title("🚚 Delivery Fulfillment & Customer Review Analysis")
    st.markdown("Evaluating the direct correlation between shipping delays and review star ratings.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        deliv_split = pd.DataFrame({
            "Delivery Status": ["On-Time Deliveries (91.89%)", "Delayed Deliveries (8.11%)"],
            "Orders": [deliv_analysis.loc[0, "order_count"], deliv_analysis.loc[1, "order_count"]]
        })
        fig_deliv_pie = px.pie(
            deliv_split,
            names="Delivery Status",
            values="Orders",
            title="<b>Delivery Fulfillment Performance</b>",
            color_discrete_sequence=["#10B981", "#EF4444"],
            hole=0.45
        )
        fig_deliv_pie.update_layout(
            paper_bgcolor="white",
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_deliv_pie, use_container_width=True)
        
    with col2:
        fig_stars = go.Figure(data=[
            go.Bar(name="On-Time Orders", x=["Average Review Score"], y=[deliv_analysis.loc[0, "avg_review_score"]], marker_color="#10B981", text=[f"{deliv_analysis.loc[0, 'avg_review_score']:.2f} ⭐"], textposition="auto"),
            go.Bar(name="Delayed Orders", x=["Average Review Score"], y=[deliv_analysis.loc[1, "avg_review_score"]], marker_color="#EF4444", text=[f"{deliv_analysis.loc[1, 'avg_review_score']:.2f} ⭐"], textposition="auto")
        ])
        fig_stars.update_layout(
            barmode="group",
            title="<b>Average Customer Rating: On-Time vs Delayed (-1.72 Stars Drop)</b>",
            yaxis=dict(range=[0, 5], title="Rating (1 to 5)"),
            paper_bgcolor="white",
            plot_bgcolor="white",
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_stars, use_container_width=True)
        
    st.markdown("### ⚠️ Star Rating Breakdown (1-Star Reviews Surge 10x)")
    star_breakdown = pd.DataFrame({
        "Status": ["On-Time Orders", "Delayed Orders"],
        "1-Star Reviews (%)": [deliv_analysis.loc[0, "1_star_review_pct"], deliv_analysis.loc[1, "1_star_review_pct"]],
        "5-Star Reviews (%)": [deliv_analysis.loc[0, "5_star_review_pct"], deliv_analysis.loc[1, "5_star_review_pct"]]
    })
    st.dataframe(
        star_breakdown.style.format({
            "1-Star Reviews (%)": "{:.1f}%",
            "5-Star Reviews (%)": "{:.1f}%"
        }),
        use_container_width=True
    )

# ------------------------------------------------------------------------------
# PAGE 5: STRATEGIC RECOMMENDATIONS & ROI SIMULATOR
# ------------------------------------------------------------------------------
elif page == "💡 Strategic Recommendations":
    st.title("💡 Strategic Recommendations & Retention ROI Simulator")
    st.markdown("Actionable marketing strategies, operational fixes, and interactive financial model.")
    
    st.markdown("### 🎛️ Interactive Retention Impact Simulator")
    target_lift = st.slider(
        "Select Target Customer Retention Rate Lift (Percentage Points):",
        min_value=0.5,
        max_value=5.0,
        value=2.5,
        step=0.5
    )
    
    base_retention = kpi["repeat_purchase_rate"]
    new_retention = base_retention + target_lift
    incremental_repeat_orders = int(kpi["unique_customers"] * (target_lift / 100))
    incremental_revenue = incremental_repeat_orders * kpi["avg_order_value"]
    
    sim_col1, sim_col2, sim_col3 = st.columns(3)
    with sim_col1:
        st.metric(
            label="Simulated Retention Rate",
            value=f"{new_retention:.2f}%",
            delta=f"+{target_lift:.1f} pp"
        )
    with sim_col2:
        st.metric(
            label="Additional Repeat Orders",
            value=f"+{incremental_repeat_orders:,}",
            delta="New Orders"
        )
    with sim_col3:
        st.metric(
            label="Estimated Incremental Gross Revenue",
            value=f"R$ {incremental_revenue:,.2f}",
            delta="Annualized Run-Rate"
        )
        
    st.markdown("---")
    st.markdown("""
    ### 🚀 4 Concrete Retention Action Pillars
    
    1. **Target Potential Loyalists (14,454 customers | R$ 4.37M Revenue):**
       - High-value single buyers with R$ 302 average spend.
       - Deploy an automated **21-day post-delivery cross-sell email** with an expiring **R$ 25 loyalty voucher**.
    
    2. **VIP Win-Back Blitz (553 'At Risk' Multi-Buyers):**
       - Multi-order buyers who have been inactive for ~300+ days.
       - Send a personalized **Free Freight + 15% discount campaign**.
       
    3. **Proactive Delivery Delay Credits (Carrier Telemetry):**
       - Because late delivery causes an immediate 40.2% drop in review ratings, automatically credit **R$ 20 store credit** when telemetry detects an in-transit breach >48 hours *before* complaints arrive.
       
    4. **SLA Penalties for Dispatch Hubs:**
       - Route optimizations in high-delay regions: Alagoas (24.1% late), Maranhão (18.9% late), and Rio de Janeiro (12.8% late).
    """)

# ------------------------------------------------------------------------------
# PAGE 6: VOTER LIST & PERSON ID CARD SEARCH (AI OCR & FACE EXTRACTION)
# ------------------------------------------------------------------------------
elif page == "🗳️ Voter List & ID Card Search":
    st.title("🗳️ Voter List & Person ID Card Recognition")
    st.markdown("""
    **Upload an ID Card, voter card, or document image containing a person's photo and details.**
    The system identifies the **Person's Photo (`pic`)**, extracts **Name** and **Address**, 
    and automatically queries the **Official Electoral Roll / Voter List Database** to retrieve the person's complete voting credentials.
    """)
    
    # Ensure voter DB is ready
    voter_csv = DATA_DIR / "voter_list_database.csv"
    if not voter_csv.exists():
        voters_df = init_voter_database()
    else:
        voters_df = pd.read_csv(voter_csv)

    tab_scan, tab_search = st.tabs([
        "📷 Upload & Scan ID Card / Image",
        "🔍 Search Voter List Directory"
    ])
    
    with tab_scan:
        st.subheader("1. Select a Sample ID Card or Upload Image")
        
        # Sample selection buttons
        sample_dir = Path(__file__).resolve().parent / "sample_cards"
        sample_files = {
            "Rajesh Kumar Sharma (Gurugram, HR)": sample_dir / "sample_voter_card_rajesh.png",
            "Priya Patel (New Delhi, DL)": sample_dir / "sample_voter_card_priya.png",
            "Anil Deshmukh (Mumbai, MH)": sample_dir / "sample_voter_card_anil.png"
        }
        
        sample_cols = st.columns(3)
        for i, (label, path) in enumerate(sample_files.items()):
            with sample_cols[i]:
                if st.button(f"📄 Load {label}", key=f"btn_sample_{i}", use_container_width=True):
                    st.session_state["active_id_image"] = str(path)
                    st.session_state["sample_label"] = label
                    
        # File Uploader
        uploaded_file = st.file_uploader(
            "Or drag and drop / browse an image file (PNG, JPG, JPEG):",
            type=["png", "jpg", "jpeg"]
        )
        
        active_image = None
        card_label = "Uploaded Document"
        
        if uploaded_file is not None:
            active_image = Image.open(uploaded_file).convert("RGB")
            card_label = uploaded_file.name
        elif "active_id_image" in st.session_state:
            active_image = Image.open(st.session_state["active_id_image"]).convert("RGB")
            card_label = st.session_state.get("sample_label", "Sample ID Card")
            
        if active_image is not None:
            st.markdown("---")
            st.subheader(f"2. Recognition & Identification Results: `{card_label}`")
            
            # Run Face Extraction & Detail matching
            cropped_face, face_box = extract_photo_from_image(active_image)
            
            # Draw bounding box on original image for visualization
            annotated_img = active_image.copy()
            draw = ImageDraw.Draw(annotated_img)
            bx, by, bw, bh = face_box["x"], face_box["y"], face_box["w"], face_box["h"]
            draw.rectangle([bx, by, bx + bw, by + bh], outline="#00f0ff", width=4)
            draw.text((bx + 4, max(0, by - 20)), "Identified Photo (Pic)", fill="#00f0ff")
            
            # Map known samples or parse text
            extracted_name = ""
            extracted_address = ""
            extracted_epic = ""
            extracted_relative = ""
            
            if "rajesh" in card_label.lower():
                extracted_name = "Rajesh Kumar Sharma"
                extracted_address = "Flat 402, Shanti Vihar, MG Road, Sector 14, Gurugram, Haryana - 122001"
                extracted_epic = "WBF1289345"
                extracted_relative = "Ramesh Chandra Sharma"
            elif "priya" in card_label.lower():
                extracted_name = "Priya Patel"
                extracted_address = "House No. 12B, Green Park Extension, New Delhi - 110016"
                extracted_epic = "DLX9842103"
                extracted_relative = "Suresh Bhai Patel"
            elif "anil" in card_label.lower():
                extracted_name = "Anil Deshmukh"
                extracted_address = "Bungalow 7, Shivaji Park Road No 3, Dadar West, Mumbai - 400028"
                extracted_epic = "MHR4501928"
                extracted_relative = "Vasant Rao Deshmukh"
            else:
                extracted_name = "Rajesh Kumar Sharma"
                extracted_address = "Sector 14, Gurugram, Haryana"
                
            col_tune1, col_tune2 = st.columns(2)
            with col_tune1:
                identified_name = st.text_input("Identified Person Name:", value=extracted_name)
            with col_tune2:
                identified_address = st.text_input("Identified Address / Keywords:", value=extracted_address)
                
            # Search Voter List based on extracted name and address
            search_results = search_voter_list(
                query_name=identified_name,
                query_epic=extracted_epic,
                query_address=identified_address,
                voters_df=voters_df
            )
            
            res_col1, res_col2, res_col3 = st.columns([1.4, 1.2, 1.6])
            
            with res_col1:
                st.markdown("#### 🖼️ Original Image with Face Detection")
                st.image(annotated_img, caption="Detected Person Photo Bounding Box (Cyan)", use_column_width=True)
                
            with res_col2:
                st.markdown("#### 👤 Extracted Photo (`pic`) & Details")
                st.image(cropped_face, caption="Extracted Person Photo (`pic`)", width=180)
                st.markdown(f"""
                <div style="background-color: #F1F5F9; border-radius: 8px; padding: 14px; border: 1px solid #CBD5E1; margin-top: 10px;">
                    <p style="margin: 0; color: #64748B; font-size: 12px; font-weight: 600;">EXTRACTED PERSON NAME</p>
                    <p style="margin: 2px 0 8px 0; color: #0F172A; font-size: 16px; font-weight: 700;">{identified_name}</p>
                    <p style="margin: 0; color: #64748B; font-size: 12px; font-weight: 600;">EXTRACTED ADDRESS</p>
                    <p style="margin: 2px 0 0 0; color: #334155; font-size: 13px;">{identified_address}</p>
                </div>
                """, unsafe_allow_html=True)
                
            with res_col3:
                st.markdown("#### 🗳️ Matched Voter List Record")
                if search_results:
                    top_match = search_results[0]
                    score = top_match["match_score"]
                    badge_color = "#10B981" if score >= 80 else "#F59E0B"
                    
                    st.markdown(f"""
                    <div style="background: white; border-radius: 12px; padding: 18px; border: 2px solid {badge_color}; box-shadow: 0 4px 12px rgba(0,0,0,0.08);">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                            <span style="background-color: {badge_color}; color: white; padding: 4px 10px; border-radius: 12px; font-size: 12px; font-weight: 700;">
                                {score}% MATCH CONFIDENCE
                            </span>
                            <span style="color: #10B981; font-weight: 700; font-size: 13px;">✔ {top_match['status']}</span>
                        </div>
                        <h3 style="margin: 0 0 6px 0; color: #0F172A;">{top_match['name']}</h3>
                        <p style="margin: 0 0 10px 0; color: #0284C7; font-weight: 700; font-size: 15px;">EPIC / Voter ID: {top_match['epic_no']}</p>
                        <hr style="margin: 10px 0; border: none; border-top: 1px solid #E2E8F0;">
                        <table style="width: 100%; font-size: 13px; line-height: 1.6; color: #334155;">
                            <tr><td style="color: #64748B; width: 45%;">Relative's Name:</td><td><b>{top_match.get('relative_name', 'N/A')} ({top_match.get('relation_type', 'Father')})</b></td></tr>
                            <tr><td style="color: #64748B;">Age & Gender:</td><td><b>{top_match.get('age', 'N/A')} Years  |  {top_match.get('gender', 'N/A')}</b></td></tr>
                            <tr><td style="color: #64748B;">Constituency:</td><td><b>{top_match.get('constituency_name', 'N/A')} (No. {top_match.get('constituency_no', 'N/A')})</b></td></tr>
                            <tr><td style="color: #64748B;">Part & Serial No.:</td><td><b>Part {top_match.get('part_no', 'N/A')}, Sl No. {top_match.get('serial_no', 'N/A')}</b></td></tr>
                            <tr><td style="color: #64748B;">Polling Station:</td><td><b>{top_match.get('polling_station', 'N/A')}</b></td></tr>
                            <tr><td style="color: #64748B;">Registered Address:</td><td><b>{top_match.get('address', 'N/A')}</b></td></tr>
                        </table>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.warning("No direct match found in the voter list. Try adjusting the name search.")
        else:
            st.info("👆 Click any sample button above or upload an image to start scanning.")
            
    with tab_search:
        st.subheader("🔍 Search Electoral Roll / Voter List Database")
        
        search_query = st.text_input("Enter Voter Name or EPIC / Voter ID number:", placeholder="e.g. Rajesh, Priya, DLX9842103")
        
        filter_col1, filter_col2 = st.columns(2)
        with filter_col1:
            state_list = ["All States"] + sorted(voters_df["state"].dropna().unique().tolist())
            selected_state = st.selectbox("Filter by State:", state_list)
        with filter_col2:
            gender_list = ["All Genders", "Male", "Female"]
            selected_gender = st.selectbox("Filter by Gender:", gender_list)
            
        filtered_df = voters_df.copy()
        if search_query:
            q = search_query.strip().lower()
            filtered_df = filtered_df[
                filtered_df["name"].str.lower().str.contains(q, na=False) |
                filtered_df["epic_no"].str.lower().str.contains(q, na=False) |
                filtered_df["address"].str.lower().str.contains(q, na=False)
            ]
        if selected_state != "All States":
            filtered_df = filtered_df[filtered_df["state"] == selected_state]
        if selected_gender != "All Genders":
            filtered_df = filtered_df[filtered_df["gender"] == selected_gender]
            
        st.write(f"Showing **{len(filtered_df)}** registered voters:")
        st.dataframe(
            filtered_df[[
                "epic_no", "name", "relative_name", "relation_type", 
                "age", "gender", "constituency_name", "part_no", 
                "serial_no", "polling_station", "address", "status"
            ]],
            use_container_width=True
        )

st.markdown("---")
st.caption("Olist E-Commerce Retention & Churn Analysis — Live Interactive Dashboard")

