import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import os
import random
import hashlib
from datetime import datetime

from dfa_engine import BankingDFA


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="SecureBank DFA",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #0b1220;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #111c30;
}

h1, h2, h3 {
    color: #00d4aa;
}

.metric-card {
    background: #17263d;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #263b56;
    text-align: center;
}

.stButton button {
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# FILE PATHS
# =====================================================

DATA_DIR = "data"

USER_FILE = os.path.join(DATA_DIR, "demo_users.json")

HISTORY_FILE = os.path.join(
    DATA_DIR, "authentication_history.csv"
)

os.makedirs(DATA_DIR, exist_ok=True)


# =====================================================
# USER DATA MANAGEMENT
# =====================================================

def load_users():

    if not os.path.exists(USER_FILE):
        with open(USER_FILE, "w") as file:
            json.dump({}, file)

    try:
        with open(USER_FILE, "r") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return {}


def save_users(users):

    with open(USER_FILE, "w") as file:
        json.dump(users, file, indent=4)


# =====================================================
# PASSWORD MANAGEMENT
# =====================================================

def hash_password(password):

    return hashlib.sha256(
        password.encode()
    ).hexdigest()


def verify_password(password, stored_hash):

    return hash_password(password) == stored_hash


# =====================================================
# AUTHENTICATION HISTORY
# =====================================================

def save_authentication_history(record):

    columns = [
        "Username",
        "Status",
        "Time"
    ]

    file_exists = os.path.exists(HISTORY_FILE)

    write_header = (
        not file_exists
        or os.path.getsize(HISTORY_FILE) == 0
    )

    pd.DataFrame(
        [record],
        columns=columns
    ).to_csv(
        HISTORY_FILE,
        mode="a",
        header=write_header,
        index=False
    )


def load_authentication_history():

    if not os.path.exists(HISTORY_FILE):
        return []

    try:

        df = pd.read_csv(HISTORY_FILE)

        return df.to_dict("records")

    except (pd.errors.EmptyDataError, OSError):

        return []


def record_authentication(username, status):

    record = {
        "Username": username,
        "Status": status,
        "Time": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }

    save_authentication_history(record)

    st.session_state.history.append(record)


# =====================================================
# SESSION INITIALIZATION
# =====================================================

defaults = {

    "users": load_users(),

    "history": load_authentication_history(),

    "authenticated": False,

    "current_user": None,

    "otp": None,

    "login_username": None,

    "dfa_history": [],

    "login_stage": "credentials"

}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# =====================================================
# DFA INITIALIZATION
# =====================================================

dfa = BankingDFA()


# =====================================================
# HEADER
# =====================================================

st.markdown(
    "<h1 style='text-align:center;'>🏦 SECUREBANK DFA</h1>",
    unsafe_allow_html=True
)

st.markdown(
    """
    <p style='text-align:center;color:#9db0ca;'>
    MULTI-FACTOR AUTHENTICATION SYSTEM
    USING DETERMINISTIC FINITE AUTOMATA
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()


# =====================================================
# NAVIGATION
# =====================================================

st.sidebar.title("🏦 SecureBank")

st.sidebar.caption("DFA Authentication Platform")

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "User Registration",
        "Secure Login",
        "DFA State Diagram",
        "Transition Table",
        "DFA Simulator",
        "Testing Laboratory",
        "Analytics",
        "About Project"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "FLAT Academic Project\n\n"
    "Finite Language and Automata Theory"
)


# =====================================================
# DASHBOARD
# =====================================================

if menu == "Dashboard":

    st.title("Dashboard Overview")

    users = st.session_state.users

    history = st.session_state.history

    total_users = len(users)

    successful = sum(
        1 for item in history
        if item["Status"] == "Successful"
    )

    failed = sum(
        1 for item in history
        if item["Status"] == "Failed"
    )

    locked = sum(
        1 for user in users.values()
        if user.get("locked", False)
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Registered Users", total_users)

    col2.metric("Successful Logins", successful)

    col3.metric("Failed Logins", failed)

    col4.metric("Locked Accounts", locked)

    st.divider()

    st.subheader("Authentication Workflow")

    steps = [
        ("q0", "Initial"),
        ("q1", "Username"),
        ("q2", "Password"),
        ("q3", "OTP Generated"),
        ("q4", "OTP Verified"),
        ("q5", "Accepted")
    ]

    cols = st.columns(6)

    for i, (state, description) in enumerate(steps):

        with cols[i]:

            st.markdown(
                f"""
                <div class="metric-card">
                    <h2>{state}</h2>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    st.subheader("Project Overview")

    st.write("""
    SecureBank demonstrates the application of
    Deterministic Finite Automata in banking security.

    The system performs multiple authentication stages:

    1. Username verification.
    2. Password verification.
    3. OTP generation.
    4. OTP verification.
    5. Authentication decision.

    Successful authentication reaches accepting state q5.
    """)


# =====================================================
# USER REGISTRATION
# =====================================================

elif menu == "User Registration":

    st.title("👤 User Registration")

    st.write("Create a new demo banking account.")

    with st.form("registration_form"):

        username = st.text_input("Username")

        full_name = st.text_input("Full Name")

        password = st.text_input(
            "Create Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Create Account",
            use_container_width=True
        )

        if submitted:

            users = st.session_state.users

            if not username or not full_name or not password:

                st.error("Please fill all fields.")

            elif len(username) < 4:

                st.error("Username must have 4 characters.")

            elif len(password) < 6:

                st.error("Password must have 6 characters.")

            elif password != confirm_password:

                st.error("Passwords do not match.")

            elif username in users:

                st.error("Username already exists.")

            else:

                users[username] = {

                    "name": full_name,

                    "password": hash_password(password),

                    "failed_attempts": 0,

                    "locked": False

                }

                save_users(users)

                st.success(
                    "Banking account created successfully!"
                )


# =====================================================
# SECURE LOGIN
# =====================================================

elif menu == "Secure Login":

    st.title("🔐 Multi-Factor Authentication")

    if st.session_state.authenticated:

        username = st.session_state.current_user

        st.success(
            f"Welcome, {st.session_state.users[username]['name']}!"
        )

        st.subheader("Authentication Successful")

        st.success("DFA reached accepting state q5.")

        if st.button("Logout"):

            st.session_state.authenticated = False

            st.session_state.current_user = None

            st.session_state.otp = None

            st.session_state.login_username = None

            st.session_state.login_stage = "credentials"

            st.session_state.dfa_history = []

            st.rerun()

    else:

        # STAGE 1: CREDENTIALS

        if st.session_state.login_stage == "credentials":

            st.subheader("Stage 1: Credential Verification")

            with st.form("login_form"):

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                submit = st.form_submit_button(
                    "Verify Credentials",
                    use_container_width=True
                )

                if submit:

                    users = st.session_state.users

                    if username not in users:

                        st.error("Invalid username.")

                        st.session_state.dfa_history = [
                            "q0", "q6"
                        ]

                        record_authentication(
                            username, "Failed"
                        )

                    else:

                        user = users[username]

                        if user.get("locked", False):

                            st.error("Account is locked.")

                        elif verify_password(
                            password,
                            user["password"]
                        ):

                            user["failed_attempts"] = 0

                            st.session_state.login_username = username

                            st.session_state.otp = str(
                                random.randint(100000, 999999)
                            )

                            st.session_state.login_stage = "otp"

                            st.session_state.dfa_history = [
                                "q0", "q1", "q2", "q3"
                            ]

                            save_users(users)

                            st.success(
                                "Credentials verified successfully!"
                            )

                            st.rerun()

                        else:

                            user["failed_attempts"] = (
                                user.get("failed_attempts", 0) + 1
                            )

                            if user["failed_attempts"] >= 3:

                                user["locked"] = True

                                st.session_state.dfa_history = [
                                    "q0", "q1", "q6", "q7"
                                ]

                                st.error(
                                    "Account locked after 3 failed attempts."
                                )

                            else:

                                st.session_state.dfa_history = [
                                    "q0", "q1", "q6"
                                ]

                                st.error(
                                    f"Incorrect password. "
                                    f"Attempts remaining: "
                                    f"{3 - user['failed_attempts']}"
                                )

                            save_users(users)

                            record_authentication(
                                username, "Failed"
                            )

        # STAGE 2: OTP

        elif st.session_state.login_stage == "otp":

            st.subheader("Stage 2: OTP Verification")

            st.info(
                f"Demo OTP: {st.session_state.otp}"
            )

            st.caption(
                "OTP is displayed locally for academic demonstration."
            )

            with st.form("otp_form"):

                entered_otp = st.text_input(
                    "Enter 6-digit OTP",
                    max_chars=6
                )

                verify = st.form_submit_button(
                    "Verify OTP",
                    use_container_width=True
                )

                if verify:

                    username = st.session_state.login_username

                    user = st.session_state.users[username]

                    if entered_otp == st.session_state.otp:

                        user["failed_attempts"] = 0

                        st.session_state.authenticated = True

                        st.session_state.current_user = username

                        st.session_state.dfa_history = [
                            "q0",
                            "q1",
                            "q2",
                            "q3",
                            "q4",
                            "q5"
                        ]

                        st.session_state.otp = None

                        st.session_state.login_stage = "credentials"

                        save_users(
                            st.session_state.users
                        )

                        record_authentication(
                            username, "Successful"
                        )

                        st.success(
                            "Authentication Successful!"
                        )

                        st.rerun()

                    else:

                        user["failed_attempts"] = (
                            user.get("failed_attempts", 0) + 1
                        )

                        st.session_state.dfa_history = [
                            "q0",
                            "q1",
                            "q2",
                            "q3",
                            "q6"
                        ]

                        record_authentication(
                            username, "Failed"
                        )

                        if user["failed_attempts"] >= 3:

                            user["locked"] = True

                            st.session_state.dfa_history.append("q7")

                            st.session_state.otp = None

                            st.session_state.login_stage = "credentials"

                            st.error(
                                "Account locked after repeated failures."
                            )

                        else:

                            st.error(
                                f"Incorrect OTP. Attempts remaining: "
                                f"{3 - user['failed_attempts']}"
                            )

                        save_users(
                            st.session_state.users
                        )

    if st.session_state.dfa_history:

        st.divider()

        st.subheader("Live DFA Execution")

        st.code(
            " → ".join(st.session_state.dfa_history)
        )

        st.write(
            "Current State:",
            st.session_state.dfa_history[-1]
        )


# =====================================================
# DFA STATE DIAGRAM
# =====================================================

elif menu == "DFA State Diagram":

    st.title("DFA State Transition Diagram")

    nodes = {

        "q0": (0, 2),
        "q1": (2, 2),
        "q2": (4, 2),
        "q3": (6, 2),
        "q4": (8, 2),
        "q5": (10, 2),
        "q6": (4, 0),
        "q7": (7, 0)

    }

    labels = {

        "q0": "q0\nInitial",
        "q1": "q1\nUsername",
        "q2": "q2\nPassword",
        "q3": "q3\nOTP Generated",
        "q4": "q4\nOTP Verified",
        "q5": "q5\nACCEPTED",
        "q6": "q6\nRejected",
        "q7": "q7\nLocked"

    }

    edges = [

        ("q0", "q1", "Username valid"),
        ("q1", "q2", "Password valid"),
        ("q2", "q3", "Generate OTP"),
        ("q3", "q4", "OTP valid"),
        ("q4", "q5", "Complete"),
        ("q0", "q6", "Invalid"),
        ("q1", "q6", "Invalid"),
        ("q2", "q6", "Invalid"),
        ("q3", "q6", "Invalid"),
        ("q6", "q7", "3 failures")

    ]

    fig = go.Figure()

    for source, target, label in edges:

        x1, y1 = nodes[source]

        x2, y2 = nodes[target]

        fig.add_annotation(
            x=x2,
            y=y2,
            ax=x1,
            ay=y1,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowwidth=2,
            arrowcolor="#00d4aa"
        )

        fig.add_annotation(
            x=(x1+x2)/2,
            y=(y1+y2)/2 + 0.2,
            text=label,
            showarrow=False,
            font=dict(color="white", size=10)
        )

    for state, (x, y) in nodes.items():

        color = (
            "#00d4aa" if state == "q5"
            else "#e74c3c" if state in ["q6", "q7"]
            else "#24527a"
        )

        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[y],
                mode="markers+text",
                text=[labels[state]],
                textposition="bottom center",
                marker=dict(
                    size=55,
                    color=color,
                    line=dict(color="white", width=2)
                ),
                showlegend=False,
                hoverinfo="text",
                hovertext=labels[state]
            )
        )

    fig.update_layout(
        height=550,
        plot_bgcolor="#0b1220",
        paper_bgcolor="#0b1220",
        font=dict(color="white"),
        xaxis=dict(visible=False, range=[-1, 11]),
        yaxis=dict(visible=False, range=[-1, 3])
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.success("Accepting State: q5")

    st.error("Rejecting States: q6 and q7")


# =====================================================
# TRANSITION TABLE
# =====================================================

elif menu == "Transition Table":

    st.title("DFA Transition Table")

    df = pd.DataFrame(
        dfa.get_transition_table()
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    details = dfa.get_dfa_details()

    st.divider()

    st.subheader("Mathematical Representation")

    col1, col2 = st.columns(2)

    with col1:

        st.write("Set of States (Q)")

        st.code(str(details["States"]))

        st.write("Input Alphabet (Σ)")

        st.code(str(details["Alphabet"]))

        st.write("Initial State")

        st.code(details["Initial State"])

    with col2:

        st.write("Final States (F)")

        st.code(str(details["Final States"]))

        st.write("Reject States")

        st.code(str(details["Reject States"]))

    st.latex(r"\delta : Q \times \Sigma \rightarrow Q")


# =====================================================
# INTERACTIVE DFA SIMULATOR
# =====================================================

elif menu == "DFA Simulator":

    st.title("⚙️ Interactive DFA Simulator")

    st.write(
        "Enter an input sequence and observe DFA execution."
    )

    input_options = [
        "username_valid",
        "password_valid",
        "otp_generated",
        "otp_valid",
        "authentication_complete",
        "invalid",
        "lock"
    ]

    selected_inputs = st.multiselect(
        "Select input sequence",
        input_options,
        default=[
            "username_valid",
            "password_valid",
            "otp_generated",
            "otp_valid",
            "authentication_complete"
        ]
    )

    if st.button(
        "Run DFA Simulation",
        use_container_width=True
    ):

        if not selected_inputs:

            st.warning("Select at least one input.")

        else:

            accepted, history = dfa.process_input(
                selected_inputs
            )

            result_data = []

            for i, symbol in enumerate(selected_inputs):

                result_data.append({

                    "Step": i + 1,

                    "Input Symbol": symbol,

                    "Current State": history[i],

                    "Next State": history[i + 1]

                })

            st.subheader("Execution Results")

            st.dataframe(
                pd.DataFrame(result_data),
                use_container_width=True,
                hide_index=True
            )

            st.subheader("State Sequence")

            st.code(" → ".join(history))

            if accepted:

                st.success(
                    "ACCEPTED: DFA reached final state q5."
                )

            else:

                st.error(
                    f"REJECTED: DFA ended in {history[-1]}."
                )


# =====================================================
# TESTING LABORATORY
# =====================================================

elif menu == "Testing Laboratory":

    st.title("🧪 Testing Laboratory")

    test_cases = [

        ("TC01", "Valid Username", "q1",
         dfa.transition("q0", "username_valid")),

        ("TC02", "Invalid Username", "q6",
         dfa.transition("q0", "invalid")),

        ("TC03", "Valid Password", "q2",
         dfa.transition("q1", "password_valid")),

        ("TC04", "OTP Generation", "q3",
         dfa.transition("q2", "otp_generated")),

        ("TC05", "OTP Verification", "q4",
         dfa.transition("q3", "otp_valid")),

        ("TC06", "Authentication Complete", "q5",
         dfa.transition("q4", "authentication_complete")),

        ("TC07", "Account Lock", "q7",
         dfa.transition("q6", "lock"))

    ]

    df = pd.DataFrame(
        test_cases,
        columns=[
            "Test Case",
            "Description",
            "Expected",
            "Actual"
        ]
    )

    df["Result"] = df.apply(
        lambda row: "PASS"
        if row["Expected"] == row["Actual"]
        else "FAIL",
        axis=1
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    passed = sum(df["Result"] == "PASS")

    failed = len(df) - passed

    col1, col2 = st.columns(2)

    col1.metric("Passed Tests", passed)

    col2.metric("Failed Tests", failed)

    if failed == 0:

        st.success("All DFA tests passed!")

    else:

        st.error("Some DFA tests failed.")


# =====================================================
# ANALYTICS AND PERFORMANCE
# =====================================================

elif menu == "Analytics":

    st.title("📊 Authentication Analytics")
    st.caption("Monitor login activity, authentication performance and suspicious attempts.")

    # Always load the latest saved records from CSV so that history
    # remains available after restarting the Streamlit application.
    history = load_authentication_history()
    st.session_state.history = history

    if not history:
        st.info("No authentication records available. Perform login tests first.")
        st.write("Once login attempts are recorded, this page will show analytics.")
    else:
        df = pd.DataFrame(history)

        required_columns = ["Username", "Status", "Time"]
        for column in required_columns:
            if column not in df.columns:
                df[column] = ""

        df["Username"] = df["Username"].fillna("Unknown").astype(str)
        df["Status"] = df["Status"].fillna("Unknown").astype(str)
        df["Time"] = df["Time"].fillna("").astype(str)
        df["Parsed Time"] = pd.to_datetime(df["Time"], errors="coerce")

        # Filters
        st.subheader("Filter Authentication Records")
        filter_col1, filter_col2 = st.columns(2)

        with filter_col1:
            status_options = ["All"] + sorted(df["Status"].unique().tolist())
            selected_status = st.selectbox("Authentication Status", status_options)

        with filter_col2:
            user_options = ["All"] + sorted(df["Username"].unique().tolist())
            selected_user = st.selectbox("Username", user_options)

        filtered = df.copy()
        if selected_status != "All":
            filtered = filtered[filtered["Status"] == selected_status]
        if selected_user != "All":
            filtered = filtered[filtered["Username"] == selected_user]

        successful = int((filtered["Status"] == "Successful").sum())
        failed = int((filtered["Status"] == "Failed").sum())
        total = len(filtered)

        st.divider()
        st.subheader("Authentication Overview")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Attempts", total)
        col2.metric("Successful Logins", successful)
        col3.metric("Failed Logins", failed)
        col4.metric("Unique Users", filtered["Username"].nunique())

        success_rate = successful / total * 100 if total else 0
        failure_rate = failed / total * 100 if total else 0

        rate_col1, rate_col2 = st.columns(2)
        rate_col1.metric("Success Rate", f"{success_rate:.2f}%")
        rate_col2.metric("Failure Rate", f"{failure_rate:.2f}%")

        st.write("Authentication Success Rate")
        st.progress(success_rate / 100)
        st.write("Authentication Failure Rate")
        st.progress(failure_rate / 100)

        # Result distribution
        st.divider()
        st.subheader("Authentication Result Distribution")

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            pie = go.Figure(data=[go.Pie(
                labels=["Successful", "Failed"],
                values=[successful, failed],
                hole=0.55,
                marker=dict(colors=["#00d4aa", "#e74c3c"])
            )])
            pie.update_layout(
                title="Successful vs Failed Attempts",
                paper_bgcolor="#0b1220",
                plot_bgcolor="#0b1220",
                font=dict(color="white"),
                height=350
            )
            st.plotly_chart(pie, use_container_width=True)

        with chart_col2:
            user_counts = filtered.groupby(["Username", "Status"]).size().reset_index(name="Attempts")
            bar = go.Figure()
            for status, color in [("Successful", "#00d4aa"), ("Failed", "#e74c3c")]:
                part = user_counts[user_counts["Status"] == status]
                if not part.empty:
                    bar.add_trace(go.Bar(
                        x=part["Username"], y=part["Attempts"],
                        name=status, marker_color=color
                    ))
            bar.update_layout(
                title="Login Attempts by User",
                barmode="group",
                paper_bgcolor="#0b1220",
                plot_bgcolor="#0b1220",
                font=dict(color="white"),
                xaxis_title="Username",
                yaxis_title="Number of Attempts",
                height=350
            )
            st.plotly_chart(bar, use_container_width=True)

        # Login activity over time
        st.divider()
        st.subheader("Login Activity Timeline")
        timeline = filtered.dropna(subset=["Parsed Time"]).copy()

        if not timeline.empty:
            timeline["Date"] = timeline["Parsed Time"].dt.strftime("%Y-%m-%d")
            daily = timeline.groupby(["Date", "Status"]).size().reset_index(name="Attempts")
            line = go.Figure()
            for status, color in [("Successful", "#00d4aa"), ("Failed", "#e74c3c")]:
                part = daily[daily["Status"] == status]
                if not part.empty:
                    line.add_trace(go.Scatter(
                        x=part["Date"], y=part["Attempts"],
                        mode="lines+markers", name=status,
                        line=dict(color=color, width=3)
                    ))
            line.update_layout(
                title="Daily Authentication Activity",
                paper_bgcolor="#0b1220",
                plot_bgcolor="#0b1220",
                font=dict(color="white"),
                xaxis_title="Date",
                yaxis_title="Attempts",
                height=350
            )
            st.plotly_chart(line, use_container_width=True)
        else:
            st.info("No valid timestamps are available to draw the timeline.")

        # Security monitoring: users with repeated failed attempts
        st.divider()
        st.subheader("🛡️ Security Monitoring")
        failed_by_user = (
            filtered[filtered["Status"] == "Failed"]
            .groupby("Username").size()
            .sort_values(ascending=False)
        )

        if failed_by_user.empty:
            st.success("No failed login attempts found in the selected records.")
        else:
            security_df = failed_by_user.reset_index()
            security_df.columns = ["Username", "Failed Attempts"]
            security_df["Risk Level"] = security_df["Failed Attempts"].apply(
                lambda count: "High" if count >= 3 else ("Medium" if count == 2 else "Low")
            )
            st.dataframe(security_df, use_container_width=True, hide_index=True)

            high_risk = security_df[security_df["Risk Level"] == "High"]
            if not high_risk.empty:
                st.warning(
                    "Repeated failed login activity detected for: "
                    + ", ".join(high_risk["Username"].tolist())
                )

        # Full filtered history
        st.divider()
        st.subheader("Authentication History")
        display_df = filtered[["Username", "Status", "Time"]].sort_values(
            "Time", ascending=False
        )
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        csv_data = display_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Authentication Report (CSV)",
            data=csv_data,
            file_name="securebank_authentication_report.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.caption(
            "Security risk labels are simple academic indicators based on the "
            "number of failed attempts in the filtered history; they are not a "
            "fraud-detection verdict."
        )


# =====================================================
# ABOUT PROJECT
# =====================================================

elif menu == "About Project":

    st.title("About SecureBank DFA")

    st.subheader("Project Objective")

    st.write("""
    This project demonstrates the application of
    Deterministic Finite Automata in a simulated
    multi-factor banking authentication system.

    It processes username, password and OTP
    authentication events using predefined states.
    """)

    st.divider()

    st.subheader("Mathematical Formulation")

    st.latex(
        r"M = (Q, \Sigma, \delta, q_0, F)"
    )

    st.write("""
    Q = Finite set of states.

    Σ = Input alphabet.

    δ = Transition function.

    q0 = Initial state.

    F = Set of accepting states.
    """)

    st.subheader("Technology Stack")

    st.write("""
    - Python
    - Streamlit
    - Pandas
    - Plotly
    - JSON
    - CSV
    - Deterministic Finite Automata
    """)

    st.subheader("Application")

    st.info(
        "This is an academic banking authentication "
        "simulation. It is not connected to an actual bank."
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <p style='text-align:center;color:#8193aa;'>
    SECUREBANK DFA | FLAT CASE STUDY PROJECT |
    PYTHON AND STREAMLIT
    </p>
    """,
    unsafe_allow_html=True
)