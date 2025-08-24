import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="GRC Dashboard", layout="wide")
st.title("🛡️ GRC Dashboard - Governance, Risk & Compliance")

# ---------------------- Load CSVs ----------------------
try:
    risks = pd.read_csv("data/risk_register.csv")
    policies = pd.read_csv("data/policy_status.csv")
    controls = pd.read_csv("data/controls_inventory.csv")
except Exception as e:
    st.error(f"Error loading CSVs: {e}")
    st.stop()

# ---------------------- Risk Scoring ----------------------
# Convert Likelihood & Impact to numbers for scoring
likelihood_map = {"Low": 1, "Medium": 2, "High": 3}
impact_map = {"Low": 1, "Medium": 2, "High": 3}

risks["Likelihood_Score"] = risks["Likelihood"].map(likelihood_map)
risks["Impact_Score"] = risks["Impact"].map(impact_map)

risks["Risk Score"] = risks["Likelihood_Score"] * risks["Impact_Score"]

# ---------------------- Risk Heatmap ----------------------
likelihood_order = ["Low", "Medium", "High"]
impact_order = ["Low", "Medium", "High"]

risks["Likelihood"] = pd.Categorical(risks["Likelihood"], categories=likelihood_order, ordered=True)
risks["Impact"] = pd.Categorical(risks["Impact"], categories=impact_order, ordered=True)

heatmap_data = risks.groupby(["Impact", "Likelihood"]).size().reset_index(name="Risk Count")

fig = px.density_heatmap(
    heatmap_data,
    x="Likelihood",
    y="Impact",
    z="Risk Count",
    color_continuous_scale="Reds",
    title="Risk Heatmap: Likelihood vs. Impact",
    height=400
)

# ---------------------- Tabs ----------------------
tab1, tab2, tab3 = st.tabs(["📋 Risk Register", "📄 Policies", "🛡️ Controls"])

# ---------------------- Tab 1: Risk Register ----------------------
with tab1:
    st.subheader("Risk Heatmap")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Organizational Risk Register")

    # Risk Score filter slider
    min_score = int(risks["Risk Score"].min())
    max_score = int(risks["Risk Score"].max())

    selected_range = st.slider("Filter by Risk Score", min_value=min_score, max_value=max_score, value=(min_score, max_score))

    # Filter based on Risk Score
    filtered_risks = risks[
        (risks["Risk Score"] >= selected_range[0]) &
        (risks["Risk Score"] <= selected_range[1])
    ]

    st.dataframe(filtered_risks, use_container_width=True)

# ---------------------- Tab 2: Policies ----------------------
with tab2:
    st.subheader("Policy Implementation Tracker")
    st.dataframe(policies, use_container_width=True)

# ---------------------- Tab 3: Controls ----------------------
with tab3:
    st.subheader("Control Inventory")

    # Dynamic filter for frameworks
    framework_filter = st.selectbox(
        "Filter by Framework",
        options=["All"] + sorted(set(x for frameworks in controls["Framework"].dropna() for x in frameworks.split("/")))
    )

    if framework_filter != "All":
        filtered_controls = controls[controls["Framework"].str.contains(framework_filter, na=False)]
    else:
        filtered_controls = controls

    st.dataframe(filtered_controls, use_container_width=True)
