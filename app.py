import streamlit as st
import pandas as pd
import plotly.express as px

# Load data
df = pd.read_csv("processed_employee_data.csv")

# Clean column names
df.columns = df.columns.str.strip()

# ------------------- DATA CLEANING -------------------

# Fix Attrition
df['Attrition'] = df['Attrition'].astype(str).str.strip().str.lower()
df['Attrition'] = df['Attrition'].replace({'yes': 1, 'no': 0, '1': 1, '0': 0})
df['Attrition'] = pd.to_numeric(df['Attrition'], errors='coerce')

# Fix numeric columns
df['YearsSinceLastPromotion'] = pd.to_numeric(df['YearsSinceLastPromotion'], errors='coerce')
df['CareerStagnationScore'] = pd.to_numeric(df['CareerStagnationScore'], errors='coerce')

# Remove bad rows
df = df.dropna(subset=['Attrition', 'Department', 'CareerStagnationScore'])

# Label for charts
df['AttritionLabel'] = df['Attrition'].map({1: 'Yes', 0: 'No'})

# ------------------- SIDEBAR -------------------

st.sidebar.header("Filters")

department_filter = st.sidebar.multiselect(
    "Select Department",
    options=df['Department'].dropna().unique(),
    default=df['Department'].dropna().unique()
)

df = df[df['Department'].isin(department_filter)]

# ------------------- NAVIGATION -------------------

page = st.sidebar.radio("Navigation", [
    "Overview",
    "Department Analysis",
    "Career Growth",
    "High Risk Employees"
])

# ------------------- OVERVIEW -------------------

if page == "Overview":
    st.title("Employee Attrition Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Employees", df.shape[0])
    col2.metric("Attrition Rate (%)", round(df['Attrition'].mean() * 100, 2))
    col3.metric("Avg Promotion Gap", round(df['YearsSinceLastPromotion'].mean(), 2))

    fig = px.pie(df, names='AttritionLabel', title="Attrition Ratio")
    st.plotly_chart(fig)

# ------------------- DEPARTMENT -------------------

elif page == "Department Analysis":
    st.title("Department Analysis")

    fig = px.histogram(
        df,
        x='Department',
        color='AttritionLabel',
        barmode='group',
        title="Attrition by Department"
    )

    st.plotly_chart(fig)

# ------------------- CAREER GROWTH -------------------

elif page == "Career Growth":
    st.title("Career Growth Analysis")

    fig1 = px.box(
        df,
        x='AttritionLabel',
        y='YearsSinceLastPromotion',
        title="Promotion Gap vs Attrition"
    )
    st.plotly_chart(fig1)

    fig2 = px.box(
        df,
        x='AttritionLabel',
        y='CareerStagnationScore',
        title="Stagnation Score vs Attrition"
    )
    st.plotly_chart(fig2)

# ------------------- HIGH RISK -------------------

elif page == "High Risk Employees":
    st.title("High Risk Employees")

    threshold = df['CareerStagnationScore'].quantile(0.75)

    high_risk = df[df['CareerStagnationScore'] > threshold]

    st.write("Top 25% High Risk Employees")

    st.dataframe(
        high_risk[['Age', 'Department', 'JobRole', 'CareerStagnationScore']]
    )
