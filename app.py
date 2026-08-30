import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# Set page configuration
st.set_page_config(
    page_title="Student Expense Analyser",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# File to store data
DATA_FILE = "expenses.csv"

# Initialize 
def load_data():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        # Ensure Date is datetime type
        pd.to_datetime(df['Date'], errors='coerce')
        return df
    else:
        return pd.DataFrame(columns=["Date", "Description", "Amount", "Type", "Category"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# Load data into session state to keep it across reruns
if 'data' not in st.session_state:
    st.session_state.data = load_data()

# Custom CSS for extra styling
st.markdown("""
<style>
    /* Add some extra margin to top of main container */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Make metrics look more premium */
    div[data-testid="stMetricValue"] {
        font-size: 2.5rem;
        font-weight: 800;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 1.1rem;
        font-weight: 600;
        color: #aaaaaa;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------
# Sidebar: Add Transaction
# ----------------------------------------
st.sidebar.header("Add New Transaction")
st.sidebar.markdown("---")

with st.sidebar.form("add_transaction_form", clear_on_submit=True):
    date = st.date_input("Date", value=datetime.today())
    description = st.text_input("Description", placeholder="e.g., Lunch at Cafeteria")
    amount = st.number_input("Amount (₹)", min_value=0.01, step=0.01, format="%.2f")
    type_trans = st.selectbox("Type", options=["Expense", "Income"])
    
    # Categories change based on type
    expense_categories = ["Food", "Transport", "Education", "Entertainment", "Utilities", "Other"]
    income_categories = ["Allowance", "Salary", "Freelance", "Gift", "Other"]
    
    category = st.selectbox("Category", options=expense_categories + income_categories)

    submit = st.form_submit_button("Add Transaction ➕", use_container_width=True)

    if submit:
        if not description:
            st.error("Please enter a description.")
        else:
            # Validate category against type to keep data clean, but allow cross-selection just in case
            
            new_row = pd.DataFrame([{
                "Date": pd.to_datetime(date),
                "Description": description,
                "Amount": amount,
                "Type": type_trans,
                "Category": category
            }])
            
            st.session_state.data = pd.concat([st.session_state.data, new_row], ignore_index=True)
            save_data(st.session_state.data)
            st.success("Transaction Added Successfully!")

# ----------------------------------------
# Main Dashboard
# ----------------------------------------
st.title("💸 Student Expense Analyser")
st.markdown("Track your spending, analyze your habits, and save money! 🚀")
st.markdown("---")

df = st.session_state.data

if df.empty:
    st.info("No transactions found. Add a transaction from the sidebar to get started!")
else:
    # Calculate metrics
    total_income = df[df['Type'] == 'Income']['Amount'].sum()
    total_expense = df[df['Type'] == 'Expense']['Amount'].sum()
    balance = total_income - total_expense

    # Display Metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Total Balance", value=f"₹{balance:,.2f}", delta=f"₹{balance:,.2f}" if balance >= 0 else f"-₹{abs(balance):,.2f}")
    with col2:
        st.metric(label="Total Income 📈", value=f"₹{total_income:,.2f}")
    with col3:
        st.metric(label="Total Expense 📉", value=f"₹{total_expense:,.2f}", delta=f"-₹{total_expense:,.2f}", delta_color="inverse")

    st.markdown("---")

    # Charts Section
    st.header("📊 Analytics")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        st.subheader("Expenses by Category")
        expense_df = df[df['Type'] == 'Expense']
        if not expense_df.empty:
            # Aggregate by category
            cat_expense = expense_df.groupby('Category')['Amount'].sum().reset_index()
            fig_pie = px.pie(cat_expense, values='Amount', names='Category', hole=0.4, 
                             color_discrete_sequence=px.colors.sequential.Purp)
            fig_pie.update_layout(margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No expense data available for chart.")
            
    with chart_col2:
        st.subheader("Income vs Expenses Over Time")
        if not df.empty:
            # Group by Date and Type
            time_df = df.groupby(['Date', 'Type'])['Amount'].sum().reset_index()
            
            # Use bar chart
            fig_bar = px.bar(time_df, x='Date', y='Amount', color='Type', barmode='group',
                             color_discrete_map={"Income": "#00CC96", "Expense": "#EF553B"})
            fig_bar.update_layout(margin=dict(t=0, b=0, l=0, r=0), xaxis_title="", yaxis_title="Amount (₹)")
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Not enough data to display timeline.")

    st.markdown("---")
    
    # Recent Transactions Table
    st.header("📝 Recent Transactions")
    
    # Sort by date descending
    display_df = df.sort_values(by='Date', ascending=False).copy()
    display_df['Date'] = display_df['Date'].dt.strftime('%Y-%m-%d')
    
    # Style the dataframe: green for income, red for expense amount
    def color_amount(row):
        color = '#00CC96' if row['Type'] == 'Income' else '#EF553B'
        return [f'color: {color}' if col == 'Amount' else '' for col in row.index]

    styled_df = display_df.style.apply(color_amount, axis=1).format({'Amount': "₹{:,.2f}"})
    
    st.dataframe(styled_df, use_container_width=True, hide_index=True)
