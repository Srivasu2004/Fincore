import streamlit as st
import requests
import uuid

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FinCore",
    page_icon="💳",
    layout="wide"
)

API_URL = st.sidebar.text_input(
    "Backend API URL",
    "http://127.0.0.1:8000"
)

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None


# ==========================================
# API HELPER
# ==========================================

def api_request(method, endpoint, **kwargs):

    headers = kwargs.pop("headers", {})

    if st.session_state.token:
        headers["Authorization"] = (
            f"Bearer {st.session_state.token}"
        )

    try:

        response = requests.request(
            method,
            API_URL + endpoint,
            headers=headers,
            timeout=10,
            **kwargs
        )

        try:
            result = response.json()
        except ValueError:
            result = {"detail": "Invalid server response"}

        if response.status_code >= 400:

            st.error(
                result.get("detail", "Request failed")
            )

            return None

        return result

    except requests.RequestException:

        st.error(
            "Unable to connect to FinCore backend."
        )

        return None


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("💳 FinCore")

st.sidebar.caption(
    "Digital Wallet & Payment Platform"
)

st.sidebar.warning(
    "SIMULATION ONLY – No real money"
)

menu = st.sidebar.radio(

    "Navigation",

    [

        "Home",

        "Register",

        "Login",

        "Dashboard",

        "Wallet",

        "Beneficiaries",

        "Transfers",

        "Statements",

        "Disputes"

    ]

)


# ==========================================
# HOME PAGE
# ==========================================

if menu == "Home":

    st.title("Welcome to FinCore")

    st.subheader(
        "Digital Wallet & Ledger Platform"
    )

    st.write(
        "Manage simulated digital funds, "
        "beneficiaries and transactions."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Platform",
        "FinTech"
    )

    col2.metric(
        "Backend",
        "FastAPI"
    )

    col3.metric(
        "Database",
        "SQLite"
    )

    st.info(
        "Register an account and log in "
        "to access your digital wallet."
    )


# ==========================================
# REGISTER PAGE
# ==========================================

elif menu == "Register":

    st.title("Create Your Account")

    with st.form("register_form"):

        name = st.text_input(
            "Full Name"
        )

        email = st.text_input(
            "Email Address"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        submit = st.form_submit_button(
            "Create Account"
        )

    if submit:

        result = api_request(

            "POST",

            "/auth/register",

            json={

                "name": name,

                "email": email,

                "password": password

            }

        )

        if result:

            st.success(
                "Registration completed successfully!"
            )


# ==========================================
# LOGIN PAGE
# ==========================================

elif menu == "Login":

    st.title("Customer Login")

    email = st.text_input(
        "Email"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        result = api_request(

            "POST",

            "/auth/login",

            json={

                "email": email,

                "password": password

            }

        )

        if result:

            st.session_state.token = (
                result["access_token"]
            )

            st.session_state.user = (
                result["user"]
            )

            st.success(
                f"Welcome {result['user']['name']}!"
            )

            st.rerun()


# ==========================================
# DASHBOARD
# ==========================================

elif menu == "Dashboard":

    st.title("Customer Dashboard")

    if not st.session_state.token:

        st.warning(
            "Please log in first."
        )

    else:

        user = api_request(
            "GET",
            "/me"
        )

        wallet = api_request(
            "GET",
            "/wallet"
        )

        if user and wallet:

            st.subheader(
                f"Welcome, {user['name']}"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Wallet Balance",
                f"₹ {wallet['balance']}"
            )

            col2.metric(
                "Currency",
                wallet["currency"]
            )

            col3.metric(
                "Account Status",
                "Active"
            )

            st.caption(
                "All displayed funds are simulated."
            )


# ==========================================
# WALLET PAGE
# ==========================================

elif menu == "Wallet":

    st.title("My Digital Wallet")

    if not st.session_state.token:

        st.warning("Please log in.")

    else:

        if st.button("Refresh Wallet"):

            result = api_request(
                "GET",
                "/wallet"
            )

            if result:

                st.metric(
                    "Available Balance",
                    f"₹ {result['balance']}"
                )

        st.divider()

        st.subheader(
            "Add Simulated Money"
        )

        amount = st.number_input(
            "Amount (INR)",
            min_value=0.01,
            value=100.00
        )

        if st.button("Add Money"):

            result = api_request(

                "POST",

                "/wallet/topup",

                json={
                    "amount": str(amount)
                }

            )

            if result:

                st.success(
                    f"New Balance: ₹{result['new_balance']}"
                )


# ==========================================
# BENEFICIARY PAGE
# ==========================================

elif menu == "Beneficiaries":

    st.title("Beneficiary Management")

    if not st.session_state.token:

        st.warning("Please log in.")

    else:

        st.subheader("Add New Beneficiary")

        email = st.text_input(
            "Registered Customer Email"
        )

        nickname = st.text_input(
            "Beneficiary Nickname"
        )

        if st.button("Add Beneficiary"):

            result = api_request(

                "POST",

                "/beneficiaries",

                json={

                    "email": email,

                    "nickname": nickname

                }

            )

            if result:

                st.success(
                    f"Beneficiary ID: {result['beneficiary_id']}"
                )

        st.divider()

        if st.button("View Beneficiaries"):

            result = api_request(
                "GET",
                "/beneficiaries"
            )

            if result:

                st.dataframe(
                    result,
                    use_container_width=True
                )


# ==========================================
# TRANSFER PAGE
# ==========================================

elif menu == "Transfers":

    st.title("Money Transfer")

    if not st.session_state.token:

        st.warning("Please log in.")

    else:

        beneficiary_id = st.number_input(
            "Beneficiary ID",
            min_value=1,
            step=1
        )

        amount = st.number_input(
            "Transfer Amount",
            min_value=0.01,
            value=50.00
        )

        idempotency_key = st.text_input(
            "Transaction Request Key",
            value=str(uuid.uuid4())
        )

        if st.button("Transfer Money"):

            result = api_request(

                "POST",

                "/transfers",

                json={

                    "beneficiary_id": int(
                        beneficiary_id
                    ),

                    "amount": str(amount),

                    "idempotency_key": idempotency_key

                }

            )

            if result:

                st.success(
                    "Transfer completed successfully."
                )

                st.json(result)


# ==========================================
# STATEMENTS PAGE
# ==========================================

elif menu == "Statements":

    st.title("Account Statements")

    if not st.session_state.token:

        st.warning("Please log in.")

    else:

        if st.button("View Statement"):

            result = api_request(
                "GET",
                "/statements"
            )

            if result:

                st.metric(
                    "Current Balance",
                    f"₹{result['balance']}"
                )

                st.dataframe(
                    result["entries"],
                    use_container_width=True
                )

        if st.button("Transaction History"):

            result = api_request(
                "GET",
                "/transfers"
            )

            if result:

                st.dataframe(
                    result,
                    use_container_width=True
                )


# ==========================================
# DISPUTES PAGE
# ==========================================

elif menu == "Disputes":

    st.title("Raise a Dispute")

    if not st.session_state.token:

        st.warning("Please log in.")

    else:

        transfer_id = st.number_input(
            "Transfer ID",
            min_value=1,
            step=1
        )

        reason = st.text_area(
            "Describe Your Issue"
        )

        if st.button("Submit Dispute"):

            result = api_request(

                "POST",

                "/disputes",

                json={

                    "transfer_id": int(
                        transfer_id
                    ),

                    "reason": reason

                }

            )

            if result:

                st.success(
                    f"Dispute ID: {result['dispute_id']}"
                )

        if st.button("View My Disputes"):

            result = api_request(
                "GET",
                "/disputes"
            )

            if result:

                st.dataframe(
                    result,
                    use_container_width=True
                )


# ==========================================
# LOGOUT
# ==========================================

st.sidebar.divider()

if st.sidebar.button("Logout"):

    st.session_state.token = None

    st.session_state.user = None

    st.rerun()