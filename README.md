# Tools

A curated collection of utility tools, automation scripts, and security applications.

---

## Repository Contents

### 1. [PDF Security redactor](./PDF%20Security%20redactor/)
A permanent PDF sanitization and redaction utility built using `PyMuPDF`. Supports true binary scrubbing of sensitive PII, passwords, and confidential data.
- **[Python Source](./PDF%20Security%20redactor/Python%20Source/):** Interactive CLI version with step-by-step terminal prompts.
- **[GUI](./PDF%20Security%20redactor/GUI/):** Graphical desktop application with file browser, interactive term manager, and redaction style selector.

See the [PDF Security redactor README](./PDF%20Security%20redactor/README.md) for full documentation, security details, and usage guides.

---

### 2. [Automatic Agentic JobApplicator](./Automatic%20Agentic%20JobApplicator/)
An intelligent, semi-autonomous assistant that automates repetitive ATS job application portals (Workday, Oracle Cloud/Taleo, etc.) from LinkedIn email notifications or direct URLs. Features fuzzy skill dropdown matching, location-aware visa/citizenship questionnaire resolution, and strict human-in-the-loop safeguards before final submission.
- **[Python Source](./Automatic%20Agentic%20JobApplicator/Python%20Source/):** Full automated CLI workflow with Playwright browser engine, Microsoft Graph API email reader, and RapidFuzz matching.
- **[GUI](./Automatic%20Agentic%20JobApplicator/GUI/):** Graphical desktop dashboard *(in progress, coming in the next update)*.

See the [Automatic Agentic JobApplicator README](./Automatic%20Agentic%20JobApplicator/README.md) for architecture, configuration, and execution instructions.

---

### 3. [Secured Personal Assistant](./Secured%20Personal%20Assistant/)
A privacy-first, hotkey-driven AI writing assistant that works in **any Windows app** (Outlook, Gmail, Teams, Word, Notepad) and runs **100% locally** through [Ollama](https://ollama.com). Your text **never leaves your computer**: there's no cloud service, no API key, no account, and no per-use cost.

- **`Ctrl + Alt + P`, Polisher:** Select rough notes and they're rewritten **in place** into a clear, polite, professional email body.
- **`Ctrl + Alt + S`, Summarizer:** Select a long email thread to get an always-on-top pop-up TL;DR organized into **Action Items**, **Deadlines** and **Key Decisions / Red Flags**, with a one-click *Copy to Clipboard* button.
- **Switchable local SLMs:** Pick a model to suit your taste by uncommenting one line in the script:

  | Model | Size | Best for |
  |-------|------|----------|
  | `llama3.2:3b` *(default)* | ~2.0 GB | Well-rounded, natural-sounding writing |
  | `phi4-mini` | ~2.5 GB | Formal, businesslike, thorough emails |
  | `deepseek-r1:1.5b` | ~1.1 GB | A tiny model with a strong reasoning head (it thinks before answering) |

- **Verifiably private:** The only network address in the script is `http://localhost:11434` (your own machine). Nothing is logged or saved to disk, and both features keep working with **Airplane mode** on.
- **Runs quietly in the background** with `pythonw`, with optional auto-start at sign-in and simple PowerShell commands to stop it.
- **[personal_assistant.py](./Secured%20Personal%20Assistant/personal_assistant.py):** A single ~120-line Python script using `keyboard`, `pyperclip`, `requests` and Tkinter.

| Before (`Ctrl + Alt + P`) | After |
|---|---|
| ![Rough draft](./Secured%20Personal%20Assistant/Before.png) | ![Polished email](./Secured%20Personal%20Assistant/after.png) |

See the [Secured Personal Assistant README](./Secured%20Personal%20Assistant/README.md) for a plain-English setup guide (installing Ollama and the models), how to switch models, background running, the privacy deep-dive and troubleshooting.


