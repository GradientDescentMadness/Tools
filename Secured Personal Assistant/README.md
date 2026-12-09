# 🔒 Secured Personal Assistant

### A Plain-English Guide to Your Private AI Writing Helper (No Tech Degree Required)

> **The whole idea in one sentence:**
> Select some text, press a hotkey, and an AI either **rewrites it into a polished email** or **summarizes a long email thread**. The AI runs **entirely on your own computer**, so **your words never leave your machine**: no cloud, no company servers, nobody else reading along.

---

## 📖 Table of Contents

- [How to Use This Guide (The Icons)](#-how-to-use-this-guide-the-icons)
- [The 30-Second Version](#-the-30-second-version)
- [Part I: Getting Ready (The Prerequisites)](#part-i-getting-ready-the-prerequisites)
  - [What You Need](#what-you-need)
  - [Step 1: Install Python](#step-1-install-python)
  - [Step 2: Install Ollama (your private AI engine)](#step-2-install-ollama-your-private-ai-engine)
  - [Step 3: Pick and download your AI brain (model)](#step-3-pick-and-download-your-ai-brain-model)
    - [How to switch models (as per your taste)](#how-to-switch-models-as-per-your-taste)
  - [Step 4: Take the AI for a test drive](#step-4-take-the-ai-for-a-test-drive)
  - [Step 5: Install the helper packages](#step-5-install-the-helper-packages)
  - [Step 6: Start the assistant](#step-6-start-the-assistant)
  - [Step 7 (optional): Run it in the background with `pythonw`](#step-7-optional-run-it-in-the-background-with-pythonw)
  - [Stopping the Assistant](#stopping-the-assistant)
- [Part II: The Main Event: Two Features, Zero Data Leaks](#part-ii-the-main-event-two-features-zero-data-leaks)
  - [Feature 1: The Polisher (`Ctrl + Alt + P`)](#feature-1-the-polisher-ctrl--alt--p)
  - [Feature 2: The Summarizer (`Ctrl + Alt + S`)](#feature-2-the-summarizer-ctrl--alt--s)
- [Part III: Why Your Data Never Leaves Your Computer](#part-iii-why-your-data-never-leaves-your-computer)
- [Part IV: When Things Go Wrong (Troubleshooting)](#part-iv-when-things-go-wrong-troubleshooting)
- [Part V: Tinkering (Optional Customization)](#part-v-tinkering-optional-customization)
- [Part VI: The Part of Tens](#part-vi-the-part-of-tens)

---

## 🧭 How to Use This Guide (The Icons)

Throughout this guide, you'll see these little signposts:

| Icon | What it means |
|------|---------------|
| 💡 **TIP** | A shortcut or trick that makes life easier. |
| 📌 **REMEMBER** | Important. Worth keeping in the back of your head. |
| ⚠️ **WARNING** | Read this, or you may regret it later. |
| 🤓 **TECHNICAL STUFF** | For the curious. Safe to skip if you just want it to work. |
| 🔒 **PRIVACY CHECK** | Where your data is *right now* and who can see it. (Spoiler: just you.) |

---

## ⚡ The 30-Second Version

1. Install **Ollama** (free software that runs AI models on your own PC).
2. Download an AI model (one time, 1–2.5 GB). **`llama3.2:3b`** is the default; **`phi4-mini`** and **`deepseek-r1:1.5b`** are ready-made alternatives you can switch to as per your taste.
3. Install a few small Python packages.
4. Run `python personal_assistant.py` and leave the window open, or run `pythonw personal_assistant.py` to have it run invisibly in the background.
5. Anywhere on your computer:
   - Select rough notes → press **`Ctrl + Alt + P`** → they're **replaced with a polished email**.
   - Select a long email thread → press **`Ctrl + Alt + S`** → a **summary pops up**.

🔒 **PRIVACY CHECK:** At no point in any of those steps does your text travel to the internet. The AI's "address" in the code is `localhost`, which is computer-speak for **"this very computer."**

---

# Part I: Getting Ready (The Prerequisites)

## What You Need

| Thing | Minimum | Comfortable |
|-------|---------|-------------|
| **Operating system** | Windows 10 (22H2) or Windows 11, 64-bit | Windows 11 |
| **Memory (RAM)** | 8 GB | 16 GB |
| **Free disk space** | ~4 GB (Ollama + one 1–2.5 GB model) | ~8 GB to keep all three suggested models side by side |
| **Graphics card (GPU)** | Not required: it runs on a normal processor | Any modern NVIDIA/AMD GPU makes it much faster |
| **Python** | 3.9 or newer | Latest 3.x |
| **Internet** | **Only once**, for the setup downloads | After setup, not needed at all |

📌 **REMEMBER:** The internet is needed **only to download things during setup**. After that, you can pull out the network cable and the assistant keeps working. That's how you know it's truly local (we'll actually prove this in [Part III](#part-iii-why-your-data-never-leaves-your-computer)).

🤓 **TECHNICAL STUFF:** This tool is built for **Windows**. It uses Windows keyboard shortcuts (`Ctrl+C` / `Ctrl+V`) and the `keyboard` library, which on macOS and Linux needs administrator/root rights and behaves differently.

---

## Step 1: Install Python

Python is the programming language the assistant is written in. Think of it as the "engine" that runs the script.

1. Go to **<https://www.python.org/downloads/>** and click the big yellow **Download Python** button.
2. Run the installer.
3. ⚠️ **On the very first screen, tick the box that says "Add python.exe to PATH".** Then click **Install Now**.
4. When it finishes, open **PowerShell** (press the `Windows` key, type `powershell`, press `Enter`) and type:

   ```powershell
   python --version
   ```

   You should see something like `Python 3.12.x`. 🎉

⚠️ **WARNING:** If you see `'python' is not recognized...`, you probably missed the "Add to PATH" checkbox. Re-run the installer, choose **Modify**, and make sure that option is turned on. Then **close and reopen PowerShell**.

💡 **TIP:** The installer from python.org already includes **Tkinter**, the toolkit that draws the summary pop-up window. You don't need to install it separately.

---

## Step 2: Install Ollama (your private AI engine)

**What is Ollama?** It's a free program that lets you run AI language models **on your own computer** instead of on someone else's server. It quietly sits in the background and answers questions from apps on your PC, like this assistant.

Think of it like this:

> ☁️ **Cloud AI** (ChatGPT, Gemini, Copilot, etc.) = mailing your diary to a stranger, who reads it and mails back a reply.
>
> 🏠 **Ollama** = a very smart assistant who lives **inside your house** and never goes outside.

### Option A: The point-and-click way (recommended)

1. Go to **<https://ollama.com/download>**.
2. Click **Windows** → **Download for Windows**. You'll get a file called `OllamaSetup.exe`.
3. Double-click `OllamaSetup.exe` and click **Install**. (No administrator password needed: it installs into your own user folder.)
4. When it's done, look at the **system tray** (the little icons next to the clock, bottom-right; click the `^` arrow if you don't see them). A small **llama icon** 🦙 means Ollama is running.

### Option B: The one-liner way

If you like typing commands, open PowerShell and run:

```powershell
winget install Ollama.Ollama
```

### Check that Ollama is alive

Open PowerShell (**close and reopen it** if it was already open, so it notices the new install) and type:

```powershell
ollama --version
```

You should see a version number. Now open your web browser and visit:

**<http://localhost:11434>**

You should see the words: **`Ollama is running`**. ✅

🔒 **PRIVACY CHECK:** Notice that address: `localhost`. You just talked to Ollama **without touching the internet**. Your browser asked *your own computer* a question, and *your own computer* answered. That's exactly how the assistant talks to it, too.

📌 **REMEMBER:** Ollama starts automatically when you log in to Windows. If you ever quit it from the tray icon, start it again from the **Start menu → Ollama** before using the assistant.

---

## Step 3: Pick and download your AI brain (model)

Ollama is the engine; now it needs a "brain" (a **model**). The assistant comes ready for three **SLMs** ("small language models"). They're compact enough to run on an ordinary laptop and smart enough to write decent emails and summaries.

Think of them like ice-cream flavors 🍦: they all do the job, but each tastes a little different. **Pick one to start. You can switch any time, as per your taste.**

| | 🦙 **`llama3.2:3b`** *(default)* | 🔷 **`phi4-mini`** | 🐋 **`deepseek-r1:1.5b`** |
|---|---|---|---|
| **Made by** | Meta | Microsoft | DeepSeek |
| **Download size** | ~2.0 GB | ~2.5 GB | **~1.1 GB** (the tiniest) |
| **Brain size** (parameters) | 3 billion | 3.8 billion | 1.5 billion |
| **Personality** | Well-rounded; warm, natural-sounding emails | Formal and businesslike; writes fuller, thorough emails | A **tiny model with a strong reasoning head**: it thinks step by step *before* it answers |
| **Choose it when...** | You want a safe, all-round default | You like a polished, corporate tone | You need a **tiny** model that's good at *working things out*: who owes what, by when, and what looks risky |
| **Trade-off** | None to speak of: a solid starting point | Slightly bigger download | Plainer, less polished writing; a bit slower because it thinks first |

📌 **REMEMBER:** No model is "the right one." Try the same notes with each and keep whichever you like best. And for **any** model, proofread before you hit Send.

### Download your pick

In PowerShell, type the name **exactly** as shown. Pull one, two, or all three:

```powershell
ollama pull llama3.2:3b        # the default
ollama pull phi4-mini          # optional: formal, businesslike
ollama pull deepseek-r1:1.5b   # optional: tiny, with a strong reasoning head
```

You'll see a progress bar for each, so grab a coffee ☕. Each is a **one-time download**.

When they finish, confirm they're there:

```powershell
ollama list
```

You should see each model you pulled. (`phi4-mini` shows up as `phi4-mini:latest`, which is normal: `latest` is the default tag.)

⚠️ **WARNING: The name in the script must match the name you pulled.** For example, if you type just `ollama pull llama3.2`, Ollama saves it as `llama3.2:latest`, not `llama3.2:3b`. The assistant asks for `llama3.2:3b` by name, so it would complain the model is "not found." Copy-paste the commands above and you're safe.

🔒 **PRIVACY CHECK: "DeepSeek? Meta? Microsoft? Do they see my emails?"** **No.** What you download is just a **file of numbers** (the model's "weights") that sits on your disk. Ollama runs it **on your computer**. The file has no way to contact anyone. Using `deepseek-r1:1.5b` locally sends **nothing** to DeepSeek, `llama3.2:3b` sends nothing to Meta, and `phi4-mini` sends nothing to Microsoft. Don't take our word for it: the [Airplane Mode test](#test-1-the-airplane-mode-test-the-best-one) works with all three.

⚠️ **WARNING:** Ollama's online library also lists giant **cloud** versions of some models, with names ending in **`-cloud`**. Those run on someone else's servers. Stick to the exact names above.

🤓 **TECHNICAL STUFF:**
- Models are stored in `C:\Users\<you>\.ollama\models`. Once downloaded, using them requires no internet connection, no account and no API key.
- `deepseek-r1:1.5b` is DeepSeek-R1's reasoning skill "distilled" (taught) into a small 1.5-billion-parameter model. It writes out its private reasoning ("thinking") before the answer. The assistant **only ever shows or pastes the final answer**; the thinking is thrown away (see [`call_ollama`](./personal_assistant.py#L48-L54)).

### How to switch models (as per your taste)

The alternatives are already written into the code, just **commented out** (a `#` at the start of a line tells Python to ignore it). Switching takes about ten seconds:

1. **Pull the model** first (see above), if you haven't already.
2. **Open `personal_assistant.py`** in any text editor (Notepad works). Near the top ([lines 12–19](./personal_assistant.py#L12-L19)) you'll find:

   ```python
   MODEL = "llama3.2:3b"           # Default. Meta Llama 3.2 3B (~2.0 GB): well-rounded, natural writing
   # MODEL = "phi4-mini"           # Microsoft Phi-4-mini 3.8B (~2.5 GB): formal, businesslike, thorough
   # MODEL = "deepseek-r1:1.5b"    # DeepSeek-R1 1.5B (~1.1 GB): tiny model with a strong reasoning head.
   ```

3. **Add a `#` in front of the active line, and remove the `#` from the one you want.** For example, to switch to `phi4-mini`:

   ```python
   # MODEL = "llama3.2:3b"         # Default. Meta Llama 3.2 3B (~2.0 GB): well-rounded, natural writing
   MODEL = "phi4-mini"             # Microsoft Phi-4-mini 3.8B (~2.5 GB): formal, businesslike, thorough
   # MODEL = "deepseek-r1:1.5b"    # DeepSeek-R1 1.5B (~1.1 GB): tiny model with a strong reasoning head.
   ```

4. **Save** the file and **restart the assistant** (close its window and start it again, or, if you use `pythonw`, [stop it](#1-stop-only-the-assistant-recommended) and start it again).
5. If you started it with plain `python`, the startup message confirms your choice: `... using phi4-mini`.

📌 **REMEMBER: Exactly one `MODEL =` line may be active.** If you leave two active, Python silently uses the *last* one, which gets confusing fast.

⚠️ **WARNING: Python is fussy about the start of a line.** When you remove the `#`, also remove the space after it, so the word `MODEL` sits at the **very beginning** of the line. A stray space in front gives you an `IndentationError`.

💡 **TIP: Picked `deepseek-r1:1.5b`?** Because it thinks before it answers, give it more time: change `timeout=60` to `timeout=120` ([line 45](./personal_assistant.py#L45)).

---

## Step 4: Take the AI for a test drive

Before involving the assistant, make sure the model answers on its own:

```powershell
ollama run llama3.2:3b "Write a one-line, friendly greeting."
```

After a few seconds, you should get a cheerful sentence back. If you do, your private AI is working. 🎉

Picked a different model? Just swap the name: `ollama run phi4-mini "..."` or `ollama run deepseek-r1:1.5b "..."`. With `deepseek-r1:1.5b`, you may see it "think out loud" before the answer. That's normal; the assistant hides that part.

💡 **TIP:** The first answer after starting your PC is always the slowest, because the model is being loaded into memory. Later answers come much faster.

---

## Step 5: Install the helper packages

The assistant uses a few small add-on packages for Python:

| Package | What it does in plain English |
|---------|-------------------------------|
| `keyboard` | Listens for your two magic hotkeys and presses `Ctrl+C` / `Ctrl+V` for you. |
| `pyperclip` | Reads from and writes to the Windows clipboard (the "copy/paste" memory). |
| `requests` | Sends your text to Ollama **on your own PC** and gets the answer back. **The current script uses this one to talk to Ollama.** |
| `openai` | A "messenger" library that can also talk to Ollama, through Ollama's local OpenAI-compatible address (`http://localhost:11434/v1`). The current script doesn't use it yet, but it's ready if you switch to that style of code. |

Install them with these two lines:

```powershell
pip install keyboard pyperclip openai
pip install requests
```

📌 **REMEMBER:** Don't skip the second line. The script talks to Ollama through `requests`, so without it you'll get a `ModuleNotFoundError`. If it's already on your PC, pip just says `Requirement already satisfied`, which is fine.

🔒 **PRIVACY CHECK: "Wait, `openai`? Doesn't that send my stuff to OpenAI?"** No. Installing the `openai` package **does not connect you to OpenAI or send them anything.** It's just a messenger that delivers text to **whatever address the code gives it**. Pointed at `http://localhost:11434/v1`, it delivers to Ollama on your own computer. ⚠️ Just **never** put an OpenAI API key or the address `api.openai.com` into this script: *that* would send your data to the cloud.

💡 **TIP:** If `pip` isn't recognized, put `python -m` in front: `python -m pip install keyboard pyperclip openai`, then `python -m pip install requests`.

---

## Step 6: Start the assistant

1. In PowerShell, go to the folder that contains `personal_assistant.py`:

   ```powershell
   cd "C:\path\to\Tools\Secured Personal Assistant"
   ```

2. Start it:

   ```powershell
   python personal_assistant.py
   ```

3. You should see:

   ```text
   Listening... [Ctrl+Alt+P = Polish] | [Ctrl+Alt+S = Summarize] using llama3.2:3b
   ```

   (The last part shows whichever model you picked, such as `phi4-mini` or `deepseek-r1:1.5b`.)

That's it. The assistant is now quietly waiting for your hotkeys, **in any app**: Outlook, Gmail in your browser, Teams, Slack, Word, Notepad, you name it.

📌 **REMEMBER:** **Leave that PowerShell window open** (minimizing it is fine). Closing it turns the assistant off.

💡 **TIP:** To stop the assistant, just **close the PowerShell window**. Would you rather not have a window hanging around all day? Read on.

---

## Step 7 (optional): Run it in the background with `pythonw`

Keeping a PowerShell window open all day is a bit clumsy. Python comes with a twin called **`pythonw`** (the "w" stands for **windowless**). It runs the exact same script, but **with no window at all**. The assistant just lives quietly in the background, waiting for your hotkeys.

### Start it in the background

In PowerShell, go to the assistant's folder and use `pythonw` instead of `python`:

```powershell
cd "C:\path\to\Tools\Secured Personal Assistant"
pythonw personal_assistant.py
```

**Nothing appears**: no window, no "Listening..." message. That's normal! PowerShell hands you the prompt straight back, and **you can now close PowerShell; the assistant keeps running.** To check it's alive, select some text anywhere and press `Ctrl + Alt + S`.

### `python` vs. `pythonw` at a glance

| | `python personal_assistant.py` | `pythonw personal_assistant.py` |
|---|---|---|
| Window | PowerShell window must stay open | **No window at all** |
| "Listening..." message | Shown | Not shown (there's nowhere to show it) |
| Keeps running after you close PowerShell | ❌ No | ✅ **Yes** |
| Keeps running after a restart / sign-out | ❌ No | ❌ No (unless you set up [auto-start](#bonus-start-it-automatically-every-time-you-sign-in)) |
| How to stop it | Close the window | See [Stopping the Assistant](#stopping-the-assistant) |
| Best for | First-time setup and testing | **Everyday use** |

📌 **REMEMBER:** Use plain `python` first, until you've confirmed everything works. With `pythonw` you can't see any messages, so if something is wrong (a missing package, for example), it just silently doesn't start.

⚠️ **WARNING: Start it only once!** Every time you run the command, you get *another* copy, and **every copy responds to the hotkeys**. Two copies means the Polisher **pastes your email twice** and the Summarizer shows **two pop-ups**. Not sure if it's already running? [Check first](#3-verify-it-stopped-or-check-whether-its-running).

🔒 **PRIVACY CHECK:** Running in the background changes **nothing** about privacy. It's the same script talking to the same `localhost` address; it just doesn't have a window.

### Bonus: Start it automatically every time you sign in

`pythonw` keeps the assistant running until you restart or sign out. To have it **start by itself every time you sign in to Windows**, put a shortcut in your **Startup folder**. Copy and paste this into PowerShell **from inside the assistant's folder**, and it creates the shortcut for you:

```powershell
$pythonw  = (Get-Command pythonw).Source
$script   = (Resolve-Path .\personal_assistant.py).Path
$shortcut = Join-Path ([Environment]::GetFolderPath('Startup')) 'Secured Personal Assistant.lnk'
$link = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcut)
$link.TargetPath       = $pythonw
$link.Arguments        = "`"$script`""
$link.WorkingDirectory = Split-Path $script
$link.Save()
```

From now on, the assistant starts in the background every time you sign in. Ollama also starts at sign-in by default, so both are ready to go.

💡 **TIP: To turn auto-start off,** press `Windows + R`, type `shell:startup`, press `Enter`, and delete the **Secured Personal Assistant** shortcut.

⚠️ **WARNING:** If you **move or rename** the assistant's folder, the shortcut breaks. Delete it and run the commands above again from the new location.

⚠️ **WARNING:** With auto-start on, the assistant is **already running** after you sign in. Don't also start it by hand, or you'll have [two copies](#3-verify-it-stopped-or-check-whether-its-running).

---

## Stopping the Assistant

**Started it with `python`?** Just close its PowerShell window. Done.

**Started it with `pythonw`?** There's no window to close, so use one of these commands in PowerShell:

### 1. Stop only the assistant (recommended)

```powershell
Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe'" | Where-Object { $_.CommandLine -like "*personal_assistant.py*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
```

**In plain English:** *"Find every windowless Python program whose command line mentions `personal_assistant.py`, and stop just those."* Any other background Python programs you have are left alone. If you accidentally started two copies, this stops both.

### 2. Stop *all* `pythonw` programs (quickest)

If the assistant is the **only** background Python program you're running:

```powershell
Stop-Process -Name pythonw -Force
```

⚠️ **WARNING:** This stops **every** windowless Python program, not just the assistant. That includes other background Python tools and even Python's own **IDLE** editor (which runs as `pythonw`). Any unsaved work in them is lost. When in doubt, use Option 1.

### 3. Verify it stopped (or check whether it's running)

To check whether **any** windowless Python program is still running:

```powershell
Get-Process pythonw -ErrorAction SilentlyContinue
```

**No output = nothing running = stopped.** ✅

To check for **the assistant specifically** (also handy *before* starting it, to avoid duplicates):

```powershell
Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe'" | Where-Object { $_.CommandLine -like "*personal_assistant.py*" } | Select-Object ProcessId, CommandLine
```

| What you see | What it means |
|---|---|
| Nothing | The assistant is **not running**. |
| One line | The assistant is **running**. 👍 |
| Two or more lines | You have **duplicate copies**. Stop them all with Option 1, then start one. |

💡 **TIP: Prefer clicking?** Open **Task Manager** (`Ctrl + Shift + Esc`) → **Details** tab → find **`pythonw.exe`** → right-click → **End task**. If you see several `pythonw.exe` entries, right-click any column header → **Select columns** → tick **Command line** to see which one is `personal_assistant.py`.

---

# Part II: The Main Event: Two Features, Zero Data Leaks

This is the fun part. The assistant has exactly **two superpowers**, and both share one golden rule:

> # 🔒 Your text goes from your screen, to the AI on your PC, and back to your screen. It never goes anywhere else.

---

## Feature 1: The Polisher (`Ctrl + Alt + P`)

### ✍️ "Turn my messy notes into a professional email"

We've all done it: you know *what* you want to say, but turning it into a polite, professional email takes ten minutes. The Polisher does it in seconds, **right where you're typing**.

### How to use it

1. **Type your rough notes** in any text box: an Outlook draft, Gmail, Word, Teams, anywhere. Typos, shorthand and bad grammar are all fine.
2. **Select the text** (drag with the mouse, or press `Ctrl + A` to select everything in the box).
3. **Press `Ctrl + Alt + P`**, then **let go of the keys**.
4. **Wait a few seconds with your hands off the keyboard and mouse.**
5. ✨ Your rough notes are **replaced, in place,** with a polished email.

### Before and after (real screenshots)

**Before:** a quick, rough draft, selected and ready:

![Before: a rough email draft that just says "Hey, Whats the status of interview"](./Before.png)

**After** pressing `Ctrl + Alt + P`: the same draft, polished in place:

![After: the draft rewritten into a polite, professional follow-up email to the hiring manager](./after.png)

💡 **TIP:** Notice the **`[Your Name]`** at the bottom? The AI doesn't know your name or the recipient's, so it leaves placeholders like `[Your Name]` or `[Recipient's Name]`. Fill them in before you hit Send.

### Another example

**What you type:**

```text
hey mark cant make thurs mtg, kid sick. can we do fri 2pm instead?
also need the q3 numbers before then pls. thx
```

**What you get back** *(example only; the AI's wording will vary each time)*:

```text
Hi Mark,

Unfortunately, I won't be able to attend Thursday's meeting as my child is
unwell. Would Friday at 2:00 PM work for you instead?

Also, could you please send me the Q3 figures before then?

Thank you,
```

### What's happening behind the curtain

Here is what the code does, step by step, when you press `Ctrl + Alt + P` ([`handle_polish`](./personal_assistant.py#L69-L75)):

1. **Waits for you to let go of `Alt`**, so its own `Ctrl+C` isn't mistaken for `Ctrl+Alt+C`.
2. **Empties the clipboard**, then **presses `Ctrl + C` for you** to copy your selected text.
3. **Sends the text to Ollama at `localhost`**, along with an instruction: *"Rewrite these rough notes into a clear, polite, professional email. Return ONLY the email body."*
4. **Receives the polished email** from the AI running on your PC.
5. **Puts it on the clipboard** and **presses `Ctrl + V` for you**, pasting over your original selection.

### 🔒 PRIVACY CHECK: Where did my words just go?

| Step | Where your text was | Left your computer? |
|------|---------------------|---------------------|
| You typed it | Your email app | ❌ No |
| `Ctrl + C` | Windows clipboard (in your PC's memory) | ❌ No |
| Sent to the AI | Ollama on **`localhost:11434`** (your PC) | ❌ No |
| AI rewrote it | Your PC's processor and memory | ❌ No |
| `Ctrl + V` | Back in your email app | ❌ No |

**Nothing was saved to a file. Nothing was logged. Nothing was uploaded.** The only time your polished text leaves your computer is when **you** decide to click **Send** on the email.

### 📌 Polisher pointers

- ⚠️ **Hands off while it's thinking.** The assistant pastes wherever your cursor is *at the moment the answer arrives*. If you click somewhere else while waiting, the email lands there instead.
- 💡 **Don't like the result? Press `Ctrl + Z`.** In most apps, this undoes the paste and brings back your original notes. Then try again; the AI words things a little differently each time.
- 📌 **It writes the email *body* only.** It deliberately leaves out a subject line, so add your own.
- ⚠️ **Always proofread before sending.** The AI is helpful, not perfect. It can occasionally get a detail wrong or add a phrase like "Here is your email:", so give it a quick read.
- 📌 **Your clipboard gets used.** Whatever you had copied before is replaced by the polished email.

---

## Feature 2: The Summarizer (`Ctrl + Alt + S`)

### 📬 "This thread has 47 replies. What do I actually need to know?"

Long email threads are where important details go to hide. The Summarizer reads the whole thing and pops up a short, organized briefing, sorted into the three things busy people actually care about.

### How to use it

1. **Open the long email thread** (Outlook, Gmail, anywhere you can select text).
2. **Select the thread text** (click in the message and press `Ctrl + A`, or drag to select).
3. **Press `Ctrl + Alt + S`**, then let go of the keys.
4. **Wait a few seconds.**
5. 🪟 A **pop-up window** appears **on top of everything** with your summary.

### What the summary looks like

The AI is told to sort everything into **three short, bulleted sections**:

1. **Action Items**: who needs to do what
2. **Deadlines**: dates and due times
3. **Key Decisions / Red Flags**: what was agreed and what should worry you

```text
+------------------------------------------------------------+
| Email Thread TL;DR                                    [ X ]|
+------------------------------------------------------------+
|  1) Action Items                                           |
|     - Priya: send the revised quote to the client          |
|     - You: confirm the venue booking                       |
|                                                            |
|  2) Deadlines                                              |
|     - Revised quote: Friday, 12 Dec                        |
|     - Venue confirmation: Monday, 15 Dec                   |
|                                                            |
|  3) Key Decisions / Red Flags                              |
|     - Budget capped at $40k (approved by Finance)          |
|     - RED FLAG: client may walk away if launch slips       |
|                                                            |
+------------------------------------------------------------+
|  [ Copy to Clipboard ]                         [ Close ]   |
+------------------------------------------------------------+
```

*(Illustration only; your summary's exact wording and layout will vary.)*

- **Copy to Clipboard** copies the summary so you can paste it into notes, a chat or a to-do list.
- **Close** closes the pop-up, and the summary is gone.

### What's happening behind the curtain

When you press `Ctrl + Alt + S` ([`handle_summarize`](./personal_assistant.py#L78-L83)):

1. **Copies your selected text**, exactly like the Polisher does.
2. **Sends it to Ollama at `localhost`** with the instruction: *"Summarize this email thread concisely... Action Items, Deadlines, and Key Decisions / Red Flags. Be direct and omit fluff."*
3. **Shows the answer in a pop-up window** ([`show_popup`](./personal_assistant.py#L86-L100)) that stays on top so you can't miss it.

📌 **REMEMBER:** The Summarizer **never changes your email**. It only reads. Your original thread stays exactly as it was.

### 🔒 PRIVACY CHECK: Why this feature matters most

Think about what's inside a typical work email thread:

- 👤 Client and colleague **names, phone numbers, addresses**
- 💰 **Prices, salaries, budgets, contract terms**
- 🏥 **Health, HR or legal matters**
- 🧾 **Account numbers, order numbers, internal project names**
- 🤐 Things covered by an **NDA** or marked **confidential**

Now imagine pasting all of that into a cloud AI chatbot. You'd be **sending it to another company's servers**, where, depending on their terms, it may be stored, logged, reviewed by staff, or used to train future AI models. Many companies flat-out ban this for exactly that reason.

**With the Summarizer, that whole problem disappears:**

| | ☁️ Pasting into a cloud chatbot | 🔒 Secured Personal Assistant |
|---|---|---|
| Where the thread is processed | Someone else's data center | **Your own PC** |
| Who could see it | The provider (and possibly its staff or partners) | **Only you** |
| Kept on a server afterwards? | Depends on their policy | **Never sent to one** |
| Could train someone's AI? | Depends on their policy | **Impossible: it never left** |
| Works with no internet | ❌ No | ✅ **Yes** |
| Account / API key / subscription | Usually required | **None** |
| Cost per summary | Often metered | **Free, forever** |

When you click **Close**, the summary disappears. The assistant doesn't keep a history and doesn't write anything to disk.

### 📌 Summarizer pointers

- ⚠️ **Very long threads may get cut off.** The assistant gives the AI a "reading window" of about **4,096 tokens** (roughly **3,000 words**, counting the instructions and the answer). If a thread is much longer than that, select the most recent or most important part and summarize it in pieces.
- 💡 **Slow PC?** If the AI takes longer than **60 seconds**, the pop-up shows a "timed out" message instead of a summary. Try selecting less text, or close some heavy programs.
- 💡 **You can have several pop-ups open at once.** Summarize thread A, then thread B, and compare.

---

# Part III: Why Your Data Never Leaves Your Computer

We've said it a lot. Now let's show **why it's true** and **how you can prove it yourself**.

## The one line of code that matters

Right at the top of [`personal_assistant.py`](./personal_assistant.py#L10) is this line:

```python
OLLAMA_URL = "http://localhost:11434/api/generate"
```

That is **the one and only web address in the entire program**, and it points to **`localhost`**.

🤓 **TECHNICAL STUFF:** `localhost` resolves to `127.0.0.1`, the "loopback" address. Traffic sent to the loopback address is handled entirely inside your computer's operating system. It never even reaches your network card, let alone your router or the internet. Ollama itself also listens **only** on `127.0.0.1` by default, so other computers on your network can't reach it either.

## The picture

```text
+========================== YOUR COMPUTER (only) ===========================+
|                                                                           |
|  +--------------+   1. copy    +---------------+   2. ask    +----------+ |
|  |  Your app    | -----------> |   Personal    | ----------> |  Ollama  | |
|  |  Outlook,    |              |   Assistant   |             |   with   | |
|  |  Gmail, Word | <----------- |   (Python)    | <---------- | llama3.2 | |
|  |  Teams ...   |  4. paste /  |               |  3. answer  |   :3b    | |
|  +--------------+     popup    +---------------+             +----------+ |
|                                                 address: localhost:11434  |
+===========================================================================+
           X    X    X    X    X    X    X    X    X    X    X    X
        Nothing crosses this line. No cloud. No servers. No "them".
```

## What the code does NOT do

We read through every line of the script. Here's what it **doesn't** contain:

- ❌ **No internet addresses**: the only address is `localhost`.
- ❌ **No files written**: no logs, no history, no saved emails, no cache.
- ❌ **No accounts, logins or API keys.**
- ❌ **No analytics, tracking or "phone home" code.**
- ❌ **No keystroke recording**: the `keyboard` package is only told to watch for two hotkey combinations; the script never records or stores what you type.

The script uses only Python's built-in tools (`queue`, `threading`, `time`, `tkinter`) plus three helpers from [Step 5](#step-5-install-the-helper-packages): `keyboard`, `pyperclip` and `requests`. The entire program is about **120 lines** long, small enough to read in one sitting. Don't take our word for it: [read it yourself](./personal_assistant.py).

## 🕵️ Don't trust us, verify! Three tests anyone can do

### Test 1: The Airplane Mode test (the best one)

1. Make sure Ollama and the assistant are running.
2. **Cut off the internet**: turn on **Airplane mode** (`Windows + A` → Airplane mode), or unplug the network cable and turn off Wi-Fi.
3. Use **both** features: polish some notes, summarize some text.
4. ✅ **They still work perfectly.**

If the assistant needed the internet, it would fail with no connection. It doesn't, because **everything happens on your machine.**

### Test 2: Search the code for web addresses

In PowerShell, in the assistant's folder:

```powershell
Select-String -Path .\personal_assistant.py -Pattern "http"
```

You'll get exactly **one** result, and it says `localhost`.

### Test 3: Watch the connections

While the assistant is working on a request, run:

```powershell
netstat -ano | findstr 11434
```

Every connection you see is between **`127.0.0.1`** and **`127.0.0.1`**: your computer talking to itself.

## ⚠️ The Fine Print (being honest about security)

"Local" is a huge privacy win, but real security means knowing the edges. Here are the few things worth checking:

### 1. Windows Clipboard History & cloud sync ⚠️ *(check this one!)*

The assistant passes text around using the **Windows clipboard**. Normally the clipboard lives only in memory, **but**:

- If **Clipboard history** (`Windows + V`) is on, Windows keeps a list of things you've copied.
- If **"Sync across your devices"** is on, Windows can **upload clipboard contents to your Microsoft account** so they appear on your other devices.

That second one would quietly send your emails to the cloud, which is **not** the assistant's doing but would undo its privacy. To check:

> **Settings → System → Clipboard**
> - Turn **off** "Clipboard across your devices" (sync). ✅ Strongly recommended.
> - Optionally turn **off** "Clipboard history" too.

Third-party clipboard manager apps can do something similar, so check those as well if you use one.

### 2. Keep Ollama private to your computer

Out of the box, Ollama only accepts requests from your own PC. **Don't change that.** In particular:

- Don't turn on **"Expose Ollama to the network"** in Ollama's settings.
- Don't set the `OLLAMA_HOST` environment variable to `0.0.0.0`.

Either of those would let other devices on your network send requests to your AI.

### 3. Stay away from "cloud" models

Newer versions of Ollama also offer optional **cloud models**, which run on Ollama's servers instead of your PC (their names typically end in **`-cloud`**). All three models this assistant suggests (**`llama3.2:3b`, `phi4-mini` and `deepseek-r1:1.5b`) are normal local models** and run 100% on your machine.

- ⚠️ When you [switch models](#how-to-switch-models-as-per-your-taste) or add your own, **never pick a cloud model**.
- 🔒 For belt-and-braces protection, you can put Ollama into **local-only mode**, which switches its cloud features off entirely. Look for the cloud toggle in Ollama's **Settings**, or set the Windows user environment variable `OLLAMA_NO_CLOUD=1` and restart Ollama. See the [Ollama FAQ](https://docs.ollama.com/faq) for the details for your version.

### 4. The internet is needed once, for setup

Downloading Python, Ollama and the model requires the internet. **Your emails are never part of those downloads.** After setup, the assistant itself needs no connection at all.

### 5. "Local" is only as safe as your computer

Your data stays on your PC, which means your PC's own security matters: lock your screen (`Windows + L`) when you step away, keep Windows updated, use antivirus, and turn on BitLocker drive encryption if you can.

📌 **REMEMBER:** Keeping data on your own machine makes confidentiality **much** easier, but it doesn't replace your organization's rules. If you work under specific regulations (GDPR, HIPAA, client NDAs), check with your IT or security team about approved tools.

---

# Part IV: When Things Go Wrong (Troubleshooting)

| What you see | What it means | How to fix it |
|---|---|---|
| `Ollama error: ... Failed to establish a new connection` or `Max retries exceeded` | Ollama isn't running. | Start **Ollama** from the Start menu. Check that <http://localhost:11434> says "Ollama is running". |
| `Ollama error: 404 ...` / model **not found** | The model in your active `MODEL =` line isn't downloaded, or it was pulled under a different name. | Run `ollama pull <that exact name>` (e.g. `ollama pull phi4-mini`), then check with `ollama list`. |
| `Ollama error: ... Read timed out` | The AI took longer than 60 seconds. | Select less text, close heavy programs, or try again (the first run after boot, or after switching models, is slowest). Using `deepseek-r1:1.5b`? Raise the timeout to `120` ([line 45](./personal_assistant.py#L45)). |
| `IndentationError` or `SyntaxError` right after switching models | A `MODEL =` line was edited slightly wrong. | Make sure exactly **one** `MODEL =` line has no `#`, that it starts at the **very beginning** of the line, and that both quote marks are still there. See [How to switch models](#how-to-switch-models-as-per-your-taste). |
| The email gained a subject line, odd wording, or a wrong sign-off | Small models sometimes bend the instructions (in testing, `phi4-mini` liked adding subject lines and `deepseek-r1:1.5b` wrote plainer prose). | Press `Ctrl + Z` and try again, tidy it by hand, or [switch models](#how-to-switch-models-as-per-your-taste) to one whose style you prefer. |
| **The Polisher pasted an error message into my email!** | When something goes wrong, the error text gets pasted in place of the email. | Press `Ctrl + Z` to undo, fix the problem using the rows above, and try again. |
| **Nothing happens** when I press the hotkey | Several possible causes. | 1) Is the assistant running? (Its PowerShell window is open, or, if you used `pythonw`, [check here](#3-verify-it-stopped-or-check-whether-its-running).) 2) Did you **select** text first? 3) See the next rows. |
| Started with `pythonw`, but the hotkeys never work | Something went wrong at startup, but `pythonw` has no window to show the error. | Run it once with plain `python personal_assistant.py` to see the error message, fix it, then go back to `pythonw`. |
| The Polisher **pastes twice** / **two pop-ups** appear | Two copies of the assistant are running (for example, auto-start *plus* a manual start). | Stop them all with [Option 1](#1-stop-only-the-assistant-recommended), then start just one. |
| `'pythonw' is not recognized...` | Python's folder isn't on your PATH. | `pythonw.exe` lives in the same folder as `python.exe`. Run `(Get-Command python).Source` to find that folder, then use the full path, e.g. `& "C:\...\Python312\pythonw.exe" personal_assistant.py`. |
| Hotkeys don't work in **one particular app** | That app is running **as Administrator**, and Windows blocks normal programs from sending keystrokes to it. | Run PowerShell **as Administrator** too, then start the assistant from there. |
| Hotkeys clash with another program | Another app (or your keyboard layout's `AltGr` key, which acts like `Ctrl + Alt`) already uses that combination. | Change the hotkeys (see [Part V](#part-v-tinkering-optional-customization)). |
| `ModuleNotFoundError: No module named 'keyboard'` (or `pyperclip` / `requests`) | The helper packages aren't installed. | Run `pip install keyboard pyperclip openai` and then `pip install requests` (see [Step 5](#step-5-install-the-helper-packages)). |
| `'ollama' is not recognized...` | PowerShell was opened before Ollama was installed. | Close PowerShell and open a new window. |
| The summary pop-up didn't appear | It may be hiding behind a full-screen app, or the AI is still thinking. | Wait a few more seconds; check the taskbar for an "Email Thread TL;DR" window. |
| What I had copied earlier is gone | The assistant uses the clipboard to do its job. | Expected behavior. Copy your item again after using the assistant. |

---

# Part V: Tinkering (Optional Customization)

🤓 **TECHNICAL STUFF:** Everything below is optional. Open `personal_assistant.py` in any text editor (Notepad works), make the change, save, and **restart the assistant**. If it runs in a window, close it and start it again. If it runs with `pythonw`, [stop it](#1-stop-only-the-assistant-recommended) and run `pythonw personal_assistant.py` again.

| I want to... | Change this | Where |
|---|---|---|
| **Switch between the suggested models** | Comment / uncomment the `MODEL =` lines: `llama3.2:3b`, `phi4-mini` or `deepseek-r1:1.5b` (see [How to switch models](#how-to-switch-models-as-per-your-taste)) | [Lines 16–18](./personal_assistant.py#L16-L18) |
| **Try a model that isn't on the list** | Add your own line, e.g. `MODEL = "llama3.1:8b"` (better writing, needs more RAM), and comment out the others. Run `ollama pull <name>` first. ⚠️ **Never a `-cloud` model.** | [Lines 16–18](./personal_assistant.py#L16-L18) |
| **Change the writing style** | Edit `POLISH_PROMPT`, e.g. *"...into a friendly, casual message..."* or *"...in British English..."* | [Lines 23–26](./personal_assistant.py#L23-L26) |
| **Change the summary format** | Edit `SUMMARY_PROMPT`, e.g. add *"4) Open Questions"* | [Lines 28–32](./personal_assistant.py#L28-L32) |
| **Summarize longer threads** | Raise `"num_ctx": 4096` to `8192` (uses more memory, slower) | [Line 43](./personal_assistant.py#L43) |
| **Give a slow PC (or `deepseek-r1:1.5b`) more time** | Raise `timeout=60` to, say, `120` | [Line 45](./personal_assistant.py#L45) |
| **Use different hotkeys** | Change `"ctrl+alt+p"` / `"ctrl+alt+s"`, e.g. to `"ctrl+shift+1"` | [Lines 114–115](./personal_assistant.py#L114-L115) |

⚠️ **WARNING:** Don't change `OLLAMA_URL` to anything other than a `localhost` address. That line is what keeps your data at home.

---

# Part VI: The Part of Tens

## Ten Things to Remember

1. 🦙 **Ollama must be running**: look for the llama icon in the system tray.
2. 🪟 **The assistant must be running**: either its PowerShell window is open, or it runs in the background via `pythonw`. **Start only one copy.**
3. 🖱️ **Select first, hotkey second.** No selection means nothing happens.
4. ✍️ **`Ctrl + Alt + P` replaces** your selected text with a polished email; 📬 **`Ctrl + Alt + S` shows a summary** in a pop-up and never touches the original.
5. 🍦 **Switch models as per your taste**: `llama3.2:3b` (default), `phi4-mini`, or `deepseek-r1:1.5b` when you need a tiny model with a strong reasoning head. All of them stay on your PC.
6. ✋ **Hands off while it thinks**, or the result may paste in the wrong place.
7. ↩️ **`Ctrl + Z` is your friend** if you don't like the polished version.
8. 👀 **Proofread before you hit Send.** The AI assists; you're still the author.
9. 📋 **Turn off clipboard sync** in Windows Settings to keep everything truly local.
10. ✈️ **Run the Airplane Mode test** once, and you'll *know* your data never leaves your PC.

---

<p align="center">
<b>🔒 Your words. Your computer. Your business.</b><br>
<i>No cloud. No accounts. No data leaving your desk.</i>
</p>
