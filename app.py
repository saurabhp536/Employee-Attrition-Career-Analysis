import streamlit as st
import pandas as pd
import plotly.express as px

df = pd.read_csv("processed_employee_data.csv")

df.columns = df.columns.str.strip()

# Fix Attrition
df['Attrition'] = df['Attrition'].astype(str).str.strip().str.lower()
df['Attrition'] = df['Attrition'].replace({'yes': 1, 'no': 0, '1': 1, '0': 0})
df['Attrition'] = pd.to_numeric(df['Attrition'], errors='coerce')

# Fix Promotion column
df['YearsSinceLastPromotion'] = pd.to_numeric(df['YearsSinceLastPromotion'], errors='coerce')

# Remove bad rows
df = df.dropna(subset=['Attrition', 'Department'])

# Label for chart
df['AttritionLabel'] = df['Attrition'].map({1: 'Yes', 0: 'No'})
# Sidebar Filters
st.sidebar.header("Filters")

department_filter = st.sidebar.multiselect(
    "Select Department",
    options=df['Department'].unique(),
    default=df['Department'].unique()
)

df = df[df['Department'].isin(department_filter)]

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
        x='Department',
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
        y='YearsSinceLastPromotion'
    )
    st.plotly_chart(fig1)

    fig2 = px.box(
        df,
        x='Attrition',
        y='CareerStagnationScore'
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
