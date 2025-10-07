#!/usr/bin/env python3
"""
Personal Expense Tracker
Save this file as expense_tracker.py and run: python expense_tracker.py
"""

import csv
import os
import sys
from datetime import datetime
from collections import defaultdict

# Optional imports for plots and PDF export
try:
    import matplotlib.pyplot as plt
except Exception:
    plt = None

try:
    from fpdf import FPDF
except Exception:
    FPDF = None

DATA_FILE = "expenses.csv"
DATE_FORMAT = "%Y-%m-%d"  # ISO format: 2024-10-13

# -------------------------
# File handling / data load
# -------------------------
def load_expenses(filename=DATA_FILE):
    expenses = []
    if not os.path.exists(filename):
        return expenses
    with open(filename, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                amount = float(row.get("amount", "0") or 0)
            except ValueError:
                amount = 0.0
            expenses.append({
                "date": row.get("date", ""),
                "category": row.get("category", ""),
                "amount": amount,
                "note": row.get("note", "")
            })
    return expenses

def save_expenses(expenses, filename=DATA_FILE):
    fieldnames = ["date", "category", "amount", "note"]
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for e in expenses:
            writer.writerow({
                "date": e["date"],
                "category": e["category"],
                "amount": "{:.2f}".format(e["amount"]),
                "note": e.get("note", "")
            })

# -------------------------
# Utility functions
# -------------------------
def parse_date(s):
    s = s.strip()
    if not s:
        return None
    try:
        dt = datetime.strptime(s, DATE_FORMAT)
        return dt
    except ValueError:
        return None

def input_amount(prompt="Amount: "):
    while True:
        s = input(prompt).strip()
        try:
            amt = float(s)
            if amt < 0:
                print("Amount cannot be negative. Try again.")
                continue
            return round(amt, 2)
        except ValueError:
            print("Invalid number. Enter amount like 50 or 23.45")

# -------------------------
# Core features
# -------------------------
def add_expense(expenses):
    print("\nAdd Expense (date format: YYYY-MM-DD). Leave date blank for today.")
    date_in = input("Date (YYYY-MM-DD): ").strip()
    if date_in == "":
        date_str = datetime.today().strftime(DATE_FORMAT)
    else:
        parsed = parse_date(date_in)
        if parsed is None:
            print("Invalid date format. Use YYYY-MM-DD. Aborting add.")
            return
        date_str = parsed.strftime(DATE_FORMAT)

    amount = input_amount("Amount: ")
    category = input("Category (e.g., Food, Transport, Entertainment): ").strip() or "Misc"
    note = input("Note (optional): ").strip()
    expense = {"date": date_str, "category": category, "amount": amount, "note": note}
    expenses.append(expense)
    print(f"Added: {date_str} | {category} | {amount:.2f} | {note}")

def view_expenses(expenses):
    if not expenses:
        print("\nNo expenses recorded yet.")
        return
    print("\nAll expenses:")
    print(f"{'Date':10}  {'Category':15}  {'Amount':10}  {'Note'}")
    print("-" * 60)
    for e in sorted(expenses, key=lambda x: x["date"], reverse=True):
        print(f"{e['date']:10}  {e['category'][:15]:15}  {e['amount']:10.2f}  {e.get('note','')}")
    print("-" * 60)
    total = sum(e["amount"] for e in expenses)
    print(f"Total saved expenses: {total:.2f}")

def generate_report(expenses):
    if not expenses:
        print("\nNo data to generate report.")
        return

    total = sum(e["amount"] for e in expenses)
    by_category = defaultdict(float)
    monthly = defaultdict(float)
    for e in expenses:
        by_category[e["category"]] += e["amount"]
        m = e["date"][:7]  # "YYYY-MM"
        monthly[m] += e["amount"]

    print("\n=== Expense Report ===")
    print(f"Total spending (all time): {total:.2f}\n")

    print("Spending by category:")
    for cat, amt in sorted(by_category.items(), key=lambda x: x[1], reverse=True):
        print(f"  {cat:15} : {amt:.2f}")
    print("")

    print("Monthly totals (YYYY-MM):")
    for m, amt in sorted(monthly.items(), reverse=True):
        print(f"  {m:10} : {amt:.2f}")

    highest = max(expenses, key=lambda x: x["amount"])
    print("\nHighest single expense:")
    print(f"  {highest['date']} | {highest['category']} | {highest['amount']:.2f} | {highest.get('note','')}")

    return {"total": total, "by_category": by_category, "monthly": monthly}

# -------------------------
# Visualization
# -------------------------
def plot_category_pie(by_category, save_path=None):
    if plt is None:
        print("matplotlib not available. Install it to see charts: pip install matplotlib")
        return
    labels = list(by_category.keys())
    sizes = list(by_category.values())
    if not sizes or sum(sizes) == 0:
        print("No data to plot.")
        return
    plt.figure(figsize=(6,6))
    plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=140)
    plt.title("Spending by Category")
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path)
        print(f"Saved pie chart to {save_path}")
    plt.show()

def plot_monthly_bar(monthly, top_n=12, save_path=None):
    if plt is None:
        print("matplotlib not available. Install it to see charts: pip install matplotlib")
        return
    items = sorted(monthly.items())
    if not items:
        print("No monthly data to plot.")
        return
    labels = [k for k,_ in items][-top_n:]
    values = [v for _,v in items][-top_n:]
    plt.figure(figsize=(10,5))
    plt.bar(labels, values)
    plt.xticks(rotation=45, ha='right')
    plt.ylabel("Amount")
    plt.title("Monthly Spending")
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path)
        print(f"Saved bar chart to {save_path}")
    plt.show()

# -------------------------
# PDF export
# -------------------------
def export_report_pdf(report_dict, filename="expense_report.pdf", chart_paths=None):
    if FPDF is None:
        print("FPDF not installed. To enable PDF export run: pip install fpdf")
        return
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Personal Expense Tracker - Report", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.ln(4)

    pdf.cell(0, 8, f"Total spending (all time): {report_dict['total']:.2f}", ln=True)
    pdf.ln(4)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Spending by Category:", ln=True)
    pdf.set_font("Arial", size=11)
    for cat, amt in sorted(report_dict["by_category"].items(), key=lambda x: x[1], reverse=True):
        pdf.cell(0, 7, f" - {cat}: {amt:.2f}", ln=True)
    pdf.ln(4)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Monthly totals (sample):", ln=True)
    pdf.set_font("Arial", size=11)
    for m, amt in sorted(report_dict["monthly"].items(), reverse=True)[:12]:
        pdf.cell(0, 7, f" - {m}: {amt:.2f}", ln=True)

    if chart_paths:
        for path in chart_paths:
            if os.path.exists(path):
                pdf.add_page()
                pdf.image(path, x=10, y=20, w=pdf.w - 20)
    pdf.output(filename)
    print(f"Report exported to {filename}")

# -------------------------
# Interactive menu
# -------------------------
def main_menu():
    expenses = load_expenses()
    while True:
        print("\nWelcome to Personal Expense Tracker")
        print("1. Add an Expense")
        print("2. View All Expenses")
        print("3. Generate Report")
        print("4. Plot Charts (pie and monthly bar)")
        print("5. Save and Exit")
        print("6. Export report to PDF (optional)")
        choice = input("Enter your choice (1-6): ").strip()
        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            generate_report(expenses)
        elif choice == "4":
            rep = generate_report(expenses) or {}
            if rep:
                pie_path = "by_category_pie.png"
                bar_path = "monthly_bar.png"
                plot_category_pie(rep["by_category"], save_path=pie_path)
                plot_monthly_bar(rep["monthly"], save_path=bar_path)
        elif choice == "5":
            save_expenses(expenses)
            print(f"Saved {len(expenses)} expenses to {DATA_FILE}. Exiting.")
            break
        elif choice == "6":
            rep = generate_report(expenses)
            if not rep:
                continue
            pie_path = "by_category_pie.png"
            bar_path = "monthly_bar.png"
            if plt is not None:
                plot_category_pie(rep["by_category"], save_path=pie_path)
                plot_monthly_bar(rep["monthly"], save_path=bar_path)
            export_report_pdf(rep, filename="expense_report.pdf", chart_paths=[pie_path, bar_path])
        else:
            print("Invalid choice. Choose 1-6.")

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nInterrupted. Exiting.")
        sys.exit(0)