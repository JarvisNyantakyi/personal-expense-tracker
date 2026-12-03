"""Personal Expense Tracker   -  Tkinter window.
Run with:  python expense_tracker.py
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import database
class ExpenseTrackerApp:
    def __init__(self, root, db_path="expenses.db"):
        self.root = root
        self.conn = database.connect(db_path)
        root.title("Personal Expense Tracker")
        root.geometry("860x560")
        root.configure(bg="white")
        style =  ttk.Style()
        style.theme_use("clam")
        style.configure(".", font=("Arial", 11), background="white")
        style.configure("Treeview", rowheight=26)
        style.configure("Treeview.Heading", font=("Arial", 11, "bold"))
        style.configure("Title.TLabel", font=("Arial", 18, "bold"), foreground="#1F5F4A") 
        style.configure("Total.TLabel", font=("Arial", 14, "bold"), foreground="#1F5F4A")
        ttk.Label(root, text="Personal Expense Tracker",  style="Title.TLabel").pack(
            anchor="w", padx=16, pady=(14, 6))
        self.build_form()
        self.build_table()
        self.build_footer()
        self.refresh()
    # ---------- layout ----------
    def build_form(self):
        form = ttk.LabelFrame(self.root, text="Add an expense", padding=10)
        form.pack(fill="x", padx=16, pady=6)  
        ttk.Label(form, text="Date").grid(row=0, column=0, sticky="w")
        ttk.Label(form, text="Description").grid(row=0, column=1, sticky="w")
        ttk.Label(form, text="Amount ($)").grid(row=0, column=2, sticky="w")
        ttk.Label(form, text="Category").grid(row=0, column=3, sticky="w")
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.desc_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.date_var, width=12).grid(row=1, column=0, padx=(0, 8))
        ttk.Entry(form, textvariable=self.desc_var, width=28).grid(row=1, column=1, padx=(0, 8))
        ttk.Entry(form, textvariable=self.amount_var, width=10).grid(row=1, column=2, padx=(0, 8))
        categories = database.get_categories(self.conn)
        self.category_box = ttk.Combobox(form, textvariable=self.category_var,
                                         values=categories,  state="readonly", width=16)
        self.category_box.current(0)
        self.category_box.grid(row=1, column=3, padx=(0, 8))
        ttk.Button(form, text="Add Expense", command=self.add_expense).grid(row=1, column=4)
    def build_table(self):
        bar = ttk.Frame(self.root)
        bar.pack(fill="x", padx=16, pady=(8, 2))
        ttk.Label(bar, text="Show category:").pack(side  = "left")
        self.filter_var = tk.StringVar(value="All")
        filter_box = ttk.Combobox(bar, textvariable=self.filter_var, state="readonly", width=16,
                                  values=["All"] + database.get_categories(self.conn))
        filter_box.pack(side="left",  padx=6)
        filter_box.bind("<<ComboboxSelected>>", lambda event: self.refresh())
        ttk.Button(bar, text="Delete Selected", command=self.delete_selected).pack(side="right")
        columns = ("date", "description", "amount", "category")
        self.table = ttk.Treeview(self.root, columns=columns, show="headings", height   =  10)
        for col, width in zip(columns, (110, 320, 110, 160)):
            self.table.heading(col, text=col.title())
            self.table.column(col, width=width, anchor="e" if col == "amount" else "w")
        self.table.pack(fill="both", expand=True, padx=16, pady=4)
    def build_footer(self):
        self.total_var = tk.StringVar()
        ttk.Label(self.root, textvariable=self.total_var, style="Total.TLabel").pack(
            anchor   = "e", padx=16, pady=(4, 14))
    # ---------- actions ----------
    def add_expense(self):
        try:
            database.add_expense(self.conn, self.date_var.get(), self.desc_var.get(),
                                 self.amount_var.get(), self.category_var.get())
        except ValueError as error:
            messagebox.showerror("Could not add expense", str(error))
            return
        self.desc_var.set("")
        self.amount_var.set("")
        self.refresh()
    def delete_selected(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("Delete", "Click an expense in the list first.")
            return
        if messagebox.askyesno("Delete", "Delete the selected expense?"):
            for item in selected:
                database.delete_expense(self.conn, int(item))
            self.refresh()
    def refresh(self):
        for item in self.table.get_children():
            self.table.delete(item)
        expenses = database.get_expenses(self.conn, self.filter_var.get())
        for expense_id, day, desc, amount, category in expenses:
            self.table.insert("", "end", iid=str(expense_id),
                              values=(day, desc, f"${amount:,.2f}", category))
        total = database.calculate_total(expenses)
        label = "Total" if self.filter_var.get() == "All" else f"Total ({self.filter_var.get()})"
        self.total_var.set(f"{label}: ${total:,.2f}")
if __name__ == "__main__":
    root = tk.Tk()
    ExpenseTrackerApp(root)
    root.mainloop()
