import csv
import os
import re
from datetime import datetime
from difflib import SequenceMatcher
from itertools import combinations

class Submission:
    def __init__(self, roll_no, name, subject, text, date=None):
        self.roll_no = roll_no
        self.name = name
        self.subject = subject
        self.text = text
        self.date = date or datetime.now().strftime("%d-%m-%Y %H:%M")

class SubmissionManager:
    FILE = "submissions.csv"
    FIELDS = ["roll_no", "name", "subject", "text", "date"]

    def __init__(self):
        self.items = {}
        self.load()

    def load(self):
        if os.path.exists(self.FILE):
            with open(self.FILE, newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    self.items[row["roll_no"]] = Submission(**row)

    def save(self):
        with open(self.FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDS)
            writer.writeheader()
            for s in self.items.values():
                writer.writerow(vars(s))

class Checker:
    @staticmethod
    def similarity(a, b):
        w1 = re.findall(r"\w+", a.lower())
        w2 = re.findall(r"\w+", b.lower())
        return round(SequenceMatcher(None, w1, w2).ratio() * 100, 2)

    @staticmethod
    def common_sentences(a, b):
        def split(t):
            return {s.strip().lower() for s in re.split(r"[.!?\n]+", t) if s.strip()}
        return split(a) & split(b)

    @staticmethod
    def level(score):
        if score >= 70:
            return "HIGH"
        if score >= 40:
            return "MEDIUM"
        return "LOW"

manager = SubmissionManager()

def add_submission(from_file=False):
    roll = input("Roll No: ").strip()
    if not roll or roll in manager.items:
        print("Roll No is empty or already exists")
        return
    name = input("Name: ").strip()
    subject = input("Subject: ").strip()
    if from_file:
        path = input("TXT file path: ").strip().strip('"')
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except (OSError, UnicodeDecodeError):
            print("Cannot read file")
            return
    else:
        text = input("Assignment text: ")
    if not text.strip():
        print("Text is empty")
        return
    manager.items[roll] = Submission(roll, name, subject, text.strip())
    manager.save()
    print("Saved!")

def view_all():
    if not manager.items:
        print("No submissions")
    for s in manager.items.values():
        print(f"{s.roll_no} | {s.name} | {s.subject} | {s.date}")

def search():
    s = manager.items.get(input("Roll No: ").strip())
    if s:
        print(f"{s.name} | {s.subject} | {s.date}\n{s.text}")
    else:
        print("Not found")

def delete():
    if manager.items.pop(input("Roll No: ").strip(), None):
        manager.save()
        print("Deleted")
    else:
        print("Not found")

def compare_two():
    a = manager.items.get(input("First Roll No: ").strip())
    b = manager.items.get(input("Second Roll No: ").strip())
    if not a or not b:
        print("Not found")
        return
    score = Checker.similarity(a.text, b.text)
    print(f"Similarity: {score}% ({Checker.level(score)})")
    for line in Checker.common_sentences(a.text, b.text):
        print("Matched:", line)

def get_results():
    results = []
    for a, b in combinations(manager.items.values(), 2):
        if a.subject.lower() == b.subject.lower():
            score = Checker.similarity(a.text, b.text)
            results.append((a.roll_no, b.roll_no, a.subject, score, Checker.level(score)))
    return sorted(results, key=lambda r: r[3], reverse=True)

def compare_all():
    results = get_results()
    if not results:
        print("Need 2 submissions in same subject")
    for r1, r2, subject, score, level in results:
        print(f"{r1} vs {r2} | {subject} | {score}% | {level}")

def export_report():
    results = get_results()
    if not results:
        print("Nothing to export")
        return
    with open("report.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Roll 1", "Roll 2", "Subject", "Similarity %", "Level"])
        writer.writerows(results)
    print("report.csv created")

def statistics():
    results = get_results()
    print("Total submissions:", len(manager.items))
    print("Pairs checked:", len(results))
    print("High risk pairs:", sum(r[4] == "HIGH" for r in results))

MENU = {
    "1": ("Add Submission", add_submission),
    "2": ("Upload TXT File", lambda: add_submission(True)),
    "3": ("View All", view_all),
    "4": ("Search", search),
    "5": ("Delete", delete),
    "6": ("Compare Two", compare_two),
    "7": ("Compare All", compare_all),
    "8": ("Export Report", export_report),
    "9": ("Statistics", statistics),
}

def run_menu():
    while True:
        print("\n===== Assignment Plagiarism Detector =====")
        for key, (title, _) in MENU.items():
            print(f"{key}. {title}")
        print("0. Exit")
        choice = input("Enter choice: ").strip()
        if choice == "0":
            break
        if choice in MENU:
            MENU[choice][1]()
        else:
            print("Invalid choice")

if __name__ == "__main__":
    run_menu()