import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime
from dotenv import load_dotenv
from google import genai

# Configuration
load_dotenv()

st.set_page_config(
    page_title="AI Business Tool",
    page_icon="💼",
    layout="wide"
)

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

client = genai.Client(api_key=API_KEY) if API_KEY else None


# AI ENGINE
def ask_ai(prompt):

    if not client:
        return "Gemini API key is missing. Check your .env file."

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text or "AI returned an empty response."

    except Exception as e:
        return f"AI Error: {e}"


# DATABASE INITIALIZATION
def initialize_data():

    if not os.path.exists("Products.csv"):
        pd.DataFrame([
            ["P001", "Amethyst Bracelet", 499, 20],
            ["P002", "Rose Quartz Bracelet", 399, 15],
            ["P003", "Green Aventurine Bowl", 899, 10],
            ["P004", "Crystal Pyramid", 599, 12],
            ["P005", "Clear Quartz Pendant", 299, 25]
        ], columns=["ID", "Product", "Price", "Stock"]).to_csv(
            "Products.csv", index=False
        )

    if not os.path.exists("Customers.csv"):
        pd.DataFrame(
            columns=["Name", "Message", "Category", "Date"]
        ).to_csv("Customers.csv", index=False)

    if not os.path.exists("Sales.csv"):
        pd.DataFrame([
            ["Amethyst Bracelet", 499, 5, 2495],
            ["Rose Quartz Bracelet", 399, 3, 1197],
            ["Crystal Pyramid", 599, 4, 2396],
            ["Clear Quartz Pendant", 299, 6, 1794]
        ], columns=["Product", "Price", "Quantity", "Revenue"]).to_csv(
            "Sales.csv", index=False
        )


initialize_data()


# SIDEBAR
st.sidebar.title("💼 AI Business Tool")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "AI Business Assistant",
        "Customer Support",
        "Product Management",
        "Sales Analysis",
        "Customer Records",
        "Follow-up Manager"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("AI Powered Business Management System")


# DASHBOARD
if page == "Dashboard":

    st.title("💼 Business Dashboard")
    st.write("Welcome to your AI-powered business management system.")

    products = pd.read_csv("Products.csv")
    customers = pd.read_csv("Customers.csv")
    sales = pd.read_csv("Sales.csv")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Products", len(products))
    col2.metric("Total Customers", len(customers))
    col3.metric("Total Sales", int(sales["Quantity"].sum()))
    col4.metric("Total Revenue", f"₹{sales['Revenue'].sum():,.0f}")

    st.subheader("📊 Sales Overview")

    fig, ax = plt.subplots()
    ax.bar(sales["Product"], sales["Revenue"])
    ax.set_ylabel("Revenue (₹)")
    plt.xticks(rotation=25, ha="right")
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("📦 Product Inventory")
    st.dataframe(products, use_container_width=True)


# AI BUSINESS ASSISTANT
elif page == "AI Business Assistant":

    st.title("🤖 AI Business Assistant")
    st.write("Ask AI anything about business management.")

    question = st.text_area(
        "Enter your business question",
        placeholder="How can I increase my business sales?"
    )

    if st.button("Generate AI Answer"):

        if question.strip():

            with st.spinner("AI is thinking..."):
                answer = ask_ai(
                    "You are an experienced business consultant. "
                    "Give practical and accurate business advice.\n\n"
                    + question
                )

            st.subheader("AI Response")
            st.write(answer)

        else:
            st.warning("Please enter a question.")


# CUSTOMER SUPPORT
elif page == "Customer Support":

    st.title("💬 AI Customer Support")

    customer = st.text_input("Customer Name")
    message = st.text_area("Customer Message")

    if st.button("Process Customer Message"):

        if message.strip():

            prompt = f"""
            Analyze this customer message:

            {message}

            Return:
            1. Category: Order, Refund, Product Price,
               Complaint or Other.
            2. Customer intent.
            3. A professional customer reply.

            Never invent prices, order details or refund approvals.
            """

            with st.spinner("Analyzing message..."):
                answer = ask_ai(prompt)

            st.subheader("AI Analysis")
            st.write(answer)

            new_record = pd.DataFrame([{
                "Name": customer or "Unknown",
                "Message": message,
                "Category": "AI Classified",
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M")
            }])

            new_record.to_csv(
                "Customers.csv",
                mode="a",
                header=False,
                index=False
            )

            st.success("Customer message saved successfully!")

        else:
            st.warning("Please enter a customer message.")


# PRODUCT MANAGEMENT
elif page == "Product Management":

    st.title("📦 Product Management")

    products = pd.read_csv("Products.csv")

    st.dataframe(products, use_container_width=True)

    st.subheader("Add New Product")

    with st.form("add_product"):

        product_id = st.text_input("Product ID")
        name = st.text_input("Product Name")
        price = st.number_input("Price (₹)", min_value=0.0)
        stock = st.number_input("Stock Quantity", min_value=0, step=1)

        submitted = st.form_submit_button("Add Product")

        if submitted:

            if product_id and name and price > 0:

                if product_id in products["ID"].astype(str).values:
                    st.error("Product ID already exists.")

                else:

                    new_product = pd.DataFrame([{
                        "ID": product_id,
                        "Product": name,
                        "Price": price,
                        "Stock": stock
                    }])

                    updated = pd.concat(
                        [products, new_product],
                        ignore_index=True
                    )

                    updated.to_csv("Products.csv", index=False)

                    st.success("Product added successfully!")
                    st.rerun()

            else:
                st.warning("Enter valid product details.")

    st.subheader("🔍 Smart Product Search")

    search = st.text_input("Search products")

    if search:

        results = products[
            products["Product"].str.contains(
                search, case=False, na=False
            )
        ]

        st.dataframe(results, use_container_width=True)


# SALES ANALYSIS
elif page == "Sales Analysis":

    st.title("📈 AI Sales Analysis")

    sales = pd.read_csv("Sales.csv")

    st.dataframe(sales, use_container_width=True)

    revenue = sales["Revenue"].sum()
    quantity = sales["Quantity"].sum()

    col1, col2 = st.columns(2)

    col1.metric("Total Revenue", f"₹{revenue:,.2f}")
    col2.metric("Units Sold", int(quantity))

    fig, ax = plt.subplots()

    ax.bar(sales["Product"], sales["Revenue"])
    ax.set_title("Product Revenue")
    ax.set_ylabel("Revenue (₹)")
    plt.xticks(rotation=25, ha="right")

    st.pyplot(fig)
    plt.close(fig)

    if st.button("Generate AI Sales Report"):

        report = ask_ai(f"""
        Analyze this sales data:

        {sales.to_string(index=False)}

        Total Revenue: ₹{revenue}
        Total Units Sold: {quantity}

        Provide business performance, best-selling product,
        revenue analysis and three improvement suggestions.
        Use only the supplied data.
        """)

        st.subheader("AI Sales Report")
        st.write(report)


# CUSTOMER RECORDS
elif page == "Customer Records":

    st.title("👥 Customer Records")

    customers = pd.read_csv("Customers.csv")

    st.metric("Total Customer Messages", len(customers))

    st.dataframe(customers, use_container_width=True)

    if not customers.empty:

        st.download_button(
            "Download Customer Records",
            customers.to_csv(index=False),
            "Customer_Records.csv",
            "text/csv"
        )

    else:
        st.info("No customer records available.")


# FOLLOW-UP MANAGER
elif page == "Follow-up Manager":

    st.title("📌 Automated Follow-up Manager")

    customers = pd.read_csv("Customers.csv")

    if customers.empty:

        st.info("No customer messages available yet.")

    else:

        keywords = [
            "refund", "return", "order",
            "complaint", "problem", "issue",
            "not received", "not delivered"
        ]

        pattern = "|".join(keywords)

        followups = customers[
            customers["Message"].str.contains(
                pattern,
                case=False,
                na=False
            )
        ]

        st.metric(
            "Customers Requiring Follow-up",
            len(followups)
        )

        if not followups.empty:

            st.subheader("📋 Follow-up Tasks")

            for index, row in followups.iterrows():

                with st.expander(
                    f"Customer: {row['Name']} | {row['Date']}"
                ):

                    st.write("Customer Message:")
                    st.write(row["Message"])

                    if st.button(
                        "Generate Follow-up Reply",
                        key=f"followup_{index}"
                    ):

                        with st.spinner("Generating reply..."):

                            reply = ask_ai(
                                "Write a professional customer "
                                "follow-up message for this request. "
                                "Do not invent order or refund details:\n"
                                + str(row["Message"])
                            )

                        st.write(reply)

        else:

            st.success("No follow-ups detected.")


st.sidebar.markdown("---")
st.sidebar.success("System Running") 