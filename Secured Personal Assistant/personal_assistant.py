import queue
import threading
import time
import tkinter as tk
from tkinter import scrolledtext
import keyboard
import pyperclip
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

# --- Pick your local model (switch as per your taste) ------------------------
# Keep exactly ONE "MODEL =" line active; comment out the others with "#".
# Download a model once before using it:  ollama pull <model-name>
# All of these run 100% on your own computer through Ollama: nothing leaves it.
MODEL = "llama3.2:3b"           # Default. Meta Llama 3.2 3B (~2.0 GB): well-rounded, natural writing
# MODEL = "phi4-mini"           # Microsoft Phi-4-mini 3.8B (~2.5 GB): formal, businesslike, thorough
# MODEL = "deepseek-r1:1.5b"    # DeepSeek-R1 1.5B (~1.1 GB): tiny model with a strong reasoning head.
#                               #   It thinks before answering, so it is slower: consider timeout=120 below.

ui_queue = queue.Queue()

POLISH_PROMPT = (
    "Rewrite the following rough notes into a clear, polite, professional email. "
    "Return ONLY the email body—no subject line, no preamble, and no commentary:\n\n"
)

SUMMARY_PROMPT = (
    "Summarize the following email thread concisely. Use three short bulleted sections: "
    "1) Action Items, 2) Deadlines, and 3) Key Decisions / Red Flags. "
    "Be direct and omit fluff:\n\n"
)


def call_ollama(prompt: str) -> str:
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"num_ctx": 4096},
            },
            timeout=60,
        )
        resp.raise_for_status()
        text = resp.json().get("response", "")
        # Reasoning models (e.g. deepseek-r1) "think out loud" first. Newer Ollama versions
        # return that separately; older ones put it inline inside <think>...</think>.
        # Keep only the final answer, so the reasoning never gets pasted into your email.
        if "</think>" in text:
            text = text.rsplit("</think>", 1)[-1]
        return text.strip()
    except Exception as e:
        return f"Ollama error: {e}\n\nMake sure Ollama is running locally."


def capture_selection() -> str:
    # Wait for user to release Alt so Ctrl+C doesn't register as Ctrl+Alt+C
    while keyboard.is_pressed("alt"):
        time.sleep(0.05)
    pyperclip.copy("")
    keyboard.send("ctrl+c")
    time.sleep(0.15)
    return pyperclip.paste().strip()


def handle_polish():
    text = capture_selection()
    if not text:
        return
    polished = call_ollama(POLISH_PROMPT + text)
    pyperclip.copy(polished)
    keyboard.send("ctrl+v")


def handle_summarize():
    text = capture_selection()
    if not text:
        return
    summary = call_ollama(SUMMARY_PROMPT + text)
    ui_queue.put(("Email Thread TL;DR", summary))


def show_popup(root: tk.Tk, title: str, content: str):
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("560x380")
    win.attributes("-topmost", True)

    box = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Segoe UI", 10), padx=10, pady=10)
    box.pack(expand=True, fill="both")
    box.insert(tk.END, content)
    box.configure(state="disabled")

    btn_frame = tk.Frame(win, pady=6)
    btn_frame.pack(fill="x")
    tk.Button(btn_frame, text="Copy to Clipboard", command=lambda: pyperclip.copy(content)).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Close", command=win.destroy).pack(side="right", padx=10)


def poll_ui(root: tk.Tk):
    try:
        while True:
            title, content = ui_queue.get_nowait()
            show_popup(root, title, content)
    except queue.Empty:
        pass
    root.after(150, poll_ui, root)


if __name__ == "__main__":
    keyboard.add_hotkey("ctrl+alt+p", lambda: threading.Thread(target=handle_polish, daemon=True).start())
    keyboard.add_hotkey("ctrl+alt+s", lambda: threading.Thread(target=handle_summarize, daemon=True).start())

    print(f"Listening... [Ctrl+Alt+P = Polish] | [Ctrl+Alt+S = Summarize] using {MODEL}")
    root = tk.Tk()
    root.withdraw()
    poll_ui(root)
    root.mainloop()