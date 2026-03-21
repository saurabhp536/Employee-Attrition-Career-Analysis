import streamlit as st
import pandas as pd
import plotly.express as px

# Load Data
df = pd.read_csv("processed_employee_data.csv")

# Clean column names
df.columns = df.columns.str.strip()

# Fix data types
df['YearsSinceLastPromotion'] = pd.to_numeric(df['YearsSinceLastPromotion'], errors='coerce')
df['Attrition'] = df['Attrition'].astype(str).str.strip().str.lower().map({'yes': 1, 'no': 0})

# Department column (dynamic)
dept_col = None
for col in df.columns:
    if col.lower() == "department":
        dept_col = col
        break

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
    col2.metric("Attrition Rate (%)", round(df['Attrition'].mean()*100,2))
    col3.metric("Avg Promotion Gap", round(df['YearsSinceLastPromotion'].mean(),2))

    fig = px.pie(df, names='Attrition', title="Attrition Ratio")
    st.plotly_chart(fig)

# ------------------- Department -------------------
elif page == "Department Analysis":
    st.title("Department Analysis")

    fig = px.histogram(
        df,
        x=dept_col,
        color='Attrition',
        barmode='group',
        title="Attrition by Department"
    )

    st.plotly_chart(fig)

# ------------------- Career Growth -------------------
elif page == "Career Growth":
    st.title("Career Growth Analysis")

    fig1 = px.box(
        df,
        x='Attrition',
        y='YearsSinceLastPromotion',
        title="Promotion Gap vs Attrition"
    )
    st.plotly_chart(fig1)

    fig2 = px.box(
        df,
        x='Attrition',
        y='CareerStagnationScore',
        title="Stagnation Score vs Attrition"
    )
    st.plotly_chart(fig2)

# ------------------- High Risk -------------------
elif page == "High Risk Employees":
    st.title("High Risk Employees")

    high_risk = df[
        df['CareerStagnationScore'] >
        df['CareerStagnationScore'].quantile(0.75)
    ]

    st.dataframe(
        high_risk[['Age','Department','JobRole','CareerStagnationScore']]
    )
