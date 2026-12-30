import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from main import manager, Submission, Checker, get_results, export_report

root = tk.Tk()
root.title("Assignment Plagiarism Detector")
root.geometry("750x600")

tk.Label(root, text="Assignment Plagiarism Detector", font=("Arial", 18, "bold"),
         bg="#1f4e79", fg="white", pady=10).pack(fill="x")

form = tk.Frame(root, pady=10)
form.pack()
entries = {}
for i, label in enumerate(["Roll No", "Name", "Subject"]):
    tk.Label(form, text=label).grid(row=i, column=0, sticky="w")
    entries[label] = tk.Entry(form, width=50)
    entries[label].grid(row=i, column=1, pady=2)
tk.Label(form, text="Text").grid(row=3, column=0, sticky="nw")
text_box = tk.Text(form, width=50, height=5)
text_box.grid(row=3, column=1)

table = ttk.Treeview(root, columns=("roll", "name", "subject", "date"), show="headings", height=8)
for col in ("roll", "name", "subject", "date"):
    table.heading(col, text=col.title())
    table.column(col, width=170)

def refresh():
    table.delete(*table.get_children())
    for s in manager.items.values():
        table.insert("", "end", iid=s.roll_no, values=(s.roll_no, s.name, s.subject, s.date))

def upload():
    path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
    if path:
        try:
            with open(path, encoding="utf-8") as f:
                content = f.read()
        except (OSError, UnicodeDecodeError):
            messagebox.showerror("Error", "Cannot read file")
            return
        text_box.delete("1.0", "end")
        text_box.insert("1.0", content)

def add():
    roll, name, subject = (e.get().strip() for e in entries.values())
    text = text_box.get("1.0", "end").strip()
    if not all([roll, name, subject, text]):
        messagebox.showwarning("Warning", "Fill all fields")
        return
    if roll in manager.items:
        messagebox.showwarning("Warning", "Roll No already exists")
        return
    manager.items[roll] = Submission(roll, name, subject, text)
    manager.save()
    refresh()
    for e in entries.values():
        e.delete(0, "end")
    text_box.delete("1.0", "end")

def delete():
    selected = table.selection()
    if selected and messagebox.askyesno("Confirm", "Delete selected?"):
        for roll in selected:
            manager.items.pop(roll, None)
        manager.save()
        refresh()

def compare_two():
    selected = table.selection()
    if len(selected) != 2:
        messagebox.showinfo("Info", "Ctrl press chesi 2 rows select cheyyi")
        return
    a, b = (manager.items[r] for r in selected)
    score = Checker.similarity(a.text, b.text)
    matched = "\n".join(Checker.common_sentences(a.text, b.text)) or "None"
    messagebox.showinfo("Result", f"{a.name} vs {b.name}\n{score}% ({Checker.level(score)})\n\nMatched:\n{matched}")

def compare_all():
    lines = [f"{a} vs {b} | {s} | {score}% | {level}" for a, b, s, score, level in get_results()]
    messagebox.showinfo("All Results", "\n".join(lines) or "Not enough data")

def export():
    if get_results():
        export_report()
        messagebox.showinfo("Export", "report.csv created")
    else:
        messagebox.showinfo("Export", "Nothing to export")

buttons = tk.Frame(root)
buttons.pack(pady=5)
for title, command in [("Add", add), ("Upload TXT", upload), ("Delete", delete),
                       ("Compare Two", compare_two), ("Compare All", compare_all), ("Export", export)]:
    tk.Button(buttons, text=title, command=command, width=12, bg="#2e75b6", fg="white").pack(side="left", padx=3)

table.pack(padx=10, pady=10, fill="both", expand=True)
refresh()
root.mainloop()