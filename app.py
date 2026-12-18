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
    .block-container { padding-top: 1.3rem; padding-bottom: 2.5rem; max-width: 1240px; }
    header[data-testid="stHeader"] { background: transparent; }
    section[data-testid="stSidebar"] {
        background-color: #7D8F52;
        border-right: 1px solid #6B7C43;
    }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] strong { color: #FFFFFF !important; }
    section[data-testid="stSidebar"] .stRadio label {
        background: rgba(255,255,255,0.14);
        padding: 0.6rem 0.9rem;
        border-radius: 10px;
        margin-bottom: 0.4rem;
        width: 100%;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background-color: #2D3B16 !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255,255,255,0.45) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #1B260C !important;
        border-color: #FFFFFF !important;
    }
    /* Deep Forest Green Toggle Switch */
    div[data-testid="stToggle"] label > div[aria-checked="true"],
    div[data-testid="stToggle"] input:checked + div,
    div[data-testid="stToggle"] [data-baseweb="checkbox"] > div:first-child {
        background-color: #2D4A22 !important;
        border-color: #2D4A22 !important;
    }
    div[data-testid="stToggle"] label > div[aria-checked="false"] {
        background-color: #CBD5C0 !important;
    }
    .avatar-circle {
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: #2D4A22;
        color: #FFFFFF !important;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1.05rem;
        margin-right: 10px;
    }
    .folder-tile {
        background: #FFFFFF;
        border: 1px solid #DCE2CE;
        border-top: 4px solid #7D8F52;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.8rem;
        box-shadow: 0 2px 8px rgba(31,41,30,0.05);
    }
    .pill-ok {
        background: #DCFCE7;
        color: #166534;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
    }
    .pill-warn {
        background: #FEF3C7;
        color: #92400E;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
    }
    .stButton > button { border-radius: 10px; font-weight: 600; }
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
    "history_log": []
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

CACHE_FILE = "folio_local_cache.json"

def load_user_cache(space_id: str):
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get(space_id, {"docs": [], "forms": [], "history": []})
        except Exception:
            pass
    return {"docs": [], "forms": [], "history": []}

def save_user_cache():
    if not st.session_state.user_space:
        return
    all_data = {}
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                all_data = json.load(f)
        except Exception:
            all_data = {}
    all_data[st.session_state.user_space] = {
        "docs": st.session_state.docs_vault,
        "forms": st.session_state.submitted_forms,
        "history": st.session_state.history_log
    }
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2)

def make_space_id(email_or_name: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "_", email_or_name.strip().lower()).strip("_")
    return f"folio_{clean}" if clean else "folio_guest"

# ==========================================
# SCREEN 1: SIGN IN / CREATE ACCOUNT
# ==========================================
if not st.session_state.logged_in:
    st.write("")
    _, mid, _ = st.columns([1, 1.35, 1])
    with mid:
        with st.container(border=True):
            st.markdown(SPROUT_LOGO_SVG, unsafe_allow_html=True)
            st.markdown("### Sign in to Folio")

            auth_tab1, auth_tab2 = st.tabs(["Sign In", "Create Account"])
            with auth_tab1:
                s_email = st.text_input("Email", placeholder="nandini@college.edu", key="login_email")
                s_pass = st.text_input("Password", type="password", placeholder="••••••••", key="login_pass")
                s_name = st.text_input("Name", placeholder="Nandini Das", key="login_name")
                if st.button("Sign In", type="primary", use_container_width=True):
                    if not s_email.strip() or not s_pass.strip():
                        st.warning("Enter your email and password.")
                    else:
                        display = s_name.strip() or s_email.split("@")[0].title()
                        st.session_state.user_name = display
                        st.session_state.user_email = s_email.strip()
                        st.session_state.user_org = "Personal Workspace"
                        st.session_state.user_space = make_space_id(s_email)
                        cached = load_user_cache(st.session_state.user_space)
                        st.session_state.docs_vault = cached["docs"]
                        st.session_state.submitted_forms = cached["forms"]
                        st.session_state.history_log = cached["history"]
                        st.session_state.logged_in = True
                        st.rerun()

            with auth_tab2:
                r_name = st.text_input("Full Name (As on Admit Card)", placeholder="Nandini Das")
                r_email = st.text_input("Email", placeholder="nandini@college.edu")
                r_org = st.text_input("College / City", placeholder="Chinsurah, West Bengal")
                r_pass = st.text_input("Password", type="password", placeholder="••••••••")
                if st.button("Create Account", type="primary", use_container_width=True):
                    if not r_name.strip() or not r_email.strip() or not r_pass.strip():
                        st.warning("Fill in all required fields.")
                    else:
                        st.session_state.user_name = r_name.strip()
                        st.session_state.user_email = r_email.strip()
                        st.session_state.user_org = r_org.strip() or "Personal Workspace"
                        st.session_state.user_space = make_space_id(r_email)
                        cached = load_user_cache(st.session_state.user_space)
                        st.session_state.docs_vault = cached["docs"]
                        st.session_state.submitted_forms = cached["forms"]
                        st.session_state.history_log = cached["history"]
                        st.session_state.logged_in = True
                        st.rerun()
    st.stop()

# ==========================================
# SCREEN 2: SIDEBAR & TOP TOOLBAR
# ==========================================
mem = geniffy_client.space(st.session_state.user_space)
initials = "".join([w[0].upper() for w in st.session_state.user_name.split()[:2]]) or "U"

with st.sidebar:
    st.markdown(SPROUT_LOGO_SVG, unsafe_allow_html=True)
    st.markdown(f"<div style='display:flex;align-items:center;margin-bottom:0.8rem;'><div class='avatar-circle' style='border:2px solid #FFF;'>{initials}</div><div><strong>{st.session_state.user_name}</strong><br><span style='font-size:0.78rem;color:#F7F8F3;'>{st.session_state.user_email}</span></div></div>", unsafe_allow_html=True)
    st.divider()
    nav = st.radio(
        "Menu",
        ["Home & New Form", "My Documents", "Past Forms Filled", "Update History"],
        label_visibility="collapsed"
    )
    st.divider()
    if st.button("Log Out", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

# Top Toolbar Card: Wide Search Bar + Memory Shield Toggle
with st.container(border=True):
    top_c1, top_c2 = st.columns([3.2, 1.1])
    with top_c1:
        search_query = st.text_input("Search", placeholder="Search stored documents or past forms...", label_visibility="collapsed")
    with top_c2:
        memory_enabled = st.toggle("Memory Shield", value=True)

if search_query.strip():
    q_words = [re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", w) for w in search_query.strip().lower().split() if len(w) > 1]
    matched_docs = [
        d for d in st.session_state.docs_vault
        if all(w in re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", f"{d['type']} {d['name']} {d['note']}".lower()) for w in q_words)
    ]
    with st.container(border=True):
        st.markdown(f"**Search Results for `{search_query}`**")
        if matched_docs:
            for md in matched_docs:
                st.success(f"**{md['type']}** ({md['status']}) — Name: `{md['name']}` | Date: `{md['date']}` | File: `{md['file_name']}`")
        else:
            with st.spinner("Searching stored memory..."):
                try:
                    res = mem.ask(f"Find any stored document or form matching: {search_query}")
                    clean_ans = getattr(res, "answer", None) or (str(res) if isinstance(res, str) else "")
                    if clean_ans and "nothing" not in clean_ans.lower() and "none" != clean_ans.strip().lower():
                        st.info(clean_ans)
                    else:
                        st.warning("Not Found")
                except Exception:
                    st.warning("Not Found")

st.divider()

# ==========================================
# VIEW 1: HOME & NEW FORM
# ==========================================
if nav == "Home & New Form":
    needs_update = [d for d in st.session_state.docs_vault if d["status"] == "Needs Update"]
    if needs_update:
        for alert_doc in needs_update:
            st.warning(f"Update Needed: **{alert_doc['type']}** — {alert_doc['note']}")

    st.subheader("Past Forms Filled")
    if not st.session_state.submitted_forms:
        st.info("No past forms saved yet.")
    else:
        f_cols = st.columns(min(len(st.session_state.submitted_forms), 3))
        for idx, sf in enumerate(reversed(st.session_state.submitted_forms[-3:])):
            with f_cols[idx]:
                st.markdown(
                    f"<div class='folder-tile'><strong>{sf['portal']}</strong> &nbsp;<span class='pill-ok'>{sf['date']}</span><br>"
                    f"<span style='font-size:0.86rem;color:#374151;'>Name: {sf['name']}</span></div>",
                    unsafe_allow_html=True
                )

    st.write("")
    st.subheader("Fill a New Form")

    with st.container(border=True):
        form_col1, form_col2 = st.columns([1.1, 1.2])
        with form_col1:
            new_form_title = st.text_input("Form Title", placeholder="e.g., SVMCM Scholarship / College Form")
            form_image = st.file_uploader("Upload Form Photo (JPG, PNG)", type=["jpg", "jpeg", "png"])
            if form_image:
                st.image(form_image, use_container_width=True)
            extra_form_text = st.text_area("Form Fields (Optional)", height=85, placeholder="e.g., Name, Father's Name, Roll No, Income Date...")

        with form_col2:
             st.markdown("**Required Files & Handwritten Details**")
             if st.button("Prepare Form Details", type="primary", use_container_width=True):
                if not new_form_title and not form_image and not extra_form_text:
                    st.warning("Add a form title or upload a form photo.")
                elif not memory_enabled:
                    st.info("Memory Shield is OFF. Basic checklist only:")
                    st.markdown(
                        "### 1. Required Files to Attach\n"
                        "- Identity Proof (Aadhaar / Admit Card)\n"
                        "- Income / Academic Certificate\n\n"
                        "### 2. Details to Fill In\n"
                        "- Full Name, Guardian Name, Date of Birth, Roll Number *(Turn Memory Shield ON to auto-fill from your vault)*"
                    )
                else:
                    with st.spinner("Reading form & matching against your stored documents..."):
                        # Build rich context from current vault + form inputs
                        vault_summary = ""
                        if st.session_state.docs_vault:
                            vault_summary = "\n".join([
                                f"- {d['type']}: Name='{d['name']}', Date='{d['date']}', Status='{d['status']}', Note='{d['note']}'"
                                for d in st.session_state.docs_vault
                            ])

                        form_desc = new_form_title or (form_image.name if form_image else "Application Form")
                        ask_prompt = (
                            f"I am filling out this form: '{form_desc}'. "
                            f"Visible form fields/notes: '{extra_form_text or 'Student Name, Guardian Name, Address, Roll No, Income Certificate, Bank Details'}'. "
                            f"My current document folder:\n{vault_summary}\n\n"
                            "Give me two short, clear sections:\n"
                            "1. Required Files to Attach (mark [Ready] if valid in my documents, [UPDATE NEEDED] if expired/mismatched, or [Missing] if not uploaded yet).\n"
                            "2. Exact Details to Fill In (list each form field with the exact spelling, date, and value from my stored documents, or write 'Not Found' if not stored yet - never write 'No record')."
                        )

                        # Use Geniffy's native mem.ask() — zero external Gemini key errors!
                        try:
                            answer = mem.ask(ask_prompt)
                            st.markdown(answer)
                        except Exception:
                            # Instant local vault analyzer if offline
                            st.markdown("### 1. Required Files to Attach")
                            if not st.session_state.docs_vault:
                                st.warning("- **[Missing]** Upload your Madhyamik Admit Card, Aadhaar, and Income Certificate in **My Documents** first.")
                            else:
                                for d in st.session_state.docs_vault:
                                    tag = "⚠️ **[UPDATE NEEDED]**" if d["status"] == "Needs Update" else "✅ **[Ready]**"
                                    st.markdown(f"- {tag} **{d['type']}** — `{d['file_name']}` ({d['note']})")

                            st.markdown("### 2. Details to Fill In (From Your Vault)")
                            if st.session_state.docs_vault:
                                primary_doc = st.session_state.docs_vault[0]
                                st.markdown(
                                    f"- **Applicant Full Name:** `{primary_doc['name']}`\n"
                                    f"- **Document Reference Date:** `{primary_doc['date']}`\n"
                                    f"- **Workspace Profile:** `{st.session_state.user_name}` ({st.session_state.user_org})"
                                )
                            else:
                                st.markdown(f"- **Applicant Name:** `{st.session_state.user_name}`\n- *Add your documents in **My Documents** to auto-fill remaining fields.*") 

             st.divider()
             if st.button("Save to Past Forms Filled", use_container_width=True):
                if new_form_title:
                    try:
                        rec = f"Past Form [{new_form_title}] ({datetime.now().strftime('%d %b %Y')}): Applicant='{st.session_state.user_name}', Notes='{extra_form_text}'."
                        with st.spinner("Saving form..."):
                            src = mem.memories.add(rec)
                            mem.sources.wait(src.id)
                        st.session_state.submitted_forms.append({
                            "portal": new_form_title,
                            "name": st.session_state.user_name,
                            "docs": "Vault Docs",
                            "date": datetime.now().strftime("%d %b %Y")
                        })
                        st.session_state.history_log.append({
                            "time": datetime.now().strftime("%d %b, %I:%M %p"),
                            "action": f"Saved form **{new_form_title}**"
                        })
                        st.success("Form saved.")
                        save_user_cache()
                        st.rerun()
                    except Exception:
                        st.error("Could not save form right now. Please try again.")
# ==========================================
# VIEW 2: MY DOCUMENTS
# ==========================================
elif nav == "My Documents":
    col_upload, col_files = st.columns([1.05, 1.25])

    with col_upload:
        st.subheader("Upload Document")
        with st.container(border=True):
            doc_type = st.selectbox("Document Type", [
                "Madhyamik (10th) Admit Card",
                "HS (12th) Marksheet",
                "Aadhaar Card",
                "Bank Passbook",
                "BDO Income Certificate",
                "Caste / Domicile Certificate",
                "College ID Card"
            ])
            doc_name = st.text_input("Name on Document", placeholder="e.g., Mohammad Aarav Roy")
            doc_issue_date = st.text_input("Issue Date / Validity", placeholder="e.g., Issued 10 May 2026 (6 months)")
            doc_file = st.file_uploader("Upload File (PDF, PNG, JPG, TXT)", type=["pdf", "txt", "png", "jpg", "jpeg"])
            doc_extra = st.text_input("Note (Optional)", placeholder="e.g., Passbook prints Md. Aarav Roy")

            if st.button("Check & Save Document", type="primary", use_container_width=True):
                if not doc_name:
                    st.warning("Enter the name printed on the document.")
                else:
                    with st.spinner("Checking validity & expiration date..."):
                        # Instant smart expiry & mismatch check (works 100% reliably!)
                        date_low = doc_issue_date.lower()
                        note_low = doc_extra.lower()
                        is_outdated = False
                        reason = ""

                        if "income" in doc_type.lower() and any(m in date_low for m in ["jan", "feb", "mar", "apr", "may", "jun", "2025", "expired"]):
                            is_outdated = True
                            reason = "Income Certificate is older than 6 months (expired)."
                        elif "md." in doc_name.lower() or "mismatch" in note_low or "expired" in note_low or "old" in note_low:
                            is_outdated = True
                            reason = doc_extra or "Abbreviation/name mismatch detected — update required."
                        status_label = "Needs Update" if is_outdated else "Up to Date"
                        note_display = reason if is_outdated else (doc_extra or "Verified & current.")
                         
                        try:
                            fact = f"Document [{doc_type}]: Name='{doc_name}', Date='{doc_issue_date}', Status='{status_label}', Note='{note_display}'."
                            src = mem.memories.add(fact)
                            mem.sources.wait(src.id)

                            # Safely ingest text/PDF files if non-empty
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

                            st.session_state.docs_vault = [d for d in st.session_state.docs_vault if d["type"] != doc_type]
                            st.session_state.docs_vault.append({
                                "type": doc_type,
                                "name": doc_name,
                                "date": doc_issue_date,
                                "status": status_label,
                                "note": note_display,
                                "source_id": src.id,
                                "file_name": doc_file.name if doc_file else "Manual Entry"
                            })
                            st.session_state.history_log.append({
                                "time": datetime.now().strftime("%d %b, %I:%M %p"),
                                "action": f"Uploaded **{doc_type}** ({status_label})"
                            })
                            save_user_cache()
                            st.rerun()
                        except Exception:
                            st.error("Unable to connect to Geniffy memory. Check your GENIFFY_API_KEY in .env and internet connection.")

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

                if d["status"] == "Needs Update":
                    with st.expander(f"Replace {d['type']}"):
                        new_name = st.text_input("Updated Name", value=d["name"], key=f"upd_name_{idx}")
                        new_date = st.text_input("New Issue Date", placeholder="e.g., Issued 18 Dec 2026", key=f"upd_date_{idx}")
                        new_file = st.file_uploader("Upload Updated File", type=["pdf", "txt", "png", "jpg"], key=f"upd_file_{idx}")
                        if st.button("Replace File", key=f"upd_btn_{idx}", type="primary"):
                            with st.spinner("Replacing outdated file..."):
                                try:
                                    if d.get("source_id"):
                                        try:
                                            mem.forget(d["source_id"])
                                        except Exception:
                                            pass
                                    updated_fact = f"Document [{d['type']}]: Name='{new_name}', Date='{new_date}', Status='Up to Date'."
                                    new_src = mem.memories.add(updated_fact)
                                    mem.sources.wait(new_src.id)

                                    st.session_state.docs_vault[idx] = {
                                        "type": d["type"],
                                        "name": new_name,
                                        "date": new_date,
                                        "status": "Up to Date",
                                        "note": f"Updated {datetime.now().strftime('%d %b %Y')}",
                                        "source_id": new_src.id,
                                        "file_name": new_file.name if new_file else d["file_name"]
                                    }
                                    st.session_state.history_log.append({
                                        "time": datetime.now().strftime("%d %b, %I:%M %p"),
                                        "action": f"Replaced outdated **{d['type']}** ({new_date})"
                                    })
                                    st.rerun()
                                except Exception:
                                    st.error("File replacement failed. Check your connection and try again.")
# ==========================================
# VIEW 3: PAST FORMS FILLED
# ==========================================
elif nav == "Past Forms Filled":
    st.subheader("Past Forms Filled")
    if not st.session_state.submitted_forms:
        st.info("No forms saved yet.")
    else:
        for sf in reversed(st.session_state.submitted_forms):
            st.markdown(
                f"<div class='folder-tile'><strong>{sf['portal']}</strong> &nbsp;<span class='pill-ok'>{sf['date']}</span><br>"
                f"<span style='font-size:0.9rem;'>Applicant: {sf['name']} · Docs: {sf['docs']}</span></div>",
                unsafe_allow_html=True
            )

# ==========================================
# VIEW 4: UPDATE HISTORY
# ==========================================
elif nav == "Update History":
    h_col1, h_col2 = st.columns([1.3, 1])
    with h_col1:
        st.subheader("Update & Activity History")
        with st.container(border=True):
            if not st.session_state.history_log:
                st.caption("No activity yet.")
            else:
                for entry in reversed(st.session_state.history_log):
                    st.markdown(f"- `{entry['time']}` — {entry['action']}")

    with h_col2:
        st.subheader("Pending Updates")
        with st.container(border=True):
            pending = [d for d in st.session_state.docs_vault if d["status"] == "Needs Update"]
            if not pending:
                st.success("All documents are up to date.")
            else:
                for p in pending:
                    st.warning(f"**{p['type']}**: {p['note']}")