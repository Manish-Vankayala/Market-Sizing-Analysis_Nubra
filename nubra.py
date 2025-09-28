"""
Nubra Market Sizing - Streamlit App (Fixed Version)

Save as: nubra_market_sizing_streamlit.py
Run:    streamlit run nubra_market_sizing_streamlit.py

Dependencies: streamlit, pandas, numpy, matplotlib
"""

import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# -----------------------------
# Helpers & Calculation Logic
# -----------------------------
@st.cache_data
def calculate_market_sizing(students: int,
                            professionals: int,
                            smartphone_penetration: float,
                            adoption_rates: dict):
    tam = int(max(0, students) + max(0, professionals))
    sam = int(round(tam * float(np.clip(smartphone_penetration, 0.0, 1.0))))
    som = {k: int(round(sam * float(np.clip(v, 0.0, 1.0)))) for k, v in adoption_rates.items()}

    results = {"TAM": tam, "SAM": sam}
    results.update(som)
    return results


def project_growth(sam: int, base_rate: float, years: int, annual_growth: float):
    year_vals = []
    year1 = int(round(sam * base_rate))
    for y in range(1, years + 1):
        val = int(round(year1 * ((1 + annual_growth) ** (y - 1))))
        val = min(val, sam)
        year_vals.append(val)
    return year_vals

# -----------------------------
# Streamlit App UI
# -----------------------------
st.set_page_config(page_title="Nubra Market Sizing", layout="wide")
st.title("Nubra — Market Sizing & Projection Tool")
st.markdown("""
Use this tool to estimate TAM, SAM, and SOM for Nubra's plan to onboard engineers.
Adjust assumptions on the sidebar to update calculations and charts.
""")

# -----------------------------
# Sidebar inputs
# -----------------------------
with st.sidebar:
    st.header("Input Assumptions")

    students = st.number_input("Engineering students", min_value=0, value=4000000, step=100000)
    professionals = st.number_input("Working engineers", min_value=0, value=11000000, step=100000)

    smartphone_pct = st.slider("Smartphone & Internet penetration (%)", 0, 100, 60)
    smartphone_penetration = smartphone_pct / 100.0

    st.subheader("Adoption Scenarios (Year 1)")
    adoption_low = st.slider("Low case (%)", 0, 100, 3)
    adoption_mid = st.slider("Medium case (%)", 0, 100, 5)
    adoption_high = st.slider("High case (%)", 0, 100, 8)

    adoption_rates = {
        "SOM_Low": adoption_low / 100.0,
        "SOM_Medium": adoption_mid / 100.0,
        "SOM_High": adoption_high / 100.0,
    }

    st.subheader("Projection Parameters")
    years = st.number_input("Projection years", min_value=1, max_value=10, value=5)
    annual_growth_pct = st.slider("Annual growth after Y1 (%)", 0, 200, 30)
    annual_growth = annual_growth_pct / 100.0

    st.subheader("Unit Economics")
    arpu_month = st.number_input("ARPU per user (₹/month)", min_value=0.0, value=50.0, step=10.0)

# -----------------------------
# Calculations
# -----------------------------
results = calculate_market_sizing(students, professionals, smartphone_penetration, adoption_rates)

# Results table
st.header("Market Sizing Results")
df_display = pd.DataFrame({"Metric": results.keys(), "Count": results.values()})
df_display["Count"] = df_display["Count"].apply(lambda x: f"{x:,}")
st.table(df_display)

# CSV download
csv = pd.DataFrame([results]).to_csv(index=False).encode("utf-8")
st.download_button("Download Results as CSV", csv, "nubra_market_sizing.csv", "text/csv")

# -----------------------------
# Visualizations
# -----------------------------
st.header("Visualizations")

# Bar chart
metrics = list(results.keys())
values = list(results.values())
fig1, ax1 = plt.subplots(figsize=(8, 5))
ax1.bar(metrics, values)
ax1.set_title("Market Sizing: TAM, SAM, SOM")
ax1.set_ylabel("Number of Engineers")
ax1.ticklabel_format(style='plain', axis='y')
st.pyplot(fig1)

# Projection line chart
proj_df = []
for label, rate in adoption_rates.items():
    yearly = project_growth(results["SAM"], rate, years, annual_growth)
    for i, val in enumerate(yearly, start=1):
        proj_df.append({"Year": i, "Scenario": label, "Users": val})

proj_df = pd.DataFrame(proj_df)
fig2, ax2 = plt.subplots(figsize=(9, 5))
for scenario, grp in proj_df.groupby("Scenario"):
    ax2.plot(grp["Year"], grp["Users"], marker="o", label=scenario)
ax2.set_title("Projected User Growth")
ax2.set_xlabel("Year")
ax2.set_ylabel("Users")
ax2.legend()
st.pyplot(fig2)

# -----------------------------
# Revenue Estimates
# -----------------------------
st.header("Revenue Estimates")
revenue_rows = []
for label, rate in adoption_rates.items():
    som_y1 = int(round(results["SAM"] * rate))
    annual_rev = som_y1 * arpu_month * 12
    revenue_rows.append({"Scenario": label, "Users (Y1)": f"{som_y1:,}", "Revenue Y1 (₹)": f"{annual_rev:,}"})

st.table(pd.DataFrame(revenue_rows))

st.markdown("---")
st.caption("Note: Simplified model. For GTM planning, include CAC, retention, and conversion analysis.")