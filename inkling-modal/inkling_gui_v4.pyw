"""Inkling desktop assistant with automatically saved local conversation history."""
import threading
import time
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

import modal
from conversation_store import HISTORY_DIR, all_sessions, new_session, now, save as save_session
from pdf_retrieval_v3 import index_pdf, select_passages

root = tk.Tk()
root.title("Inkling Assistant")
root.geometry("1050x740")
root.minsize(790, 550)
session = new_session()
document = {"index": None, "path": None}
busy = False
restoring = False
draft_timer = None
history_ids = []
style = tk.StringVar(value="book")
detailed = tk.BooleanVar(value=False)
status = tk.StringVar(value="Ready. Conversations are saved on this PC.")
frame = ttk.Frame(root, padding=12)
frame.pack(fill="both", expand=True)
body = ttk.Frame(frame)
body.pack(fill="both", expand=True)
sidebar = ttk.Frame(body, width=240)
sidebar.pack(side="left", fill="y", padx=(0, 12))
ttk.Label(sidebar, text="Conversation history").pack(anchor="w")
ttk.Label(sidebar, text="Saved locally on this PC", wraplength=220).pack(anchor="w", pady=(0, 6))
history = tk.Listbox(sidebar, width=31, exportselection=False)
history.pack(fill="both", expand=True)
main = ttk.Frame(body)
main.pack(side="left", fill="both", expand=True)
bar = ttk.Frame(main)
bar.pack(fill="x")
ttk.Label(bar, text="Model:").pack(side="left")
book_button = ttk.Radiobutton(bar, text="Books", variable=style, value="book")
book_button.pack(side="left", padx=6)
tweet_button = ttk.Radiobutton(bar, text="Tweets", variable=style, value="tweet")
tweet_button.pack(side="left", padx=6)
detailed_button = ttk.Checkbutton(bar, text="Detailed reply", variable=detailed)
detailed_button.pack(side="left", padx=6)
pdf_button = ttk.Button(bar, text="Open PDF")
pdf_button.pack(side="left", padx=8)
remove_button = ttk.Button(bar, text="Remove PDF")
remove_button.pack(side="left")
ttk.Label(main, textvariable=status, wraplength=700).pack(anchor="w", pady=(10, 4))
transcript = tk.Text(main, wrap="word", state="disabled")
transcript.pack(fill="both", expand=True)
ttk.Label(main, text="Your message").pack(anchor="w", pady=(8, 0))
entry = tk.Text(main, height=4, wrap="word")
entry.pack(fill="x")
actions = ttk.Frame(main)
actions.pack(fill="x", pady=(10, 0))
send_button = ttk.Button(actions, text="Send")
send_button.pack(side="left")
new_button = ttk.Button(actions, text="New conversation")
new_button.pack(side="left", padx=8)
export_button = ttk.Button(actions, text="Export conversation")
export_button.pack(side="left")


def persist():
    """Return False on failure so a request is not sent without its saved prompt."""
    try:
        save_session(session)
        return True
    except (OSError, ValueError) as exc:
        status.set("Could not save conversation. Check disk space and access.")
        messagebox.showerror("Conversation not saved", str(exc))
        return False


def refresh_history():
    global history_ids
    sessions, errors = all_sessions()
    history_ids = [item["id"] for item in sessions]
    history.delete(0, "end")
    for item in sessions:
        first = next((e.get("text", "") for e in item["events"] if e.get("role") == "user"), "")
        label = " ".join(first.split())[:36] or "(New conversation)"
        try:
            stamp = datetime.fromisoformat(item.get("updated", "")).astimezone().strftime("%m-%d %H:%M")
        except ValueError:
            stamp = ""
        model = "Books" if item.get("model", "book") == "book" else "Tweets"
        history.insert("end", f"{stamp} [{model}] {label}")
    if session["id"] in history_ids:
        idx = history_ids.index(session["id"])
        history.selection_set(idx)
    if errors:
        status.set(f"{len(errors)} history file(s) could not be read; they were left untouched.")


def append(label, text):
    transcript.config(state="normal")
    transcript.insert("end", f"{label}:\n{text}\n\n")
    transcript.see("end")
    transcript.config(state="disabled")


def render():
    transcript.config(state="normal")
    transcript.delete("1.0", "end")
    transcript.config(state="disabled")
    for item in session["events"]:
        role = item.get("role")
        label = {"user": "You", "assistant": f'Inkling ({item.get("model", "model")})',
                 "error": "Request failed", "pages": "Selected PDF pages"}.get(role, role or "Note")
        append(label, item.get("text", ""))


def change_busy(value):
    global busy
    busy = value
    state = "disabled" if value else "normal"
    for widget in (send_button, new_button, book_button, tweet_button, detailed_button, pdf_button, remove_button, history):
        widget.config(state=state)


def autosave_draft(event=None):
    global draft_timer
    if restoring:
        return
    if draft_timer:
        root.after_cancel(draft_timer)
    draft_timer = root.after(400, flush_draft)


def flush_draft():
    global draft_timer
    draft_timer = None
    draft = entry.get("1.0", "end-1c")
    if draft != session.get("draft", ""):
        session["draft"] = draft
        if persist():
            refresh_history()


def model_changed():
    if not restoring:
        session["model"] = style.get()
        persist()


def detailed_changed():
    if not restoring:
        session["detailed"] = detailed.get()
        persist()


book_button.config(command=model_changed)
tweet_button.config(command=model_changed)
detailed_button.config(command=detailed_changed)
entry.bind("<KeyRelease>", autosave_draft)


def load_pdf(path, remember=True):
    change_busy(True)
    status.set("Reading the PDF on your computer…")
    def work():
        try:
            indexed = index_pdf(path)
            def done():
                document.update(index=indexed, path=path)
                if remember:
                    session["pdf_path"] = path
                    persist()
                status.set(f"Loaded {Path(path).name}: {indexed['pages']} pages; "
                           f"{len(indexed['empty_pages'])} have no readable text. Answers use selected excerpts.")
                change_busy(False)
            root.after(0, done)
        except Exception as exc:
            message = f"Could not read PDF: {type(exc).__name__}: {exc}"
            def failed():
                document.update(index=None, path=None)
                status.set(message)
                change_busy(False)
            root.after(0, failed)
    threading.Thread(target=work, daemon=True).start()


def open_pdf():
    path = filedialog.askopenfilename(title="Choose a PDF", filetypes=[("PDF files", "*.pdf")])
    if path:
        load_pdf(path)


def remove_pdf():
    document.update(index=None, path=None)
    session["pdf_path"] = None
    if persist():
        status.set("PDF removed from this conversation.")


def choose_history(event=None):
    global session, restoring
    if busy or not history.curselection():
        return
    identifier = history_ids[history.curselection()[0]]
    if identifier == session["id"]:
        return
    flush_draft()
    sessions, _ = all_sessions()
    selected = next((item for item in sessions if item["id"] == identifier), None)
    if not selected:
        status.set("This conversation could not be opened.")
        return
    session = selected
    document.update(index=None, path=None)
    restoring = True
    style.set(session.get("model", "book"))
    detailed.set(session.get("detailed", False))
    entry.delete("1.0", "end")
    entry.insert("1.0", session.get("draft", ""))
    restoring = False
    render()
    if session.get("pdf_path"):
        load_pdf(session["pdf_path"], remember=False)
    else:
        status.set("Conversation restored. Earlier messages may be omitted when the context is full.")


history.bind("<<ListboxSelect>>", choose_history)


def new_conversation():
    global session, restoring
    flush_draft()
    session = new_session()
    document.update(index=None, path=None)
    restoring = True
    style.set("book")
    detailed.set(False)
    entry.delete("1.0", "end")
    restoring = False
    render()
    status.set("New conversation. Previous conversations remain in history.")
    refresh_history()


def export():
    path = filedialog.asksaveasfilename(title="Export conversation", defaultextension=".txt",
                                       filetypes=[("Text files", "*.txt")])
    if path:
        try:
            Path(path).write_text(transcript.get("1.0", "end").strip()+"\n", encoding="utf-8")
            status.set("Conversation exported to your computer.")
        except OSError as exc:
            messagebox.showerror("Could not export", str(exc))


def send():
    prompt = entry.get("1.0", "end").strip()
    if not prompt:
        status.set("Enter a message first.")
        return
    if len(prompt) > 16000:
        status.set("Please shorten your message to 16,000 characters or fewer.")
        return
    chosen = style.get()
    completed = []
    pending = None
    for event in session["events"]:
        if event.get("role") == "user":
            pending = event
        elif event.get("role") == "assistant" and pending is not None:
            completed.extend([{"role": "user", "content": pending["text"]},
                              {"role": "assistant", "content": event["text"]}])
            pending = None
        elif event.get("role") == "error":
            pending = None
    omitted = max(0, len(completed) - 20)
    messages = completed[-20:] + [{"role": "user", "content": prompt}]
    if detailed.get():
        messages[-1]["content"] = ("Write a complete, detailed response and follow the user's requested "
                                    "length and format. Do not repeat these instructions.\n\n" + prompt)
        if len(messages[-1]["content"]) > 16000:
            status.set("Please shorten the message to allow for detailed-response instructions.")
            return
    earlier = [m["content"] for m in completed[-4:] if m["role"] == "user"]
    search_query = " ".join((earlier + [prompt])[-2:])
    try:
        passages = select_passages(document["index"], search_query, current_question=prompt) if document["index"] else []
    except ValueError as exc:
        status.set(str(exc))
        return
    event = {"role": "user", "text": prompt, "model": chosen, "time": now(), "state": "pending"}
    session["events"].append(event)
    session["draft"] = ""
    if passages:
        pages = ", ".join(str(p) for p in sorted({x["page"] for x in passages}))
        session["events"].append({"role": "pages", "text": pages, "time": now()})
    if not persist():
        session["events"] = session["events"][:-2] if passages else session["events"][:-1]
        session["draft"] = prompt
        return
    entry.delete("1.0", "end")
    render()
    refresh_history()
    change_busy(True)
    status.set("Thinking… A cold start can take a few minutes.")
    started = time.perf_counter()
    def work():
        try:
            model = modal.Cls.from_name("inkling-private-assistant-v4", "Inkling")()
            response = model.chat.remote(chosen, messages, passages, 2)
            elapsed = time.perf_counter() - started
            def done():
                event["state"] = "complete"
                output_tokens = sum(item.get("output", 0) for item in response.get("token_counts", []))
                session["events"].append({"role": "assistant", "text": response["text"], "model": chosen,
                    "time": now(), "elapsed_seconds": round(elapsed, 3), "output_tokens": output_tokens,
                    "token_counts": response.get("token_counts", []), "complete": response.get("complete"),
                    "source_pages": response.get("source_pages", []),
                    "history_messages_dropped": response.get("history_messages_dropped", 0) + omitted})
                saved = persist()
                render()
                refresh_history()
                notes = [f"{output_tokens} output tokens in {elapsed:.1f}s end-to-end ({output_tokens/max(elapsed, 0.001):.2f} tokens/s including startup)."]
                if not response.get("complete"):
                    notes.append("Answer may be incomplete.")
                if response.get("history_messages_dropped", 0) + omitted:
                    notes.append("Some older conversation messages were omitted.")
                if passages:
                    notes.append("Used selected PDF excerpts, not the entire document.")
                if saved:
                    status.set(" ".join(notes))
                change_busy(False)
            root.after(0, done)
        except Exception as exc:
            message = f"{type(exc).__name__}: {exc}"
            def failed():
                event["state"] = "failed"
                session["events"].append({"role": "error", "text": message, "time": now()})
                saved = persist()
                render()
                refresh_history()
                if saved:
                    status.set("Request failed; the prompt and error were saved.")
                change_busy(False)
            root.after(0, failed)
    threading.Thread(target=work, daemon=True).start()


def on_close():
    flush_draft()
    root.destroy()


pdf_button.config(command=open_pdf)
remove_button.config(command=remove_pdf)
send_button.config(command=send)
new_button.config(command=new_conversation)
export_button.config(command=export)
root.protocol("WM_DELETE_WINDOW", on_close)
refresh_history()
root.mainloop()
