"""PDF merger and splitter. Run without arguments for the desktop app."""
import argparse
import sys
from pathlib import Path

import tempfile
from contextlib import ExitStack

from pypdf import PdfReader, PdfWriter

NAME = "PDF BatchKit"
SUMMARY = "Combine PDFs in name order or split each file into page groups."
ACCENT = "#ae452c"
FIELDS = [('mode', 'Operation', 'merge', ['merge', 'chunks']),
 ('pages', 'Pages per part', '1', None)]


def sources(folder):
    if not folder.is_dir():
        raise ValueError("Choose an existing folder.")
    own = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve()
    found = []
    for path in folder.iterdir():
        if path.name.startswith((".", "~$", "~QL")) or path.is_symlink():
            continue
        if path.is_file() and path.resolve() != own and eligible(path):
            found.append(path)
    if not found:
        raise ValueError("No matching files in the top level of this folder.")
    return sorted(found, key=lambda p: (p.name.casefold(), p.name))


def eligible(path):
    return path.suffix.casefold() == ".pdf"


def write_pdf(pages, target):
    writer = PdfWriter()
    try:
        for page in pages:
            writer.add_page(page)
        with target.open("xb") as stream:
            writer.write(stream)
    finally:
        writer.close()


def process(files, opts, output):
    if opts.mode == "chunks" and int(opts.pages) < 1:
        raise ValueError("Pages per part must be positive.")
    details = []
    total = 0
    with ExitStack() as stack:
        readers = []
        for path in files:
            reader = PdfReader(stack.enter_context(path.open("rb")))
            if reader.is_encrypted:
                raise ValueError(f"{path.name}: encrypted PDFs are not supported.")
            count = len(reader.pages)
            if not count:
                raise ValueError(f"{path.name} is empty.")
            readers.append(reader)
            total += count
            details.append(f"{path.name}: {count} pages")
        if opts.mode == "merge":
            if output:
                write_pdf((p for r in readers for p in r.pages), output / "merged.pdf")
            return [f"merged.pdf | {total} pages", *details]
        parts = []
        step = int(opts.pages)
        for idx, (file, reader) in enumerate(zip(files, readers), 1):
            count = len(reader.pages)
            for start in range(0, count, step):
                end = min(start + step, count)
                name = f"{idx:03}_{file.stem}_{start+1:04}-{end:04}.pdf"
                if output:
                    write_pdf((reader.pages[j] for j in range(start, end)), output / name)
                parts.append(name)
        return [f"{len(parts)} parts | {total} pages", *parts]


def execute(opts, apply=False, expected=None):
    folder = opts.folder.resolve()
    files = sources(folder)
    signature = []
    for path in files:
        info = path.stat()
        signature.append((path, info.st_size, info.st_mtime_ns, info.st_ino))
    if expected is not None and expected != signature:
        raise ValueError("Inputs changed since preview. Preview again.")
    if not apply:
        rows = process(files, opts, None)
        return [f"Preview only | {len(files)} inputs", "", *rows], signature
    # Each run gets a new directory outside the top-level input set.
    out = Path(tempfile.mkdtemp(prefix=NAME + "-", dir=folder))
    try:
        rows = process(files, opts, out)
    except Exception as exc:
        raise RuntimeError(f"{exc}\nOutput incomplete. Inspect {out}") from exc
    return [f"Output: {out}", "", *rows], signature


def parser():
    cli = argparse.ArgumentParser(description=SUMMARY)
    cli.add_argument("folder", type=Path, help="Input folder (top level only)")
    for key, label, default, choices in FIELDS:
        cli.add_argument("--" + key.replace("_", "-"), default=default,
                         choices=choices, help=f"{label} (default: {default})")
    cli.add_argument("--apply", action="store_true", help="Run instead of previewing")
    return cli


def desktop():
    import queue
    import threading
    import tkinter as tk
    from tkinter import filedialog, ttk, messagebox

    root = tk.Tk()
    root.title(NAME + "   ·   QuietLoop")
    root.geometry("860x650")
    root.minsize(740, 570)
    root.configure(bg="#f2f5f8")
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(15, 9),
                    background="#e3e9f0", foreground="#17243d", borderwidth=0)
    style.map("TButton", background=[("active", "#d2dce8")])
    style.configure("Run.TButton", background=ACCENT, foreground="white")
    style.map("Run.TButton", background=[("disabled", "#ced7e3"), ("active", "#19314f")])
    style.configure("TCombobox", padding=6, arrowsize=15)
    style.configure("TEntry", padding=7)
    bar = tk.Frame(root, bg="#11213a", padx=26, pady=18)
    bar.pack(fill="x")
    tk.Label(bar, text=NAME, bg="#11213a", fg="white",
             font=("Segoe UI", 21, "bold")).pack(anchor="w")
    tk.Label(bar, text=SUMMARY, bg="#11213a", fg="#c8d9ec",
             font=("Segoe UI", 11)).pack(anchor="w")
    form = tk.Frame(root, bg="#f2f5f8", padx=26, pady=14)
    form.pack(fill="x")
    form.columnconfigure(1, weight=1)
    folder = tk.StringVar()
    values = {}
    inputs = []

    def label(row, title):
        tk.Label(form, text=title, bg="#f2f5f8", fg="#263853",
                 font=("Segoe UI", 10, "bold")).grid(row=row, column=0, sticky="w", padx=(0, 18))

    def browse():
        selected = filedialog.askdirectory(mustexist=True)
        if selected:
            folder.set(selected)

    label(0, "Input folder")
    path = ttk.Entry(form, textvariable=folder, font=("Segoe UI", 10))
    path.grid(row=0, column=1, sticky="ew", pady=4)
    chooser = ttk.Button(form, text="Browse…", command=browse)
    chooser.grid(row=0, column=2, padx=(10, 0))
    inputs.extend([(path, "normal"), (chooser, "normal")])
    for idx, (key, title, default, choices) in enumerate(FIELDS, 1):
        label(idx, title)
        var = values[key] = tk.StringVar(value=default)
        if choices:
            box = ttk.Combobox(form, textvariable=var, values=choices, state="readonly")
        else:
            box = ttk.Entry(form, textvariable=var, font=("Segoe UI", 10))
        box.grid(row=idx, column=1, columnspan=2, sticky="ew", pady=3)
        inputs.append((box, "readonly" if choices else "normal"))

    bottom = tk.Frame(root, bg="#f2f5f8", padx=26, pady=16)
    bottom.pack(side="bottom", fill="x")
    status = tk.StringVar(value="Choose a folder, then preview.")
    tk.Label(bottom, textvariable=status, bg="#f2f5f8", fg="#314766",
             font=("Segoe UI", 10)).pack(side="left")
    panel = tk.Frame(root, bg="white", padx=12, pady=10)
    panel.pack(fill="both", expand=True, padx=26)
    scroll = ttk.Scrollbar(panel)
    scroll.pack(side="right", fill="y")
    output = tk.Text(panel, font=("Consolas", 10), fg="#1e3453", wrap="word",
                     borderwidth=0, yscrollcommand=scroll.set, state="disabled")
    scroll.config(command=output.yview)
    output.pack(fill="both", expand=True)
    results = queue.Queue()
    snapshot = None
    busy = False

    def show(text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("end", text)
        output.configure(state="disabled")

    def reset(*_):
        nonlocal snapshot
        snapshot = None
        run_btn.configure(state="disabled")
        status.set("Preview required.")
        show("Preview will appear here. No files have been changed.")

    def work(opts, apply, expected):
        try:
            rows, signature = execute(opts, apply, expected)
            results.put((rows, signature, None))
        except Exception as exc:
            results.put((None, None, str(exc) or type(exc).__name__))

    def poll(apply):
        nonlocal snapshot, busy
        try:
            rows, signature, error = results.get_nowait()
        except queue.Empty:
            root.after(100, poll, apply)
            return
        busy = False
        for item, state in inputs:
            item.configure(state=state)
        snapshot = None if apply or error else signature
        run_btn.configure(state="normal" if snapshot is not None else "disabled")
        status.set("Check details" if error else ("Finished" if apply else "Preview ready"))
        show(error or "\n".join(rows))

    def begin(apply):
        nonlocal busy
        if busy or not folder.get().strip():
            return
        if apply and (snapshot is None or not messagebox.askokcancel(
                NAME, "Create a new output folder inside the selected folder?", parent=root)):
            return
        opts = argparse.Namespace(folder=Path(folder.get()),
                                  **{k: v.get() for k, v in values.items()})
        busy = True
        for item, _ in inputs:
            item.configure(state="disabled")
        run_btn.configure(state="disabled")
        status.set("Working…")
        threading.Thread(target=work, args=(opts, apply, snapshot)).start()
        root.after(100, poll, apply)

    run_btn = ttk.Button(bottom, text="Create output", command=lambda: begin(True),
                         style="Run.TButton", state="disabled")
    run_btn.pack(side="right")
    preview = ttk.Button(bottom, text="Preview", command=lambda: begin(False))
    preview.pack(side="right", padx=10)
    inputs.append((preview, "normal"))
    for var in [folder, *values.values()]:
        var.trace_add("write", reset)
    show("Preview first. Each run creates a new folder and keeps the original files.")
    root.protocol("WM_DELETE_WINDOW", lambda: None if busy else root.destroy())
    root.mainloop()


def main():
    if len(sys.argv) == 1:
        desktop()
        return 0
    cli = parser()
    opts = cli.parse_args()
    try:
        lines, _ = execute(opts, opts.apply)
        for line in lines:
            print(line)
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
