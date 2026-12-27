import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="European Banking Churn Analytics", layout="wide")
st.title("Customer Segmentation & Churn Pattern Analytics")

# Load data
df = pd.read_csv("data/bank_churn.csv")
df = df.drop(columns=["Surname", "RowNumber"], errors="ignore")

# Segmentation
df["Age_Group"] = pd.cut(df["Age"], bins=[0, 29, 45, 60, 120], labels=["<30", "30-45", "46-60", "60+"])
df["Tenure_Group"] = pd.cut(df["Tenure"], bins=[-1, 2, 6, 15], labels=["New", "Mid-term", "Long-term"])
df["Balance_Segment"] = pd.cut(df["Balance"], bins=[-1, 0, 100000, df["Balance"].max() + 1], labels=["Zero-balance", "Low-balance", "High-balance"])

# Sidebar Filters
st.sidebar.header("Segment Filters")
geo_filter = st.sidebar.multiselect("Geography", df["Geography"].unique(), default=df["Geography"].unique())
age_filter = st.sidebar.multiselect("Age Group", df["Age_Group"].dropna().unique(), default=df["Age_Group"].dropna().unique())
filtered_df = df[(df["Geography"].isin(geo_filter)) & (df["Age_Group"].isin(age_filter))]

# Dynamic KPIs
total_customers = len(filtered_df)
churn_rate = (filtered_df["Exited"].mean() * 100) if total_customers > 0 else 0
high_val_df = filtered_df[filtered_df["Balance_Segment"] == "High-balance"]
high_val_churn = (high_val_df["Exited"].mean() * 100) if len(high_val_df) > 0 else 0
inactive_churn = (filtered_df[filtered_df["IsActiveMember"] == 0]["Exited"].mean() * 100) if total_customers > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Customers", f"{total_customers:,}")
col2.metric("Overall Churn Rate", f"{churn_rate:.2f}%")
col3.metric("High-Value Churn Ratio", f"{high_val_churn:.2f}%")
col4.metric("Inactive Member Churn", f"{inactive_churn:.2f}%")

# Charts
st.subheader("Geography-wise Churn Rate")
geo_churn = filtered_df.groupby("Geography")["Exited"].mean().reset_index()
geo_churn["Exited"] *= 100
st.plotly_chart(px.bar(geo_churn, x="Geography", y="Exited", color="Geography", labels={"Exited": "Churn Rate (%)"}), use_container_width=True)

st.subheader("Age & Tenure Churn Comparison")
c1, c2 = st.columns(2)
with c1:
    age_churn = filtered_df.groupby("Age_Group", observed=False)["Exited"].mean().reset_index()
    age_churn["Exited"] *= 100
    st.plotly_chart(px.bar(age_churn, x="Age_Group", y="Exited", labels={"Exited": "Churn Rate (%)"}), use_container_width=True)
with c2:
    ten_churn = filtered_df.groupby("Tenure_Group", observed=False)["Exited"].mean().reset_index()
    ten_churn["Exited"] *= 100
    st.plotly_chart(px.bar(ten_churn, x="Tenure_Group", y="Exited", labels={"Exited": "Churn Rate (%)"}), use_container_width=True)

st.subheader("High-Value Customer Churn Explorer")
st.plotly_chart(px.scatter(high_val_df, x="EstimatedSalary", y="Balance", color=high_val_df["Exited"].map({0: "Retained", 1: "Churned"}), opacity=0.6), use_container_width=True)
