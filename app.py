import os
import json
import re
from datetime import datetime
import streamlit as st
from PIL import Image
from dotenv import load_dotenv
from google import genai
from geniffy import Geniffy

load_dotenv()

st.set_page_config(
    page_title="Folio by Sprout",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Studio1-Inspired Warm Cream Canvas with Crisp Grid */
    .stApp {
        background-color: #FAF9F5;
        background-image: linear-gradient(to right, #E6E4D8 1px, transparent 1px),
                          linear-gradient(to bottom, #E6E4D8 1px, transparent 1px);
        background-size: 28px 28px;
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1240px;
    }
    header[data-testid="stHeader"] { background: transparent; }

      /* Guaranteed Solid White Cards via Streamlit Container Keys */
    .st-key-signin_card,
     .st-key-search_card input {
        background-color: #EDF3E2 !important;
        border: 1.5px solid #5C7235 !important;
        border-radius: 10px !important;
        color: #1F291E !important;
        font-weight: 500 !important;
    }
    .st-key-search_card input:focus {
        background-color: #E3ECD3 !important;
        border: 2px solid #2D4A22 !important;
        box-shadow: 0 0 0 2px rgba(45, 74, 34, 0.18) !important;
    }
    .st-key-newform_card,
    .st-key-upload_card {
        background-color: #FFFFFF !important;
        border: 2px solid #1F291E !important;
        border-radius: 16px !important;
        box-shadow: 5px 5px 0px #C5D1AD !important;
        padding: 1.35rem 1.5rem !important;
    }
    div[data-testid="stForm"] {
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0 !important;
    }

    /* Rich Olive Sidebar */
    section[data-testid="stSidebar"] {
        background: #7D8F52;
        border-right: 2px solid #1F291E;
    }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] strong { color: #FFFFFF !important; }

     /* Completely Eliminate ALL Red Radio Dots & Circles in Sidebar */
    section[data-testid="stSidebar"] * {
        accent-color: #243311 !important;
    }
    section[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child,
    section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:nth-child(1) {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background: rgba(255, 255, 255, 0.12) !important;
        border: 1.5px solid transparent !important;
        padding: 0.65rem 0.95rem !important;
        border-radius: 10px !important;
        margin-bottom: 0.45rem !important;
        width: 100% !important;
        cursor: pointer !important;
        transition: all 0.16s ease;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background: #243311 !important;
        border: 1.5px solid #FFFFFF !important;
        box-shadow: 3px 3px 0px #141E08 !important;
        font-weight: 700 !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(255, 255, 255, 0.22) !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background-color: #243311 !important;
        color: #FFFFFF !important;
        border: 1.5px solid #FFFFFF !important;
        border-radius: 10px !important;
        box-shadow: 3px 3px 0px #141E08 !important;
        font-weight: 700 !important;
    }

    /* Deep Olive Green for ALL Primary & Form Submit Buttons (Sign In, Create Account, Prepare Form) */
    button[kind="primary"],
    div[data-testid="stFormSubmitButton"] button {
        background-color: #3F6212 !important;
        border: 2px solid #1F291E !important;
        color: #FFFFFF !important;
        box-shadow: 3px 3px 0px #1F291E !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
    }
    button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] button:hover {
        background-color: #2D4A22 !important;
        transform: translate(-1px, -1px);
        box-shadow: 5px 5px 0px #1F291E !important;
    }
    .stButton > button {
        border: 1.5px solid #1F291E !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }

    /* 100% Zero-Red Toggle Switch */
    div[data-testid="stToggle"] [data-baseweb="checkbox"] > div:first-child {
        background-color: #D5DEC2 !important;
        border: 1.5px solid #1F291E !important;
    }
    div[data-testid="stToggle"] input:checked + div {
        background-color: #2D4A22 !important;
        border: 1.5px solid #1F291E !important;
    }

    /* Avatar, Welcome Banner & Stat Cards */
    .avatar-circle {
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: #243311;
        color: #FFFFFF !important;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.05rem;
        margin-right: 10px;
    }
    .welcome-banner {
        background: #FFFFFF;
        border: 2px solid #1F291E;
        border-left: 8px solid #7D8F52;
        border-radius: 14px;
        padding: 1.05rem 1.4rem;
        margin-bottom: 1.1rem;
        box-shadow: 4px 4px 0px #C5D1AD;
    }
    .stat-card {
        background: #FFFFFF;
        border: 2px solid #1F291E;
        border-radius: 13px;
        padding: 0.95rem 1.15rem;
        box-shadow: 4px 4px 0px #D5DEC2;
    }
    .stat-label { font-size: 0.75rem; color: #4B5B44; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; }
    .stat-value { font-size: 1.3rem; font-weight: 800; color: #1F291E; margin-top: 0.2rem; }
    .folder-tile {
        background: #FFFFFF;
        border: 2px solid #1F291E;
        border-left: 7px solid #7D8F52;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.85rem;
        box-shadow: 4px 4px 0px #DCE3CC;
    }
    .pill-ok {
        background: #DCFCE7;
        border: 1px solid #166534;
        color: #166534;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .pill-warn {
        background: #FEF3C7;
        border: 1px solid #92400E;
        color: #92400E;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
    }
     /* Soft Greyish-White Cards for Upload, Update History & Pending Updates */
    .st-key-upload_card,
    .st-key-history_card,
    .st-key-pending_card,
    .st-key-signin_card,
    .st-key-search_card,
    .st-key-newform_card {
        background-color: #F7F8F5 !important;
        border: 2px solid #1F291E !important;
        border-radius: 14px !important;
        box-shadow: 4px 4px 0px #C5D1AD !important;
        padding: 1.2rem 1.35rem !important;
    }

    /* Greyish-White User Input Boxes (Text, Selectbox, Textarea, File Uploader) */
    div[data-baseweb="input"] > div,
    div[data-baseweb="base-input"] > textarea,
    div[data-baseweb="select"] > div,
    section[data-testid="stFileUploaderDropzone"] {
        background-color: #EBEDE6 !important;
        border: 1.5px solid #4B5B44 !important;
        border-radius: 10px !important;
        color: #1F291E !important;
    }
    div[data-baseweb="input"] > div:focus-within,
    div[data-baseweb="base-input"] > textarea:focus,
    div[data-baseweb="select"] > div:focus-within {
        background-color: #E2E6DA !important;
        border: 2px solid #243311 !important;
    }

    /* Horizontal Dividers */
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        border-right: none !important;
    }
    hr, div[data-testid="stDivider"] hr {
        border: none !important;
        border-top: 2px solid #8D9C76 !important;
        opacity: 1 !important;
        margin: 1.1rem 0 !important;
    }

    /* Solid White / Greyish-White Background on ALL Bordered Cards */
    [data-testid="stVerticalBlockBorderWrapper"],
    div[style*="border: 1px solid"],
    .st-key-signin_card,
    .st-key-search_card,
    .st-key-newform_card,
    .st-key-upload_card,
    .st-key-history_card,
    .st-key-pending_card {
        background-color: #FFFFFF !important;
        border: 2px solid #1F291E !important;
        border-radius: 14px !important;
        box-shadow: 4px 4px 0px #C5D1AD !important;
        padding: 1.15rem 1.3rem !important;
    }

   /* Darker Sage-Grey Fill on ALL User Input Boxes, Search Bar & Upload Dropzones */
    div[data-baseweb="input"] > div,
    div[data-baseweb="input"] input,
    div[data-baseweb="base-input"],
    div[data-baseweb="base-input"] > textarea,
    div[data-baseweb="select"] > div,
    section[data-testid="stFileUploaderDropzone"] {
        background-color: #DFE5D3 !important;
        color: #1F291E !important;
    }
    div[data-baseweb="input"] > div,
    div[data-baseweb="base-input"] > textarea,
    div[data-baseweb="select"] > div,
    section[data-testid="stFileUploaderDropzone"] {
        border: 1.5px solid #3F5228 !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="input"] > div:focus-within,
    div[data-baseweb="input"] input:focus,
    div[data-baseweb="base-input"] > textarea:focus,
    div[data-baseweb="select"] > div:focus-within {
        background-color: #D2DBC2 !important;
        border: 2px solid #1F291E !important;
    }

</style>
""", unsafe_allow_html=True)

SPROUT_LOGO_SVG = """
<div style="display:inline-flex;align-items:center;gap:10px;background:#F7F8F3;border:1.5px solid #C5D1AD;padding:0.55rem 1.2rem;border-radius:999px;margin-bottom:1rem;box-shadow:0 2px 6px rgba(0,0,0,0.08);">
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
    <path d="M12 21V11M12 11C12 6.5 16.5 4 21 4C21 8.5 18.5 11 12 11ZM12 13C12 9 8 6.5 3 6.5C3 10.5 5.5 13 12 13Z" stroke="#1B4332" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  </svg>
  <span style="color:#1B4332 !important;font-weight:800;font-size:1.08rem;letter-spacing:0.01em;">SPROUT · Folio</span>
</div>
"""

geniffy_client = Geniffy()
ai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

defaults = {
    "logged_in": False,
    "user_name": "",
    "user_email": "",
    "user_org": "",
    "user_space": "",
    "docs_vault": [],
    "submitted_forms": [],
    "history_log": [],
    "last_activity": "Today"
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

CACHE_FILE = "folio_local_cache.json"

def load_all_accounts():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_user_cache():
    if not st.session_state.user_space:
        return
    all_data = load_all_accounts()
    existing = all_data.get(st.session_state.user_space, {})
    all_data[st.session_state.user_space] = {
        "full_name": st.session_state.user_name,
        "email": st.session_state.user_email,
        "org": st.session_state.user_org,
        "password": existing.get("password", ""),
        "docs": st.session_state.docs_vault,
        "forms": st.session_state.submitted_forms,
        "history": st.session_state.history_log,
        "last_activity": st.session_state.last_activity
    }
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2)

def make_space_id(email: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "_", email.strip().lower()).strip("_")
    return f"folio_{clean}" if clean else "folio_guest"

# ==========================================
# SCREEN 1: SIGN IN / CREATE ACCOUNT (WITH PASSWORD CHECK)
# ==========================================
if not st.session_state.logged_in:
    st.write("")
    _, mid, _ = st.columns([1, 1.35, 1])
    with mid:
        with st.container(border=True, key="signin_card"):
            st.markdown(SPROUT_LOGO_SVG, unsafe_allow_html=True)
            st.markdown("### Sign in to Folio")

            auth_tab1, auth_tab2 = st.tabs(["Sign In", "Create Account"])
        with auth_tab1:
            with st.form("login_form"):
                s_email = st.text_input("Email", placeholder="your.email@gmail.com")
                s_pass = st.text_input("Password", type="password", placeholder="••••••••")
                submitted_login = st.form_submit_button("Sign In", type="primary", use_container_width=True)
            if submitted_login:
                if not s_email.strip() or not s_pass.strip():
                    st.warning("Enter both your email and password.")
                else:
                    space_id = make_space_id(s_email)
                    accounts = load_all_accounts()
                    if space_id not in accounts:
                        st.error("No account found for this email. Please switch to 'Create Account' first.")
                    elif accounts[space_id].get("password") != s_pass.strip():
                        st.error("Incorrect password. Access denied.")
                    else:
                        acc = accounts[space_id]
                        st.session_state.user_name = acc.get("full_name", "Applicant")
                        st.session_state.user_email = acc.get("email", s_email.strip())
                        st.session_state.user_org = acc.get("org", "Personal Workspace")
                        st.session_state.user_space = space_id
                        st.session_state.docs_vault = acc.get("docs", [])
                        st.session_state.submitted_forms = acc.get("forms", [])
                        st.session_state.history_log = acc.get("history", [])
                        st.session_state.last_activity = acc.get("last_activity", "Today")
                        st.session_state.logged_in = True
                        st.rerun()

        with auth_tab2:
            with st.form("register_form"):
                r_name = st.text_input("Full Name (As on Admit Card)", placeholder="your name")
                r_email = st.text_input("Email", placeholder="your.email@gmail.com")
                r_org = st.text_input("College / City", placeholder="your college or city name")
                r_pass = st.text_input("Create Password", type="password", placeholder="••••••••")
                submitted_reg = st.form_submit_button("Create Account", type="primary", use_container_width=True)
            if submitted_reg:
                if not r_name.strip() or not r_email.strip() or not r_pass.strip():
                    st.warning("Fill in your full name, email, and password.")
                else:
                    space_id = make_space_id(r_email)
                    accounts = load_all_accounts()
                    if space_id in accounts:
                        st.warning("An account with this email already exists. Please use the Sign In tab.")
                    else:
                        accounts[space_id] = {
                            "full_name": r_name.strip(),
                            "email": r_email.strip(),
                            "org": r_org.strip() or "Personal Workspace",
                            "password": r_pass.strip(),
                            "docs": [],
                            "forms": [],
                            "history": [],
                            "last_activity": datetime.now().strftime("Today, %I:%M %p")
                        }
                        with open(CACHE_FILE, "w", encoding="utf-8") as f:
                            json.dump(accounts, f, indent=2)
                        st.session_state.user_name = r_name.strip()
                        st.session_state.user_email = r_email.strip()
                        st.session_state.user_org = r_org.strip() or "Personal Workspace"
                        st.session_state.user_space = space_id
                        st.session_state.docs_vault = []
                        st.session_state.submitted_forms = []
                        st.session_state.history_log = []
                        st.session_state.last_activity = accounts[space_id]["last_activity"]
                        st.session_state.logged_in = True
                        st.rerun()
    st.stop()
# ==========================================
# SCREEN 2: SIDEBAR & TOP DASHBOARD BAR
# ==========================================
mem = geniffy_client.space(st.session_state.user_space)
initials = "".join([w[0].upper() for w in st.session_state.user_name.split()[:2]]) or "U"

with st.sidebar:
    st.markdown(SPROUT_LOGO_SVG, unsafe_allow_html=True)
    st.markdown(f"<div style='display:flex;align-items:center;margin-bottom:0.8rem;'><div class='avatar-circle' style='border:2px solid #FFF;'>{initials}</div><div><strong>{st.session_state.user_name}</strong><br><span style='font-size:0.78rem;color:#F7F8F3;'>{st.session_state.user_email}</span></div></div>", unsafe_allow_html=True)
    st.divider()
    if "active_nav" not in st.session_state:
        st.session_state.active_nav = "Home & New Form"

    menu_items = [
        ("⌂ Home & New Form", "Home & New Form"),
        ("📄 My Documents", "My Documents"),
        ("📋 Past Forms Filled", "Past Forms Filled"),
        ("↺ Update History", "Update History")
    ]
    for label, page_name in menu_items:
        is_active = (st.session_state.active_nav == page_name)
        if st.button(
            label,
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state.active_nav = page_name
            st.rerun()

    nav = st.session_state.active_nav

# Greeting Header + Search & Memory Toggle Card
st.markdown(f"### Welcome back, {st.session_state.user_name}!")

with st.container(border=True, key="newform_card"):
    top_c1, top_c2 = st.columns([3.2, 1.1])
    with top_c1:
        search_query = st.text_input("Search", placeholder="Search stored documents, past forms, or templates...", label_visibility="collapsed")
    with top_c2:
        memory_enabled = st.toggle("Memory Shield", value=True)

# 4 Metric Cards Row (Matching Mockup)
m1, m2, m3, m4 = st.columns(4)
with m1:
    count_forms = len(st.session_state.submitted_forms) if memory_enabled else 0
    st.markdown(f"<div class='stat-card'><div class='stat-label'>Total Forms</div><div class='stat-value'>{count_forms} Filled</div></div>", unsafe_allow_html=True)
with m2:
    count_docs = len(st.session_state.docs_vault) if memory_enabled else 0
    st.markdown(f"<div class='stat-card'><div class='stat-label'>Documents Stored</div><div class='stat-value'>{count_docs} Files</div></div>", unsafe_allow_html=True)
with m3:
    shield_txt = "Active" if memory_enabled else "Off (Locked)"
    st.markdown(f"<div class='stat-card'><div class='stat-label'>Memory Shield</div><div class='stat-value'>{shield_txt}</div></div>", unsafe_allow_html=True)
with m4:
    st.markdown(f"<div class='stat-card'><div class='stat-label'>Last Activity</div><div class='stat-value'>{st.session_state.last_activity}</div></div>", unsafe_allow_html=True)

st.write("")

# Top Search Bar Logic (Respects Memory Shield OFF!)
if search_query.strip():
    with st.container(border=True, key="search_card"):
        st.markdown(f"**Search Results for `{search_query}`**")
        if not memory_enabled:
            st.warning("Memory Shield is OFF. Turn Memory Shield ON to search your stored documents and past forms.")
        else:
            # Normalize "10 th" -> "10" and "10th" -> "10" so spaces or suffixes never break search
            clean_q = re.sub(r"(\d+)\s*(st|nd|rd|th)\b", r"\1", search_query.strip().lower())
            q_words = [w for w in clean_q.split() if len(w) > 1]

            matched_docs = []
            for d in st.session_state.docs_vault:
                doc_blob = re.sub(r"(\d+)\s*(st|nd|rd|th)\b", r"\1", f"{d['type']} {d['name']} {d['note']} {d['file_name']}".lower())
                if q_words and all(w in doc_blob for w in q_words):
                    matched_docs.append(d)

            if matched_docs:
                for idx_s, md in enumerate(matched_docs):
                    status_icon = "⚠️" if md["status"] == "Needs Update" else "✅"
                    with st.expander(f"{status_icon} {md['type']} — {md['name']} ({md['status']})", expanded=True):
                        st.markdown(f"**Applicant Name:** `{md['name']}`")
                        st.markdown(f"**Issue Date / Validity:** `{md['date']}`")
                        st.markdown(f"**File Attached:** `{md['file_name']}`")
                        st.markdown(f"**Verification Note:** {md['note']}")
                        fpath = d.get("file_path", "")
                    if fpath and os.path.exists(fpath):
                        if fpath.lower().endswith((".png", ".jpg", ".jpeg")):
                            st.image(fpath, width=300)
                        vc1, vc2 = st.columns(2)
                        with vc1:
                            if st.button(f"Open {d['file_name']}", key=f"open_vault_{idx}", use_container_width=True):
                                os.startfile(fpath)
                        with vc2:
                            with open(fpath, "rb") as orig_f:
                                st.download_button(
                                    f"Download {d['file_name']}",
                                    data=orig_f.read(),
                                    file_name=d["file_name"],
                                    mime=d.get("mime", "application/octet-stream"),
                                    key=f"vault_dl_{idx}",
                                    use_container_width=True
                                )

            else:
                st.warning("Not Found")
st.divider()

# ==========================================
# VIEW 1: HOME & NEW FORM
# ==========================================
if nav == "Home & New Form":
    if not memory_enabled:
        st.warning("Memory Shield is currently OFF. Stored documents, past forms, and personalized autofill are hidden until you turn Memory Shield ON.")

    st.subheader("Recent Form Filled")
    if not memory_enabled:
        st.info("Recent form activity is hidden while Memory Shield is OFF.")
    elif not st.session_state.submitted_forms:
        st.info("No forms filled yet.")
    else:
        latest = st.session_state.submitted_forms[-1]
        st.markdown(
            f"<div class='folder-tile' style='background:#FFFFFF !important;'><strong>{latest['portal']}</strong> &nbsp;<span class='pill-ok'>Latest · {latest['date']}</span><br>"
            f"<span style='font-size:0.88rem;color:#374151;'>Applicant: {latest['name']} · {latest['docs']}</span></div>",
            unsafe_allow_html=True
        )

    st.write("")
    st.subheader("Fill a New Form")

    with st.container(border=True, key="upload_card"):
        form_col1, form_col2 = st.columns([1.15, 1.15])
        with form_col1:
            mode_tab1, mode_tab2 = st.tabs(["Upload Form Photo", "Verify Draft Entries"])
            with mode_tab1:
                new_form_title = st.text_input("Form Title", placeholder="e.g., SVMCM Scholarship / College Form")
                form_image = st.file_uploader("Upload Form Photo (JPG, PNG)", type=["jpg", "jpeg", "png"])
                if form_image:
                    st.image(form_image, use_container_width=True)
                extra_form_text = st.text_area("Form Fields (Optional)", height=85, placeholder="e.g., Name, Father's Name, Roll No, Income Date...")
            with mode_tab2:
                draft_portal = st.text_input("Portal / Form Name", placeholder="e.g., SVMCM Renewal 2026")
                draft_name = st.text_input("Draft Name Entered", placeholder="e.g., Md. Srija Dutta")
                draft_cert = st.text_input("Attached Certificate Date", placeholder="e.g., BDO Income Certificate May 2026")
                if draft_portal or draft_name:
                    new_form_title = draft_portal or new_form_title
                    extra_form_text = f"Draft Name='{draft_name}', Certificate='{draft_cert}'"



        with form_col2:
            st.markdown("**Required Files & Handwritten Details**")
            if st.button("Prepare Form Details", type="primary", use_container_width=True):
                if not memory_enabled:
                    st.error("Memory Shield is OFF. Folio cannot read your personal vault, verify document expiry dates, or fill in your details without persistent memory.")
                elif not new_form_title and not form_image and not extra_form_text:
                    st.warning("Add a form title or upload a form photo.")
                else:
                    with st.spinner("Checking your documents..."):
                        vault_summary = ""
                        if st.session_state.docs_vault:
                            vault_summary = "\n".join([
                                f"- {d['type']}: Name='{d['name']}', Date='{d['date']}', Status='{d['status']}', Note='{d['note']}'"
                                for d in st.session_state.docs_vault
                            ])

                        form_desc = new_form_title or (form_image.name if form_image else "Application Form")
                        ask_prompt = (
                            f"Applicant Full Name is '{st.session_state.user_name}'. "
                            f"Form being filled: '{form_desc}'. "
                            f"Form fields: '{extra_form_text or 'Applicant Name, Guardian Name, Address, Roll No, Income Certificate, Bank Details'}'. "
                            f"Stored documents:\n{vault_summary}\n\n"
                            "Give two short, clear sections:\n"
                            "1. Required Files to Attach (mark [Ready] if valid in stored documents, [UPDATE NEEDED] if expired/mismatched, or [Not Found] if missing).\n"
                            "2. Exact Details to Fill In (use exact values from stored documents and Applicant Full Name, or write 'Not Found' if missing)."
                        )

                        try:
                            raw_res = mem.ask(ask_prompt)
                            clean_ans = getattr(raw_res, "answer", None) or str(raw_res)
                            st.markdown(clean_ans)
                        except Exception:
                            st.markdown("### 1. Required Files to Attach")
                            if not st.session_state.docs_vault:
                                st.warning("- **[Not Found]** Upload your Admit Card, Aadhaar, and Income Certificate in **My Documents**.")
                            else:
                                for d in st.session_state.docs_vault:
                                    tag = "**[UPDATE NEEDED]**" if d["status"] == "Needs Update" else "**[Ready]**"
                                    st.markdown(f"- {tag} **{d['type']}** — `{d['file_name']}` ({d['note']})")

                            st.markdown("### 2. Exact Details to Fill In")
                            st.markdown(f"- **Applicant Full Name:** `{st.session_state.user_name}`")
                            for d in st.session_state.docs_vault:
                                st.markdown(f"- **{d['type']} Name / Date:** `{d['name']}` (`{d['date']}`)")

            st.divider()
            if st.button("Save to Past Forms Filled", use_container_width=True):
                if not memory_enabled:
                    st.warning("Turn Memory Shield ON to archive completed forms.")
                elif not new_form_title.strip():
                    st.warning("Enter a Form Title before saving.")
                else:
                    try:
                        now_str = datetime.now().strftime("%d %b %Y")
                        time_str = datetime.now().strftime("Today, %I:%M %p")
                        rec = f"Past Form [{new_form_title.strip()}] ({now_str}): Applicant='{st.session_state.user_name}', Notes='{extra_form_text}'."
                        with st.spinner("Saving form..."):
                            src = mem.memories.add(rec)
                            mem.sources.wait(src.id)
                        doc_lines = [
                            f"- **[{d['status']}] {d['type']}** — Name: `{d['name']}` | Date: `{d['date']}` | File: `{d['file_name']}`"
                            for d in st.session_state.docs_vault
                        ]
                        docs_report = "\n".join(doc_lines) if doc_lines else "- No vault documents attached."

                        auto_breakdown = (
                            f"### 1. Required Files to Attach\n{docs_report}\n\n"
                            f"### 2. Exact Details to Fill In\n"
                            f"- **Applicant Full Name:** `{st.session_state.user_name}`\n"
                            f"- **Form / Portal:** `{new_form_title.strip()}`\n"
                            f"- **Notes / Fields:** `{extra_form_text or 'All standard fields matched with verified vault records.'}`"
                        )
                        final_breakdown = st.session_state.get("last_prep_output") or auto_breakdown

                        st.session_state.submitted_forms.append({
                            "portal": new_form_title.strip(),
                            "name": st.session_state.user_name,
                            "docs": f"{len(st.session_state.docs_vault)} Vault Doc(s)",
                            "docs_report": docs_report,
                            "prep_notes": final_breakdown,
                            "date": now_str
                        })
                        st.session_state.last_prep_output = ""
                    except Exception:
                        st.error("Could not save form right now. Please try again.")

# ==========================================
# VIEW 2: MY DOCUMENTS
# ==========================================
elif nav == "My Documents":
    if not memory_enabled:
        st.warning("Memory Shield is OFF. Turn Memory Shield ON to view, upload, or replace your documents.")
        st.stop()

    col_upload, col_files = st.columns([1.05, 1.25])

    with col_upload:
        st.subheader("Upload Document")
        with st.container(border=True, key="upload_card"):
            doc_type = st.selectbox("Document Type", [
                "Madhyamik (10th) Admit Card",
                "HS (12th) Marksheet",
                "Aadhaar Card",
                "Bank Passbook",
                "BDO Income Certificate",
                "Caste / Domicile Certificate",
                "College ID Card"
            ])
            doc_name = st.text_input("Name on Document", value=st.session_state.user_name)
            doc_issue_date = st.text_input("Issue Date / Validity", placeholder="e.g., Issued 10 May 2026 (6 months)")
            doc_file = st.file_uploader("Upload File (PDF, PNG, JPG, TXT)", type=["pdf", "txt", "png", "jpg", "jpeg"])
            doc_extra = st.text_input("Note (Optional)", placeholder="e.g., Passbook prints abbreviated name")

            if st.button("Check & Save Document", type="primary", use_container_width=True):
                if not doc_name.strip():
                    st.warning("Enter the name printed on the document.")
                else:
                    with st.spinner("Verifying document owner, name match & expiration date..."):
                        date_low = doc_issue_date.lower()
                        note_low = doc_extra.lower()
                        entered_name_clean = re.sub(r"\s+", " ", doc_name.strip().lower())
                        account_name_clean = re.sub(r"\s+", " ", st.session_state.user_name.strip().lower())
                        account_parts = [p for p in account_name_clean.split() if len(p) > 2]

                        is_outdated = False
                        reason = ""
                        extracted_file_text = ""

                        # 1. Check if the Name on Document box matches the signed-in account holder
                        if entered_name_clean != account_name_clean:
                            is_outdated = True
                            reason = f"Name mismatch: Entered '{doc_name.strip()}', which does not match account holder '{st.session_state.user_name}'."

                        # 2. If a file is uploaded, verify the file itself actually belongs to the signed-in account holder
                        elif doc_file is not None:
                            fname_low = doc_file.name.lower()
                            raw_bytes = doc_file.getvalue()

                            if fname_low.endswith(".txt"):
                                extracted_file_text = raw_bytes.decode("utf-8", errors="ignore").lower()
                                if not all(p in extracted_file_text for p in account_parts):
                                    is_outdated = True
                                    reason = f"Wrong document owner: Text inside '{doc_file.name}' does not match '{st.session_state.user_name}'."

                            elif fname_low.endswith(".pdf"):
                                extracted_file_text = re.sub(r"[^a-zA-Z0-9\s\.\-\/]", " ", raw_bytes.decode("latin-1", errors="ignore")).lower()
                                if len(extracted_file_text.strip()) > 15 and not all(p in extracted_file_text for p in account_parts):
                                    is_outdated = True
                                    reason = f"Wrong document owner: PDF '{doc_file.name}' does not belong to '{st.session_state.user_name}'."

                            elif fname_low.endswith((".png", ".jpg", ".jpeg")):
                                try:
                                    import io
                                    pil_img = Image.open(io.BytesIO(raw_bytes))
                                    ocr_resp = ai_client.models.generate_content(
                                        model="gemini-3.5-flash-lite",
                                        contents=[
                                            "Extract ONLY the full name of the person printed on this document image. If no person name is visible, reply NO_NAME.",
                                            pil_img
                                        ]
                                    )
                                    found_name = (ocr_resp.text or "").strip()
                                    extracted_file_text = found_name.lower()
                                    if "no_name" in extracted_file_text or not found_name:
                                        is_outdated = True
                                        reason = f"Could not verify owner name on '{doc_file.name}'."
                                    elif not all(p in extracted_file_text for p in account_parts):
                                        is_outdated = True
                                        reason = f"Name mismatch: Document shows '{found_name}', not '{st.session_state.user_name}'."
                                except Exception:
                                    is_outdated = True
                                    reason = f"Owner mismatch: '{doc_file.name}' could not be verified for {st.session_state.user_name}."

                        # 3. Check 6-month Income Certificate expiration
                        if not is_outdated and "income" in doc_type.lower() and any(m in date_low or m in extracted_file_text for m in ["jan", "feb", "mar", "apr", "may", "jun", "2025", "expired"]):
                            is_outdated = True
                            reason = "Income Certificate is older than 6 months (expired)."

                        # 4. Check abbreviation / manual mismatch notes
                        if not is_outdated and ("md." in entered_name_clean or "md." in extracted_file_text or any(w in note_low for w in ["mismatch", "expired", "old", "wrong", "mistake"])):
                            is_outdated = True
                            reason = doc_extra or "Document mismatch or issue detected — update required."

                        status_label = "Needs Update" if is_outdated else "Up to Date"
                        note_display = reason if is_outdated else (doc_extra or f"Verified & matches {st.session_state.user_name}.")
                        try:
                            fact = f"Document [{doc_type}]: Name='{doc_name.strip()}', Date='{doc_issue_date}', Status='{status_label}', Note='{note_display}'."
                            src = mem.memories.add(fact)
                            mem.sources.wait(src.id)

                            if doc_file and doc_file.name.lower().endswith((".pdf", ".txt")) and doc_file.size > 0:
                                tmp_name = f"temp_{doc_file.name}"
                                with open(tmp_name, "wb") as f:
                                    f.write(doc_file.getbuffer())
                                try:
                                    f_src = mem.memories.add_file(tmp_name)
                                    mem.sources.wait(f_src.id)
                                except Exception:
                                    pass
                                finally:
                                    if os.path.exists(tmp_name):
                                        os.remove(tmp_name)
                            saved_file_path = ""
                            saved_mime = "application/octet-stream"
                            if doc_file is not None:
                                os.makedirs("uploaded_vault_files", exist_ok=True)
                                safe_fname = f"{st.session_state.user_space}_{doc_file.name}"
                                saved_file_path = os.path.abspath(os.path.join("uploaded_vault_files", safe_fname))
                                with open(saved_file_path, "wb") as f:
                                    f.write(doc_file.getvalue())
                                saved_mime = doc_file.type or "application/octet-stream"

                            st.session_state.docs_vault = [d for d in st.session_state.docs_vault if d["type"] != doc_type]
                            st.session_state.docs_vault.append({
                                "type": doc_type,
                                "name": doc_name.strip(),
                                "date": doc_issue_date,
                                "status": status_label,
                                "note": note_display,
                                "source_id": src.id,
                                "file_name": doc_file.name if doc_file else "Manual Entry",
                                "file_path":saved_file_path,
                                "mime":saved_mime                           
                             })
                            st.session_state.history_log.append({
                                "time": datetime.now().strftime("%d %b, %I:%M %p"),
                                "action": f"Uploaded **{doc_type}** ({status_label})"
                            })
                            st.session_state.last_activity = datetime.now().strftime("Today, %I:%M %p")
                            save_user_cache()
                            st.rerun()
                        except Exception:
                            st.error("Unable to connect to Geniffy memory. Check your .env keys and internet connection.")

    with col_files:
        st.subheader("Accessible Files")
        if not st.session_state.docs_vault:
            st.info("No files uploaded yet.")
        else:
            for idx, d in enumerate(st.session_state.docs_vault):
                pill = "pill-warn" if d["status"] == "Needs Update" else "pill-ok"
                st.markdown(
                    f"<div class='folder-tile'><strong>{d['type']}</strong> &nbsp;<span class='{pill}'>{d['status']}</span><br>"
                    f"<span style='font-size:0.9rem;'><strong>Name:</strong> {d['name']} &nbsp;|&nbsp; <strong>Date:</strong> {d['date']}</span><br>"
                    f"<span style='font-size:0.83rem;color:#4B5563;'>{d['file_name']} · {d['note']}</span></div>",
                    unsafe_allow_html=True
                )

                # Clickable Drawer to View Full Document Details (and Replace if Needs Update)
                drawer_label = f"Replace / Update {d['type']}" if d["status"] == "Needs Update" else f"View Full Details — {d['type']}"
                with st.expander(drawer_label, expanded=(d["status"] == "Needs Update")):
                    st.markdown(f"**Printed Name:** `{d['name']}` &nbsp;|&nbsp; **Issue Date:** `{d['date']}`")
                    st.markdown(f"**Source File:** `{d['file_name']}` &nbsp;|&nbsp; **Status:** `{d['status']}`")
                    st.caption(f"Verification Note: {d['note']}")
                   
                    if d["status"] == "Needs Update":
                        st.divider()
                        new_file = st.file_uploader("Upload Replacement File", type=["pdf", "txt", "png", "jpg", "jpeg"], key=f"upd_file_{idx}")
                        if st.button("Replace File Now", key=f"upd_btn_{idx}", type="primary"):
                            if new_file is None:
                                st.warning("Please select a replacement file first.")
                            else:
                                with st.spinner("Replacing outdated file in Geniffy..."):
                                    try:
                                        if d.get("source_id"):
                                            try:
                                                mem.forget(d["source_id"])
                                            except Exception:
                                                pass
                                        rep_date = datetime.now().strftime("Verified %d %b %Y")
                                        updated_fact = f"Document [{d['type']}]: Name='{st.session_state.user_name}', Date='{rep_date}', Status='Up to Date'."
                                        new_src = mem.memories.add(updated_fact)
                                        mem.sources.wait(new_src.id)

                                        os.makedirs("uploaded_vault_files", exist_ok=True)
                                        safe_fname = f"{st.session_state.user_space}_{new_file.name}"
                                        rep_path = os.path.abspath(os.path.join("uploaded_vault_files", safe_fname))
                                        with open(rep_path, "wb") as f:
                                            f.write(new_file.getvalue())
                                        rep_mime = new_file.type or "application/octet-stream"

                                        st.session_state.docs_vault[idx] = {
                                            "type": d["type"],
                                            "name": st.session_state.user_name,
                                            "date": rep_date,
                                            "status": "Up to Date",
                                            "note": f"Replaced & verified on {datetime.now().strftime('%d %b %Y')}",
                                            "source_id": new_src.id,
                                            "file_name": new_file.name,
                                            "file_path": rep_path,
                                            "mime": rep_mime
                                        }
                                        st.session_state.history_log.append({
                                            "time": datetime.now().strftime("%d %b, %I:%M %p"),
                                            "action": f"Replaced **{d['type']}** with `{new_file.name}`"
                                        })
                                        st.session_state.last_activity = datetime.now().strftime("Today, %I:%M %p")
                                        save_user_cache()
                                        st.rerun()
                                    except Exception:
                                        st.error("File replacement failed. Please try again.")

# ==========================================
# VIEW 3: PAST FORMS FILLED
# ==========================================
elif nav == "Past Forms Filled":
    st.subheader("Past Forms Filled")
    if not memory_enabled:
        st.warning("Memory Shield is OFF. Turn Memory Shield ON to view your past forms.")
    elif not st.session_state.submitted_forms:
        st.info("No forms saved yet.")
    else:
        for idx_f, sf in enumerate(reversed(st.session_state.submitted_forms)):
            st.markdown(
                f"<div class='folder-tile' style='background:#FFFFFF !important;'><strong>{sf['portal']}</strong> &nbsp;<span class='pill-ok'>Completed · {sf['date']}</span><br>"
                f"<span style='font-size:0.9rem;'>Applicant: {sf['name']} · {sf['docs']}</span></div>",
                unsafe_allow_html=True
            )
            with st.expander(f"View Form Details — {sf['portal']}"):
                st.markdown(f"**Applicant:** `{sf['name']}` &nbsp;|&nbsp; **Submitted Date:** `{sf['date']}`")
                st.divider()
                st.markdown(sf.get("prep_notes", "No scanned form breakdown saved for this entry."))
                if sf.get("docs_report"):
                    st.markdown("#### Documents Snapshot at Submission")
                    st.markdown(sf["docs_report"])

# ==========================================
# VIEW 4: UPDATE HISTORY
# ==========================================
elif nav == "Update History":
    if not memory_enabled:
        st.warning("Memory Shield is OFF. Turn Memory Shield ON to view your update history.")
        st.stop()

    h_col1, h_col2 = st.columns([1.3, 1])
    with h_col1:
        hc1, hc2 = st.columns([3, 1])
        with hc1:
            st.subheader("Update & Activity History")
        with hc2:
            if st.session_state.history_log and st.button("Clear Log", key="clear_hist_btn", use_container_width=True):
                st.session_state.history_log = []
                save_user_cache()
                st.rerun()

        with st.container(border=True, height=350, key="history_card"):
            if not st.session_state.history_log:
                st.caption("No activity logged yet.")
            else:
                for entry in reversed(st.session_state.history_log[-15:]):
                    st.markdown(f"- `{entry['time']}` — {entry['action']}")

    with h_col2:
        st.subheader("Pending Updates")
        with st.container(border=True, key="pending_card"):
            pending = [d for d in st.session_state.docs_vault if d["status"] == "Needs Update"]
            if not pending:
                st.success("All documents are up to date.")
            else:
                for p in pending:
                    st.warning(f"**{p['type']}**: {p['note']}")
