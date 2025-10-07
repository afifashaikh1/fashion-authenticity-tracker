import streamlit as st
import hashlib
import json
from time import time, ctime

# --- Modern CSS Styling ---
st.markdown("""
    <style>
    /* Gradient Background */
    .stApp {
        background: linear-gradient(135deg, #cce7ff, #f0f8ff);
        color: #001f3f;
        font-family: 'Segoe UI', sans-serif;
    }

    h1, h2, h3, h4 {
        color: #002244;
    }

    /* Buttons */
    .stButton>button {
        background-color: #0044cc;
        color: white;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: bold;
        border: none;
        transition: background-color 0.3s ease;
    }

    .stButton>button:hover {
        background-color: #002288;
        color: white;
    }

    /* Input fields */
    .stTextInput>div>div>input, .stTextArea>div>textarea {
        background-color: #ffffff;
        border: 2px solid #0044cc;
        border-radius: 8px;
        padding: 8px;
        color: #001f3f;
    }

    /* Sidebar */
    .css-1d391kg {  /* sidebar */
        background-color: #e6f0ff;
    }
    </style>
""", unsafe_allow_html=True)

# --- Blockchain Class ---
class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_products = []
        self.product_ids = set()
        self.new_block(previous_hash='1', proof=100)

    def new_block(self, proof, previous_hash=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time(),
            'products': self.current_products,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        self.current_products = []
        self.chain.append(block)
        return block

    def register_product(self, product_id, brand_name, description):
        if product_id in self.product_ids:
            return False
        self.current_products.append({
            'product_id': product_id,
            'brand': brand_name,
            'description': description
        })
        self.product_ids.add(product_id)
        return self.last_block['index'] + 1

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

    def proof_of_work(self, last_proof):
        proof = 0
        while not self.valid_proof(last_proof, proof):
            proof += 1
        return proof

    @staticmethod
    def valid_proof(last_proof, proof):
        guess = f'{last_proof}{proof}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        return guess_hash[:4] == "0000"

# --- Initialize session state ---
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()
if 'users' not in st.session_state:
    st.session_state.users = {}  # username: password
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ''

blockchain = st.session_state.blockchain

# --- Helper functions for user auth ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    if username in st.session_state.users:
        return False, "Username already exists."
    st.session_state.users[username] = hash_password(password)
    return True, "Registration successful! Please log in."

def login_user(username, password):
    hashed = hash_password(password)
    stored_hash = st.session_state.users.get(username)
    if stored_hash and stored_hash == hashed:
        st.session_state.logged_in = True
        st.session_state.username = username
        return True, f"Welcome, {username}!"
    return False, "Invalid username or password."

def logout_user():
    st.session_state.logged_in = False
    st.session_state.username = ''
    # Optionally clear other session states if needed
    # For safe logout, you can clear entire session except blockchain & users
    for key in list(st.session_state.keys()):
        if key not in ['blockchain', 'users']:
            del st.session_state[key]

# --- App Title ---
st.title("👗 Fashion Authenticity Tracker")

# --- Login/Register Pages ---
if not st.session_state.logged_in:
    page = st.sidebar.selectbox("🔐 Authentication", ["Login", "Register"])

    if page == "Register":
        st.header("📝 Register New Account")
        username = st.text_input("Username", key="reg_username")
        password = st.text_input("Password", type="password", key="reg_password")
        if st.button("Register"):
            if not username or not password:
                st.warning("⚠️ Please fill out both fields.")
            else:
                success, msg = register_user(username, password)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)

    elif page == "Login":
        st.header("🔑 Login to Your Account")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login"):
            if not username or not password:
                st.warning("⚠️ Please fill out both fields.")
            else:
                success, msg = login_user(username, password)
                if success:
                    st.success(msg)
                    st.experimental_rerun = None  # Remove the old rerun call
                else:
                    st.error(msg)

else:
    # --- Main app menu after login ---
    st.sidebar.write(f"👤 Logged in as **{st.session_state.username}**")
    if st.sidebar.button("Logout"):
        logout_user()
        st.experimental_rerun = None  # Remove rerun here, UI will update naturally

    menu = st.sidebar.radio("🔍 Navigate", ["Register Product", "Verify Product", "View Blockchain"])

    # --- Register Product ---
    if menu == "Register Product":
        st.header("📝 Register a New Fashion Item")
        st.markdown("Use the form below to register your fashion item on the authenticity blockchain.")

        with st.form("register_form", clear_on_submit=False):
            col1, col2 = st.columns(2)
            with col1:
                product_id = st.text_input("🔖 Unique Product ID", placeholder="E.g. PROD123456")
            with col2:
                brand_name = st.text_input("🏷️ Brand Name", placeholder="E.g. Gucci")

            description = st.text_area("🧵 Product Description", placeholder="Describe the item (fabric, style, etc.)")

            submitted = st.form_submit_button("📥 Register Product")

            if submitted:
                if not product_id or not brand_name or not description:
                    st.warning("⚠️ Please fill out all fields to register the product.")
                else:
                    success = blockchain.register_product(product_id, brand_name, description)
                    if success:
                        st.success(f"✅ Product `{product_id}` has been registered successfully!")
                    else:
                        st.error("🚫 This Product ID already exists in the blockchain.")

        st.markdown("---")
        if st.button("⛏️ Mine Block to Confirm"):
            last_proof = blockchain.last_block['proof']
            proof = blockchain.proof_of_work(last_proof)
            blockchain.new_block(proof)
            st.success("⛏️ Block mined and product registered on the blockchain!")

    # --- Verify Product ---
    elif menu == "Verify Product":
        st.header("🔍 Verify Fashion Item Authenticity")
        check_id = st.text_input("Enter Product ID to Verify")

        if st.button("Check Authenticity"):
            found = False
            for block in blockchain.chain:
                for product in block['products']:
                    if product['product_id'] == check_id:
                        st.success("✅ Product is authentic!")
                        st.write(f"**Brand**: {product['brand']}")
                        st.write(f"**Description**: {product['description']}")
                        st.write(f"**Block #:** {block['index']}")
                        found = True
                        break
                if found:
                    break
            if not found:
                st.error("❌ Product not found. It may be fake or not registered.")

    # --- View Blockchain ---
    elif menu == "View Blockchain":
        st.header("🔗 Blockchain Ledger")
        for block in blockchain.chain:
            with st.expander(f"🧱 Block {block['index']} - Proof: {block['proof']}"):
                st.write(f"📅 Timestamp: {ctime(block['timestamp'])}")
                st.write(f"🔑 Previous Hash: `{block['previous_hash'][:20]}...`")
                if block['products']:
                    st.markdown("👕 **Products in this block:**")
                    for p in block['products']:
                        st.write(f"- **{p['product_id']}** — *{p['brand']}*: {p['description']}")
                else:
                    st.write("_No products registered in this block._")
                st.markdown("---")
