<p align="center">
  <img src="https://studio1hq.com" alt="Buildathon 2026 by Studio1" width="100%" />
</p>

<h1 align="center">Folio — by Team Sprout</h1>

<p align="center">A personal document vault and pre-submission form assistant that remembers your verified documents across months to catch spelling mismatches and expired certificates before you submit.</p>

<p align="center">
  <img src="https://shields.io" alt="Buildathon 2026" />
  <img src="https://shields.io" alt="Problem statement" />
  <img src="https://shields.io" alt="Built with Geniffy" />
</p>

<p align="center">
  <a href="#demo">Demo</a> ·
  <a href="#the-problem">Problem</a> ·
  <a href="#how-geniffy-is-used">Geniffy</a> ·
  <a href="#run-it-locally">Run it</a> ·
  <a href="#team">Team</a>
</p>

---

## Demo

| | |
| --- | --- |
| Video (3 minutes) | [[Paste 3-minute demo video link](https://photos.app.goo.gl/6bXJ1u5osFUMfCp39)] |
| Live app | Local Streamlit app (`streamlit run app.py` at `http://localhost:8501`) |
| Slides (PDF) | [docs/slides.pdf](docs/slides.pdf) |
| Problem statement | PS-06 · Open Innovation ([all statements](https://studio1hq.com)) |

## The problem

College students and families applying for scholarships (such as SVMCM and NSP), university exam forms, and bank KYC updates frequently face silent rejections over minor cross-document mismatches—like `"Md."` on a bank passbook vs. `"Mohammad"` on a Madhyamik Admit Card, or attaching a 6-month BDO Income Certificate that quietly expired. Standard online form validators only check whether a field is blank and have zero memory of a user's actual document history.

We built this to manage our own real scholarship, academic, and KYC applications.

## What we built

**Folio** is an isolated, persistent-memory document workspace that acts as a pre-submission shield before you fill out any official form:

1. **Smart Document Vault (`My Documents`):** Stores baseline records (10th Admit Card, Aadhaar, Bank Passbook, Income Certificate) and automatically flags expired 6-month certificates, name mismatches against the account holder, or wrong-owner uploads as `Needs Update`.
2. **Photo & Draft Form Assistant (`Home & New Form`):** Upload a photo or title of a new form (or enter draft entries) to receive two clear checklists: **Required Files to Attach** (with `[Ready]` / `[UPDATE NEEDED]` status) and **Exact Details to Fill In**.
3. **In-Place File Replacement & Audit Trail (`Update History`):** Replaces outdated files cleanly via Geniffy's `forget()` workflow while keeping a timestamped log of every change, alongside a **Memory Shield ON/OFF** toggle that proves persistent memory is essential.

## How Geniffy is used

| Step | What happens | Code |
| --- | --- | --- |
| Save | Stores verified document metadata, issue dates, uploaded files, and completed forms into the user's isolated Geniffy space via `mem.memories.add()`, `add_file()`, and `sources.wait()` | [app.py](app.py) |
| Return | Restores the user's workspace, document statuses, and form history across sessions when logging back in with `client.space(user_id)` | [app.py](app.py) |
| Retrieve | Recalls stored document facts, expiry alerts, and verified spellings via `mem.ask()` and `mem.briefing()` when searching or preparing a new form | [app.py](app.py) |
| Continue | Retires outdated or mismatched records via `mem.forget()` upon file replacement while preserving the audit log—and demonstrates complete recall loss when **Memory Shield** is toggled OFF | [app.py](app.py) |

- **Spaces:** One isolated Geniffy space per user (`folio_<sanitized_email>` via `client.space()`), ensuring each applicant's documents stay strictly separated.
- **Data:** Test and consented user records only, each user's memory isolated by email space, and in-app file replacement / deletion (`mem.forget()`) supported.
- **Built with Geniffy (MCP):** Developed in VS Code connected to Geniffy via MCP (`mcp_proof.png` included in repository).

## Impact

- Saves **20+ minutes** of manual cross-checking across WhatsApp chats, phone galleries, and old PDFs per application form.
- Eliminates avoidable scholarship and KYC rejections caused by expired 6-month income certificates or accidental name spelling conflicts.

## How it works

[Architecture](docs/architecture.png.png)

When a user signs in, **Streamlit (`app.py`)** connects to their isolated **Geniffy memory space (`client.space`)**. Document uploads are verified for account-holder name consistency (using **Google Gemini Vision** for images and text parsing for PDFs/TXT) and 6-month expiration rules before being indexed in **Geniffy** (`memories.add` / `add_file`). When preparing a new form, Geniffy retrieves stored facts (`mem.ask`) to output verified entries and attachment alerts—and when an outdated file is replaced, `mem.forget()` removes stale records from active memory.

## Project structure

    .
    ├── README.md # Project documentation
    ├── .env.example # Required API key placeholders (no real values)
    ├── .gitignore # Excludes .env, local cache, and uploaded_vault_files/
    ├── requirements.txt # Python dependencies
    ├── app.py # Streamlit UI, document verification & Geniffy memory logic
    ├── mcp_proof.png # Screenshot proof of Geniffy MCP connected in VS Code
    ├── .streamlit/
    │ └── config.toml # Custom olive & cream theme configuration
    └── docs/
        ├── slides.pdf # Buildathon presentation template, filled in
        └── architecture.png # System architecture diagram

## Run it locally

    git clone https://github.com
    cd Folio
    cp .env.example .env # add GENIFFY_API_KEY and GEMINI_API_KEY
    pip install -r requirements.txt
    streamlit run app.py

Never commit `.env`. Keep `GENIFFY_API_KEY` in server code only.

## Tech stack

| Layer | Choice |
| --- | --- |
| Frontend | Python · Streamlit (Custom CSS & Theme) |
| Backend | Python · Geniffy Python SDK (`client.space`, `add`, `add_file`, `ask`, `forget`) |
| AI model | Google Gemini (`gemini-3.5-flash-lite` via `google-genai`) |
| Memory | Geniffy Persistent Memory + VS Code MCP |

## Team

| Name | Role | GitHub |
| --- | --- | --- |
|Srijani Nandi | Architecture, Streamlit UI & Geniffy SDK Integration | [@nandisrijani07](https://github.com) |
|Suhita Banerjee | User Workflows, Testing, Documentation & Pitch | [@suhitabanerjee26](https://github.com) |

## Submission checklist

- [x] The demo shows save, return, retrieve and continue
- [x] Geniffy is used in the core flow, with links to the files above
- [x] The 3-minute video and the slides (PDF) are linked
- [x] `.env.example` is included and no keys are committed
- [x] The developer feedback form is submitted

---

<p align="center">Built at <a href="https://studio1hq.com">Buildathon 2026</a> by Studio1 · Memory by <a href="https://geniffy.com">Geniffy</a></p>
