import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
from database import (
    add_family_member, get_family_members, update_family_member, delete_family_member,
    calculate_total_income, add_expense, get_expenses, update_expense, delete_expense
)
from signup import signup
from login import login

st.markdown("<h1 style='text-align: center;'>Expense Tracker</h1>", unsafe_allow_html=True)

# ✅ Initialize session state for menu if not set
if "menu" not in st.session_state:
    st.session_state.menu = "🏠 Family Members"  # Default to Family Members section

# Sidebar Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Sign Up", "Login", "Family Members", "Add Expense", "Overview", "Distribution"])

# ✅ Update `st.session_state.menu` whenever `page` changes
st.session_state.menu = page

# ✅ Load the correct section based on login state

if page == "Sign Up":
    signup()
elif page == "Login":
    login()
elif "logged_in" in st.session_state and st.session_state["logged_in"]:
    st.title("Welcome to My Expense Tracker!")
    st.write(f"Logged in as: {st.session_state['username']}")

    # ✅ Display the selected section dynamically
    if st.session_state.menu == "Family Members":
        st.header("🏠 Family Members")
        family_members = get_family_members()

        member_name = st.text_input("Member Name")
        earning_status = st.checkbox("Earning Member?")
        income = st.number_input("Income (₹)", min_value=0, format="%d") if earning_status else 0

        if st.button("Add Member"):
            if member_name:
                add_family_member(member_name, int(earning_status), income)
                st.success(f"Added {member_name} with income ₹{income}")
                st.rerun()
            else:
                st.warning("Please enter a member name.")

        if family_members:
            st.write("### Family Members List")
            for member in family_members:
                with st.expander(f"{member[1]} ({'Earning' if member[2] else 'Non-Earning'}) - ₹{member[3]}"):
                    new_name = st.text_input("Edit Name", member[1], key=f"edit_name_{member[0]}")
                    new_earning_status = st.checkbox("Earning?", bool(member[2]), key=f"edit_status_{member[0]}")
                    new_income = st.number_input("Edit Income", value=float(member[3]), min_value=0.0, key=f"edit_income_{member[0]}")

                    if st.button("Update", key=f"update_{member[0]}"):
                        update_family_member(member[0], new_name, int(new_earning_status), new_income)
                        st.success("Member updated successfully!")
                        st.rerun()

                    if st.button("Delete", key=f"delete_{member[0]}"):
                        delete_family_member(member[0])
                        st.success("Member deleted successfully!")
                        st.rerun()

    elif st.session_state.menu == "Add Expense":
        st.header("📝 Add an Expense")
        expense_category = st.selectbox("Category", ["Housing", "Food", "Transport", "Entertainment", "Medical", "Miscellaneous"])
        expense_description = st.text_input("Description")
        expense_amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
        expense_date = st.date_input("Date", value=date.today())

        if st.button("Add Expense"):
            if expense_description and expense_amount > 0:
                add_expense(expense_category, expense_description, expense_amount, str(expense_date))
                st.success(f"Added: {expense_description} (₹{expense_amount}) under {expense_category} on {expense_date}")
                st.rerun()
            else:
                st.warning("Please enter valid expense details.")

        expenses = get_expenses()  # Fetch expenses from database

        if expenses:  # Ensure there's data before displaying
            st.write("### Expense List")
            
            for exp in expenses:
                exp_id = exp[0]  # Assuming expense format: (id, category, description, amount, date)
                category = exp[1]
                description = exp[2]
                amount = exp[3]
                date = exp[4]

                with st.expander(f"{category} - ₹{amount} on {date}"):
                    new_category = st.selectbox(
                        "Category", 
                        ["Housing", "Food", "Transport", "Entertainment", "Medical", "Miscellaneous"],
                        index=["Housing", "Food", "Transport", "Entertainment", "Medical", "Miscellaneous"].index(category),
                        key=f"edit_cat_{exp_id}"
                    )
                    new_desc = st.text_input("Description", description, key=f"edit_desc_{exp_id}")
                    new_amount = st.number_input("Amount (₹)", value=float(amount), min_value=0.0, key=f"edit_amt_{exp_id}")
                    new_date = st.date_input("Date", pd.to_datetime(date), key=f"edit_date_{exp_id}")

                    if st.button("Update", key=f"update_exp_{exp_id}"):
                        update_expense(exp_id, new_category, new_desc, new_amount, str(new_date))
                        st.success("Expense updated successfully!")
                        st.rerun()

                    if st.button("Delete", key=f"delete_exp_{exp_id}"):
                        delete_expense(exp_id)
                        st.success("Expense deleted successfully!")
                        st.rerun()

    elif st.session_state.menu == "Overview":
        st.header("📊 Expense Overview")
        expenses = get_expenses()
        total_income = calculate_total_income()
        total_expenses = sum(exp[3] for exp in expenses) if expenses else 0
        remaining_balance = total_income - total_expenses

        st.write("### Financial Summary")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Income", f"₹{total_income}")
        col2.metric("Total Expenses", f"₹{total_expenses}")
        col3.metric("Remaining Balance", f"₹{remaining_balance}")

        if expenses:
            df = pd.DataFrame(expenses, columns=["ID", "Category", "Description", "Amount", "Date"])
            st.dataframe(df.drop(columns=["ID"]), use_container_width=True)
        else:
            st.info("No expenses added yet.")

    elif st.session_state.menu == "Distribution":
        st.header("📊 Expense Distribution")
        expenses = get_expenses()
        if expenses:
            df = pd.DataFrame(expenses, columns=["ID", "Category", "Description", "Amount", "Date"])
            df["Date"] = pd.to_datetime(df["Date"])

            # Select month for filtering
            df["Year"] = df["Date"].dt.year
            df["Month"] = df["Date"].dt.month
            unique_years = df["Year"].unique()
            selected_year = st.selectbox("Select Year", unique_years, index=len(unique_years)-1)
            month_names = {1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June", 7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"}
            df["Month Name"] = df["Month"].map(month_names)
            unique_months = df[df["Year"] == selected_year]["Month Name"].unique()
            selected_month = st.selectbox("Select Month", unique_months, index=len(unique_months)-1)
            selected_month_num = {v: k for k, v in month_names.items()}[selected_month]
            
            # Filter expenses for selected month
            df_filtered = df[(df["Year"] == selected_year) & (df["Month"] == selected_month_num)]
            
            if not df_filtered.empty:
                fig, ax = plt.subplots(figsize=(10, 5))
                
                for category in df_filtered["Category"].unique():
                    category_data = df_filtered[df_filtered["Category"] == category]
                    bars = ax.bar(category_data["Date"].dt.strftime('%Y-%m-%d'), category_data["Amount"], label=category)
                    
                    # Add category labels on top of bars
                    for bar in bars:
                        height = bar.get_height()
                        if height > 0:
                            ax.text(bar.get_x() + bar.get_width()/2, height + 0.5, category, ha='center', va='bottom', fontsize=9, color='black')
                
                ax.set_xlabel("Date")
                ax.set_ylabel("Amount (₹)")
                ax.set_title(f"Expense Distribution for {selected_month} {selected_year}")
                ax.tick_params(axis='x', rotation=45)
                
                st.pyplot(fig)
            else:
                st.info("No expenses recorded for the selected month.")
        else:
            st.info("No expenses added yet.")
