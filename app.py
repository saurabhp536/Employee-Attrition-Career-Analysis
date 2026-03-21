import streamlit as st
import pandas as pd
import plotly.express as px

# Load Data
df = pd.read_csv("processed_employee_data.csv")

# Clean columns
df.columns = df.columns.str.strip()

# Find department column dynamically
dept_col = None
for col in df.columns:
    if "dept" in col.lower():
        dept_col = col
        break

# Safety check
if dept_col is None:
    st.error(f"No Department column found. Available columns: {list(df.columns)}")
    st.stop()

# Sidebar Filters
st.sidebar.header("Filters")

department_filter = st.sidebar.multiselect(
    "Select Department",
    options=df[dept_col].unique(),
    default=df[dept_col].unique()
)

df = df[df[dept_col].isin(department_filter)]

# Navigation
page = st.sidebar.radio("Navigation", [
    "Overview",
    "Department Analysis",
    "Career Growth",
    "High Risk Employees"
])

# ------------------- Overview -------------------
if page == "Overview":
    st.title("Employee Attrition Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Employees", df.shape[0])
    col2.metric("Attrition Rate (%)", round(df['attrition'].mean()*100,2))
    col3.metric("Avg Promotion Gap", round(df['yearssincelastpromotion'].mean(),2))

    st.subheader("Attrition Distribution")

    fig = px.pie(df, names='attrition', title="Attrition Ratio")
    st.plotly_chart(fig)

# ------------------- Department -------------------
elif page == "Department Analysis":
    st.title("Department Analysis")

    fig = px.histogram(
        df,
        x='Department',
        color='attrition',
        barmode='group',
        title="Attrition by Department"
    )

    st.plotly_chart(fig)

# ------------------- Career Growth -------------------
elif page == "Career Growth":
    st.title("Career Growth Analysis")

    fig1 = px.box(
        df,
        x='attrition',
        y='yearssincelastpromotion',
        title="Promotion Gap vs Attrition"
    )
    st.plotly_chart(fig1)

    fig2 = px.box(
        df,
        x='attrition',
        y='careerstagnationscore',
        title="Stagnation Score vs Attrition"
    )
    st.plotly_chart(fig2)

# ------------------- High Risk -------------------
elif page == "High Risk Employees":
    st.title("High Risk Employees")

    high_risk = df[
        df['careerstagnationscore'] >
        df['careerstagnationscore'].quantile(0.75)
    ]

    st.write("Employees with High Stagnation Risk")

    st.dataframe(
        high_risk[['age','department','jobrole','careerstagnationscore']]
    )
