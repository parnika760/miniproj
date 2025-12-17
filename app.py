# =============================
# RAILWAY RESERVATION SYSTEM 🚆
# Tech: Streamlit + MySQL
# Single-file MVP (can be modularized later)
# =============================
import streamlit as st
from datetime import datetime
from db.db import get_db

# -----------------------------
# HEADER BAR
# -----------------------------
def header():
    st.markdown(
        """
        <style>
        .header {
            padding: 15px;
            background: linear-gradient(90deg, #0f2027, #203a43, #2c5364);
            color: white;
            font-size: 28px;
            text-align: center;
            border-radius: 10px;
            margin-bottom: 10px;
        }
        </style>
        <div class='header'>🚆 Railway Reservation System</div>
        """,
        unsafe_allow_html=True
    )

# -----------------------------
# PROFILE SIDEBAR
# -----------------------------
def profile_sidebar():
    if 'user' in st.session_state:
        with st.sidebar:
            st.subheader(f"{st.session_state.user['name']}")
            if st.button("Logout", key='logout_btn'):
                st.session_state.page = 'login'
                del st.session_state.user

# -----------------------------
# AUTH: LOGIN
# -----------------------------
def login():
    st.subheader("Login 🔐")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        db.close()

        if user:
            st.session_state.user = user
            st.session_state.page = "home"
            st.success("Logged in successfully ✨")
        else:
            st.error("Invalid credentials")

# -----------------------------
# SIDEBAR NAVIGATION
# -----------------------------
# -----------------------------
# SIDEBAR NAVIGATION (Dropdown style)
# -----------------------------
def sidebar_navigation():
    if 'user' in st.session_state:
        with st.sidebar:
            app_section = st.expander("App", expanded=True)
            with app_section:
                if st.button("Home", key='btn_home'):
                    set_page('home')
                if st.button("Book Ticket", key='btn_book'):
                    set_page('book')
                if st.button("My Bookings", key='btn_bookings'):
                    set_page('bookings')
                if st.button("Payment History", key='btn_payments'):
                    set_page('payments')
                if st.button("Cancel Ticket", key='btn_cancel'):
                    set_page('cancel_ticket')  # redirect to bookings page for cancellation
            if st.session_state.user['role'] == 'admin':
                admin_section = st.expander("Admin", expanded=False)
                with admin_section:
                    if st.button("Dashboard", key='btn_admin'):
                        set_page('admin')
                    if st.button("Seat Availability", key='btn_seat'):
                        set_page('seat_availability')
                    if st.button("Analytics", key='btn_analytics'):
                        set_page('admin_analytics')


# -----------------------------
# AUTH: REGISTER
# -----------------------------
def register():
    st.subheader("Register 📝")
    name = st.text_input("Name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Register"):
        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO users(name,email,password,role) VALUES(%s,%s,%s,'user')",
                    (name, email, password))
        db.commit()
        db.close()
        st.success("Account created. Login now 😌")

# ... rest of your code stays the same ...
# -----------------------------
# HOME
# -----------------------------
# -----------------------------
# HOME (User Dashboard)
# -----------------------------

def home():
    st.subheader(f"Welcome {st.session_state.user['name']} 👋")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("Book Ticket"):
            set_page("book")
    with col2:
        if st.button("My Bookings"):
            set_page("bookings")
    with col3:
        if st.button("Payment History"):
            set_page("payments")
    with col4:
        if st.button("Dashboard"):
            set_page("dashboard")

    if st.session_state.user['role'] == 'admin':
        if st.button("Admin Dashboard"):
            set_page("admin")

# -----------------------------
# USER DASHBOARD (Beautified)
# -----------------------------

def dashboard():
    st.subheader(f"{st.session_state.user['name']}'s Dashboard 📊")
    db = get_db()
    cur = db.cursor(dictionary=True)

    # Unified CSS for both tables
    st.markdown("""
        <style>
        .dashboard-table table {
            width: 100%;
            border-collapse: collapse;
            border-radius: 12px;
            overflow: hidden;
        }
        .dashboard-table th, .dashboard-table td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: center;
        }
        .dashboard-table th {
            background-color: #2c5364;
            color: white;
        }
        </style>
    """, unsafe_allow_html=True)

    # Bookings Card
    st.markdown("### My Bookings")
    cur.execute("SELECT b.*, COALESCE(p.amount, 0) as amount FROM bookings b LEFT JOIN payments p ON b.id=p.booking_id WHERE b.user_id=%s", (st.session_state.user['id'],))
    bookings = cur.fetchall()
    if bookings:
        table_html = '<div class="dashboard-table"><table><tr><th>ID</th><th>Source</th><th>Destination</th><th>Travel Date</th><th>Status</th><th>Amount</th></tr>'
        for booking in bookings:
            source = booking['source'] if booking['source'] else 'Chennai'
            destination = booking['destination'] if booking['destination'] else source
            amount = f'₹{booking.get("amount", 0)}'
            table_html += f"<tr><td>{booking['id']}</td><td>{source}</td><td>{destination}</td><td>{booking['travel_date']}</td><td>{booking['status']}</td><td>{amount}</td></tr>"
        table_html += '</table></div>'
        st.markdown(table_html, unsafe_allow_html=True)
    else:
        st.info("No bookings found.")

    # Payments Card
    st.markdown("### My Payments")
    cur.execute("""
        SELECT 
            p.id,
            b.source,
            b.destination,
            b.travel_date,
            CASE 
                WHEN b.status = 'CANCELLED' THEN 'REFUNDED'
                ELSE 'PAID'
            END AS payment_status,
            p.amount,
            p.payment_date
        FROM payments p 
        JOIN bookings b ON p.booking_id = b.id 
        WHERE b.user_id = %s
    """, (st.session_state.user['id'],))
    payments = cur.fetchall()
    if payments:
        table_html = '<div class="dashboard-table"><table><tr><th>ID</th><th>Source</th><th>Destination</th><th>Travel Date</th><th>Payment Status</th><th>Amount</th><th>Payment Date</th></tr>'
        for payment in payments:
            source = payment['source'] if payment['source'] else 'Chennai'
            destination = payment['destination'] if payment['destination'] else source
            amount = f"₹{payment.get('amount', 0)}"
            table_html += f"<tr><td>{payment['id']}</td><td>{source}</td><td>{destination}</td><td>{payment['travel_date']}</td><td>{payment['payment_status']}</td><td>{amount}</td><td>{payment['payment_date']}</td></tr>"
        table_html += '</table></div>'
        st.markdown(table_html, unsafe_allow_html=True)
    else:
        st.info("No payment history.")

    db.close()

# -----------------------------
# BOOK TICKET
# -----------------------------
def book_ticket():
    st.subheader("Book Ticket 🎫")
    source = st.text_input("From")
    destination = st.text_input("To")
    travel_date = st.date_input("Travel Date")

    if st.button("Confirm Booking"):
        db = get_db()
        cur = db.cursor()
        cur.execute("""
            INSERT INTO bookings(user_id,source,destination,travel_date,status)
            VALUES(%s,%s,%s,%s,'CONFIRMED')
        """, (st.session_state.user['id'], source, destination, travel_date))

        booking_id = cur.lastrowid

        cur.execute("INSERT INTO payments(booking_id,amount,payment_date) VALUES(%s,500,NOW())",
                    (booking_id,))
        db.commit()
        db.close()

        st.session_state.last_booking = booking_id
        set_page("ticket")

# -----------------------------
# TICKET CONFIRMATION
# -----------------------------
# -----------------------------
# TICKET CONFIRMATION (Enhanced)
# -----------------------------
def ticket_page():
    st.subheader("Ticket Confirmed ✅")
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT b.*, p.amount, p.payment_date FROM bookings b JOIN payments p ON b.id=p.booking_id WHERE b.id=%s", (st.session_state.last_booking,))
    booking = cur.fetchone()
    db.close()

    if booking:
        st.info(f"Booking ID: {booking['id']}")
        st.text(f"From: {booking['source']}")
        st.text(f"To: {booking['destination']}")
        st.text(f"Travel Date: {booking['travel_date']}")
        st.text(f"Booking Time: {booking['payment_date']}")
        st.text(f"Ticket Cost: ₹{booking['amount']}")
        st.text(f"Valid Until: {booking['travel_date']}")
    st.button("Back to Home", on_click=lambda: set_page('home'), key='btn_ticket_home')



# -----------------------------
# USER BOOKINGS
# -----------------------------
def my_bookings():
    st.subheader("My Bookings 📂")
    db = get_db()
    cur = db.cursor(dictionary=True)
    # Fetch each booking along with the latest payment to display amount and details correctly
    cur.execute("""
        SELECT b.id, b.source, b.destination, b.travel_date, b.status, p.amount
        FROM bookings b
        LEFT JOIN payments p ON b.id=p.booking_id
        WHERE b.user_id=%s AND (p.id IS NULL OR p.id = (SELECT MAX(id) FROM payments WHERE booking_id = b.id))
    """, (st.session_state.user['id'],))
    bookings = cur.fetchall()
    db.close()

    if not bookings:
        st.info("No bookings found.")
        return

    # Beautified table using HTML/CSS
    table_html = "<table style='width:90%; margin:auto; border-collapse: collapse; font-size:16px; border-radius:12px; overflow:hidden;'>"
    table_html += "<tr style='background-color:#203a43; color:white;'><th>Booking ID</th><th>From</th><th>To</th><th>Date</th><th>Status</th><th>Amount Paid</th></tr>"

    for booking in bookings:
        source = booking['source'] if booking['source'] else 'Chennai'
        destination = booking['destination'] if booking['destination'] else 'Chennai'
        amount = f'₹{booking['amount']}' if booking['amount'] else '₹0'
        status_color = "#a0ecb1" if booking['status'] == 'CONFIRMED' else "#f799a1"
        table_html += f"<tr style='background-color:{status_color}; text-align:center;'><td>{booking['id']}</td><td>{source}</td><td>{destination}</td><td>{booking['travel_date']}</td><td>{booking['status']}</td><td>{amount}</td></tr>"

    table_html += "</table>"
    st.markdown(table_html, unsafe_allow_html=True)

# -----------------------------
# PAYMENTS
# -----------------------------
def payments():
    st.subheader("Payment History 💳")
    db = get_db()
    cur = db.cursor(dictionary=True)
    # Fetch each payment along with booking info
    cur.execute("""
        SELECT b.id AS booking_id, b.source, b.destination, b.travel_date, b.status AS booking_status,
               p.amount, 
               CASE WHEN b.status='CANCELLED' THEN 'Refunded' ELSE 'Paid' END AS payment_status
        FROM payments p
        JOIN bookings b ON p.booking_id=b.id
        WHERE b.user_id=%s
        ORDER BY p.payment_date DESC
    """, (st.session_state.user['id'],))
    payments_data = cur.fetchall()
    db.close()

    if not payments_data:
        st.info("No payment history found.")
        return

    # Beautified table using HTML/CSS
    table_html = "<table style='width:90%; margin:auto; border-collapse: collapse; font-size:16px; border-radius:12px; overflow:hidden;'>"
    table_html += "<tr style='background-color:#203a43; color:white;'><th>Booking ID</th><th>From</th><th>To</th><th>Date</th><th>Booking Status</th><th>Amount</th><th>Payment Status</th></tr>"

    for payment in payments_data:
        source = payment['source'] if payment['source'] else 'Chennai'
        destination = payment['destination'] if payment['destination'] else 'Chennai'
        amount = f'₹{payment['amount']}' if payment['amount'] else '₹0'
        status_color = '#a0ecb1' if payment['booking_status'] == 'CONFIRMED' else '#f799a1'
        table_html += f"<tr style='background-color:{status_color}; text-align:center;'><td>{payment['booking_id']}</td><td>{source}</td><td>{destination}</td><td>{payment['travel_date']}</td><td>{payment['booking_status']}</td><td>{amount}</td><td>{payment['payment_status']}</td></tr>"

    table_html += "</table>"
    st.markdown(table_html, unsafe_allow_html=True)

# -----------------------------
# ADMIN DASHBOARD
# -----------------------------
def admin_dashboard():
    st.subheader("Admin Dashboard 👑")
    db = get_db()
    cur = db.cursor(dictionary=True)

    st.markdown("### Users")
    cur.execute("SELECT id,name,email,role FROM users")
    st.table(cur.fetchall())

    st.markdown("### Bookings")
    cur.execute("SELECT * FROM bookings")
    st.table(cur.fetchall())

    st.markdown("### Payments")
    cur.execute("SELECT * FROM payments")
    st.table(cur.fetchall())

    db.close()

# CNCEL TICKET
def cancel_ticket():
    st.subheader("Cancel Your Bookings ❌")
    db = get_db()
    cur = db.cursor(dictionary=True)
    # Fetch only the latest payment for each booking to avoid duplicates
    cur.execute("""
        SELECT b.id, b.user_id, b.source, b.destination, b.travel_date, b.status, p.amount
        FROM bookings b
        JOIN payments p ON b.id=p.booking_id
        WHERE b.user_id=%s AND p.id = (
            SELECT MAX(id) FROM payments WHERE booking_id = b.id
        )
    """, (st.session_state.user['id'],))
    bookings = cur.fetchall()
    db.close()

    if not bookings:
        st.info("No bookings found.")
        return

    if 'cancelled_msg' not in st.session_state:
        st.session_state.cancelled_msg = None

    for booking in bookings:
        cols = st.columns([6,1])
        with cols[0]:
            st.markdown(f"**Booking ID:** {booking['id']}  |  **From:** {booking['source']}  |  **To:** {booking['destination']}  |  **Date:** {booking['travel_date']}  |  **Status:** {booking['status']}")
        with cols[1]:
            if booking['status'] != 'CANCELLED':
                if st.button("❌ Cancel", key=f"cancel_{booking['id']}"):
                    db = get_db()
                    cur = db.cursor()
                    cur.execute("UPDATE bookings SET status='CANCELLED' WHERE id=%s", (booking['id'],))
                    cur.execute("INSERT INTO payments(booking_id, amount, payment_date) VALUES(%s, %s, NOW())", (booking['id'], booking['amount']))
                    db.commit()
                    db.close()
                    st.session_state.cancelled_msg = f"💰 Booking {booking['id']} cancelled. ₹{booking['amount']} refunded!"
                    st.session_state.page = 'cancel_ticket'
                    st.stop()

    # Display centered message with close functionality using pure HTML & CSS
    if st.session_state.cancelled_msg:
        st.markdown(f"""
            <div style='display:flex; justify-content:center; margin:20px 0;'>
                <div style='width:80%; padding:20px; text-align:center; font-size:20px; background-color:#d4edda; color:#155724; border-radius:12px; position:relative;'>
                    {st.session_state.cancelled_msg}
                    <span onclick='this.parentElement.style.display="none"' style='position:absolute; top:5px; right:10px; cursor:pointer; font-size:20px;'>×</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
# -----------------------------
# DASHBOARD FOR ALL USERS (BEAUTIFIED)
# -----------------------------

# def dashboard():
#     st.subheader("Dashboard 📊")
#     db = get_db()
#     cur = db.cursor(dictionary=True)

#     # Bookings Table
#     st.markdown("### Bookings")
#     cur.execute("SELECT id AS 'Booking ID', user_id AS 'User ID', source AS 'From', destination AS 'To', travel_date AS 'Travel Date', status AS 'Status' FROM bookings")
#     bookings_data = cur.fetchall()
#     st.markdown(render_table(bookings_data), unsafe_allow_html=True)

#     # Payments Table
#     st.markdown("### Payments")
#     cur.execute("SELECT id AS 'Payment ID', booking_id AS 'Booking ID', amount AS 'Amount', payment_date AS 'Payment Date' FROM payments")
#     payments_data = cur.fetchall()
#     st.markdown(render_table(payments_data), unsafe_allow_html=True)

#     db.close()

# Helper function to render HTML table with rounded corners and stylized look

def render_table(data):
    if not data:
        return "<p>No data available</p>"
    headers = data[0].keys()
    html = "<table style='width:100%; border-collapse: collapse; border-radius:12px; overflow:hidden; box-shadow:0 0 10px rgba(0,0,0,0.1);'>"
    # Header row
    html += "<thead><tr style='background-color:#203a43; color:white;'>"
    for h in headers:
        html += f"<th style='padding:12px; text-align:left;'>{h}</th>"
    html += "</tr></thead>"
    # Body rows
    html += "<tbody>"
    for row in data:
        html += "<tr style='border-bottom:1px solid #ddd;'>"
        for cell in row.values():
            html += f"<td style='padding:12px;'>{cell}</td>"
        html += "</tr>"
    html += "</tbody></table>"
    return html

# -----------------------------
# PAGE ROUTER
# -----------------------------
def set_page(p):
    st.session_state.page = p


def seat_availability():
    st.subheader("Seat Availability 📊")
    st.info("Feature coming soon: display available seats for trains")

def admin_analytics():
    st.subheader("Admin Analytics 📈")
    st.info("Feature coming soon: display analytics and stats for admin")


# -----------------------------
# MAIN
# -----------------------------
# -----------------------------
# MAIN
# -----------------------------
if 'page' not in st.session_state:
    st.session_state.page = 'login'

header()
profile_sidebar()
sidebar_navigation()

if st.session_state.page == 'login':
    login()
    st.button("Go to Register", on_click=lambda: set_page('register'), key='login_to_register')

elif st.session_state.page == 'register':
    register()
    st.button("Back to Login", on_click=lambda: set_page('login'), key='register_to_login')

elif st.session_state.page == 'home':
    home()

elif st.session_state.page == 'book':
    book_ticket()

elif st.session_state.page == 'ticket':
    ticket_page()

elif st.session_state.page == 'bookings':
    my_bookings()

elif st.session_state.page == 'payments':
    payments()

elif st.session_state.page == 'cancel_ticket':
    cancel_ticket()

elif st.session_state.page == 'admin':
    admin_dashboard()

elif st.session_state.page == 'seat_availability':
    seat_availability()

elif st.session_state.page == 'admin_analytics':
    admin_analytics()
elif st.session_state.page == 'cancel_ticket':
    cancel_ticket()

elif st.session_state.page == 'dashboard':
    dashboard()


