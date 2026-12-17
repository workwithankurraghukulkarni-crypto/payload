# app.py
# Payload - Payroll Management System (working prototype)
# This file builds all the screens (the graphical interface) using Tkinter.
# The maths is in payroll.py, and saving/loading is in storage.py.
#
# Run it with:   python3 app.py

import csv
import os
import random
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog

import payroll
import storage

# ============================================================
# 1. COLOURS AND FONTS (same theme as our Deliverable 14 report)
# ============================================================
BLUE_DARK = "#2E4F86"     # header, main buttons
BLUE = "#4069A6"          # hover colour
BLUE_LIGHT = "#DFE7F1"    # sidebar, table headings
YELLOW = "#F2C230"        # accent buttons, highlight strip
YELLOW_LIGHT = "#FBF2D7"  # cards, notices
PAPER = "#FBFAF7"         # page background
INK = "#1E2430"           # main text
GREY = "#5B6472"          # small text
RED = "#B42318"           # errors and warnings
GREEN = "#1F7A4D"         # success messages
FONT = "Helvetica"

# ============================================================
# 2. APP STATE (information the app remembers while it runs)
# ============================================================
data = storage.load_data()   # all employees, clients, rules, payroll...
current_user = None          # who is logged in
content = None               # the big area on the right where pages are drawn
nav_buttons = []             # the sidebar buttons

# ============================================================
# 3. THE MAIN WINDOW AND BUTTON STYLES
# ============================================================
window = tk.Tk()
window.title("Payload - Payroll Management System")
window.geometry("1180x740")
window.minsize(1050, 680)
window.configure(bg=PAPER)

style = ttk.Style()
style.theme_use("clam")  # "clam" lets us choose our own button colours on a Mac

style.configure("Primary.TButton", background=BLUE_DARK, foreground="white",
                font=(FONT, 12, "bold"), padding=(14, 8), borderwidth=0)
style.map("Primary.TButton", background=[("active", BLUE)])

style.configure("Accent.TButton", background=YELLOW, foreground=INK,
                font=(FONT, 12, "bold"), padding=(14, 8), borderwidth=0)
style.map("Accent.TButton", background=[("active", "#E0AE14")])

style.configure("Light.TButton", background="white", foreground=BLUE_DARK,
                font=(FONT, 11), padding=(12, 6), borderwidth=1)
style.map("Light.TButton", background=[("active", BLUE_LIGHT)])

style.configure("Nav.TButton", background=BLUE_LIGHT, foreground=INK, anchor="w",
                font=(FONT, 12), padding=(18, 11), borderwidth=0)
style.map("Nav.TButton", background=[("active", "#C9D6EA")])

style.configure("NavActive.TButton", background=BLUE_DARK, foreground="white", anchor="w",
                font=(FONT, 12, "bold"), padding=(18, 11), borderwidth=0)
style.map("NavActive.TButton", background=[("active", BLUE_DARK)])

style.configure("Treeview", rowheight=30, font=(FONT, 11), background="white",
                fieldbackground="white", foreground=INK, borderwidth=0)
style.configure("Treeview.Heading", font=(FONT, 11, "bold"), background=BLUE_LIGHT,
                foreground="black", relief="flat", padding=(6, 6))
style.map("Treeview", background=[("selected", "#F7E3A1")], foreground=[("selected", INK)])
style.configure("TEntry", padding=6)
style.configure("TCombobox", padding=5)
style.map("TCombobox", fieldbackground=[("readonly", "white")], background=[("readonly", "white")])


# ============================================================
# 4. SMALL HELPER FUNCTIONS
# ============================================================
def save():
    storage.save_data(data)


def clear_window():
    """Removes everything from the window, so a new screen can be drawn."""
    for widget in window.winfo_children():
        widget.destroy()


def clear_content():
    """Removes everything from the page area (keeps header and sidebar)."""
    for widget in content.winfo_children():
        widget.destroy()


def find_user(username):
    for user in data["users"]:
        if user["username"] == username:
            return user
    return None


def get_employee(emp_id):
    for employee in data["employees"]:
        if employee["id"] == emp_id:
            return employee
    return None


def client_name(client_id):
    for client in data["clients"]:
        if client["id"] == client_id:
            return client["name"]
    return "-"


def employees_of(client_id):
    """Only the employees of one client company (keeps client data separate)."""
    result = []
    for employee in data["employees"]:
        if employee["client"] == client_id:
            result.append(employee)
    return result


def page_title(title, subtitle):
    """Draws a page heading with a small grey line under it."""
    tk.Label(content, text=title, font=(FONT, 22, "bold"), fg=INK, bg=PAPER).pack(anchor="w")
    tk.Label(content, text=subtitle, font=(FONT, 12), fg=GREY, bg=PAPER).pack(anchor="w", pady=(2, 14))


def notice(text, colour=YELLOW_LIGHT, text_colour=INK):
    """A coloured message box inside the page."""
    box = tk.Frame(content, bg=colour, highlightbackground=YELLOW, highlightcolor=YELLOW, highlightthickness=1)
    box.pack(fill="x", pady=(0, 12))
    tk.Label(box, text=text, font=(FONT, 12), fg=text_colour, bg=colour,
             justify="left", wraplength=780).pack(anchor="w", padx=14, pady=10)
    return box


def stat_card(parent, title, value, column):
    """A small card with a big number, used on the dashboards."""
    card = tk.Frame(parent, bg="white", highlightbackground=BLUE_LIGHT, highlightthickness=2)
    card.grid(row=0, column=column, padx=(0, 14), sticky="nsew")
    tk.Frame(card, bg=YELLOW, height=4).pack(fill="x")
    tk.Label(card, text=value, font=(FONT, 26, "bold"), fg=BLUE_DARK, bg="white").pack(anchor="w", padx=16, pady=(10, 0))
    tk.Label(card, text=title, font=(FONT, 11), fg=GREY, bg="white").pack(anchor="w", padx=16, pady=(0, 12))
    parent.grid_columnconfigure(column, weight=1)


def make_table(parent, columns, widths, height=8, multi_select=False):
    """Creates a table (Treeview) with a scrollbar."""
    frame = tk.Frame(parent, bg=PAPER)
    frame.pack(fill="x", pady=(0, 10))
    select_mode = "extended" if multi_select else "browse"
    table = ttk.Treeview(frame, columns=columns, show="headings", height=height, selectmode=select_mode)
    for i in range(len(columns)):
        table.heading(columns[i], text=columns[i])
        table.column(columns[i], width=widths[i], anchor="w")
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    table.pack(side="left", fill="x", expand=True)
    scrollbar.pack(side="right", fill="y")
    return table


def button_row(parent):
    row = tk.Frame(parent, bg=PAPER)
    row.pack(anchor="w", pady=(0, 12))
    return row


def form_field(parent, label, row, widget, column=0):
    """Puts a label and an input box side by side in a form.
    column=0 is the left half of the form, column=2 is the right half."""
    tk.Label(parent, text=label, font=(FONT, 11, "bold"), fg=INK, bg=YELLOW_LIGHT).grid(
        row=row, column=column, sticky="w", padx=(16, 10), pady=6)
    widget.grid(row=row, column=column + 1, sticky="w", padx=(0, 24), pady=6)


def form_box(title):
    box = tk.Frame(content, bg=YELLOW_LIGHT, highlightbackground=YELLOW, highlightcolor=YELLOW, highlightthickness=1)
    box.pack(fill="x", pady=(4, 0))
    tk.Label(box, text=title, font=(FONT, 13, "bold"), fg=INK, bg=YELLOW_LIGHT).grid(
        row=0, column=0, columnspan=4, sticky="w", padx=16, pady=(12, 4))
    return box


# ============================================================
# 5. LOGIN SCREEN (Deliverable 9, Requirement 1)
# ============================================================
def show_login():
    clear_window()
    background = tk.Frame(window, bg=BLUE_LIGHT)
    background.pack(fill="both", expand=True)

    card = tk.Frame(background, bg="white", highlightbackground=YELLOW, highlightcolor=YELLOW,
                    highlightthickness=3, padx=44, pady=32)
    card.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(card, text="Payload", font=(FONT, 36, "bold"), fg=BLUE_DARK, bg="white").pack()
    tk.Label(card, text="Every payment, delivered accurately and on time",
             font=(FONT, 12, "italic"), fg=GREY, bg="white").pack(pady=(0, 22))

    tk.Label(card, text="User ID", font=(FONT, 11, "bold"), fg=INK, bg="white").pack(anchor="w")
    user_entry = ttk.Entry(card, width=34, font=(FONT, 12))
    user_entry.pack(pady=(2, 10))
    tk.Label(card, text="Password", font=(FONT, 11, "bold"), fg=INK, bg="white").pack(anchor="w")
    pass_entry = ttk.Entry(card, width=34, font=(FONT, 12), show="•")
    pass_entry.pack(pady=(2, 14))

    def on_login(event=None):
        try_login(user_entry.get(), pass_entry.get())

    pass_entry.bind("<Return>", on_login)
    ttk.Button(card, text="Log in", style="Primary.TButton", command=on_login).pack(fill="x", pady=(4, 8))
    ttk.Button(card, text="Load sample data", style="Accent.TButton", command=load_sample).pack(fill="x")

    tk.Label(card, text="Demo accounts\n"
                        "Payroll officer:  officer / officer123\n"
                        "Client (Apex Motors):  apex_hr / apex123\n"
                        "Client (Skyline Aviation):  skyline_hr / skyline123\n"
                        "Employee:  E101 / emp123",
             font=(FONT, 10), fg=GREY, bg="white", justify="left").pack(anchor="w", pady=(18, 0))
    user_entry.focus()


def try_login(username, password):
    global current_user
    user = find_user(username.strip())

    if user is None:
        messagebox.showerror("Login failed", "The user ID or password is wrong.")
        return
    if user["locked"]:
        messagebox.showerror("Account locked", "This account is locked after 5 wrong attempts.\n"
                                               "Please ask the administrator to reset your password.")
        return

    if password != user["password"]:
        user["failed"] = user["failed"] + 1
        if user["failed"] >= 5:
            user["locked"] = True
            save()
            messagebox.showerror("Account locked", "5 wrong attempts. This account is now locked.")
            return
        save()
        left = 5 - user["failed"]
        messagebox.showerror("Login failed", "Wrong password. " + str(left) + " attempt(s) left before the account locks.")
        return

    # Staff roles must also enter a one-time password (OTP).
    if user["role"] != "Employee":
        otp = random.randint(1000, 9999)
        messagebox.showinfo("OTP sent", "An OTP was sent to your registered mobile number.\n\n"
                                        "(Demo only) Your OTP is: " + str(otp))
        entered = simpledialog.askstring("Enter OTP", "Enter the 4-digit OTP:", parent=window)
        if entered is None or entered.strip() != str(otp):
            messagebox.showerror("Wrong OTP", "The OTP is not correct. Please log in again.")
            return

    user["failed"] = 0
    save()
    current_user = user
    show_main()


def load_sample():
    global data
    if messagebox.askyesno("Load sample data", "This resets everything to the demo data. Continue?"):
        data = storage.sample_data()
        save()
        messagebox.showinfo("Done", "Sample data loaded: 2 client companies and 6 employees.")


def logout():
    global current_user
    current_user = None
    show_login()


# ============================================================
# 6. MAIN SCREEN: HEADER + SIDEBAR + PAGE AREA
# ============================================================
def show_main():
    global content, nav_buttons
    clear_window()
    nav_buttons = []

    header = tk.Frame(window, bg=BLUE_DARK)
    header.pack(fill="x")
    tk.Label(header, text="Payload", font=(FONT, 22, "bold"), fg="white", bg=BLUE_DARK).pack(side="left", padx=(22, 10), pady=12)
    tk.Label(header, text="Payroll Management System", font=(FONT, 12), fg=YELLOW_LIGHT, bg=BLUE_DARK).pack(side="left")
    ttk.Button(header, text="Log out", style="Accent.TButton", command=logout).pack(side="right", padx=20)
    who = current_user["name"] + "  ·  " + current_user["role"]
    if current_user["role"] == "Client Representative":
        who = who + " (" + client_name(current_user["client"]) + ")"
    tk.Label(header, text=who, font=(FONT, 12), fg="white", bg=BLUE_DARK).pack(side="right", padx=10)
    tk.Frame(window, bg=YELLOW, height=4).pack(fill="x")

    body = tk.Frame(window, bg=PAPER)
    body.pack(fill="both", expand=True)
    sidebar = tk.Frame(body, bg=BLUE_LIGHT, width=230)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)
    tk.Label(sidebar, text="Payroll month\n" + data["month"], font=(FONT, 11), fg=GREY,
             bg=BLUE_LIGHT, justify="left").pack(anchor="w", padx=18, pady=(18, 14))

    content = tk.Frame(body, bg=PAPER)
    content.pack(side="left", fill="both", expand=True, padx=30, pady=22)

    # Each role sees only its own pages (role-based access).
    if current_user["role"] == "Payroll Officer":
        pages = [("Dashboard", officer_dashboard), ("Employees", employees_page),
                 ("Import Client Data", import_page), ("Run Payroll", run_payroll_page),
                 ("Payslips & Bank File", payslips_page)]
    elif current_user["role"] == "Client Representative":
        pages = [("Dashboard", client_dashboard), ("Bonus Rules", rules_page),
                 ("Bonus Approvals", approvals_page), ("Reports", reports_page)]
    else:
        pages = [("My Payslip", my_payslip_page), ("Breaks & Leaves", leaves_page)]

    for title, page_function in pages:
        button = ttk.Button(sidebar, text=title, style="Nav.TButton",
                            command=lambda t=title, f=page_function: open_page(t, f))
        button.pack(fill="x")
        nav_buttons.append(button)

    first_title, first_function = pages[0]
    open_page(first_title, first_function)


def open_page(title, page_function):
    """Highlights the chosen sidebar button and draws its page."""
    for button in nav_buttons:
        if button.cget("text") == title:
            button.configure(style="NavActive.TButton")
        else:
            button.configure(style="Nav.TButton")
    clear_content()
    page_function()


def go_to(title):
    """Opens a page by its sidebar name (used to refresh a page)."""
    for button in nav_buttons:
        if button.cget("text") == title:
            button.invoke()


# ============================================================
# 7. PAYROLL OFFICER PAGES
# ============================================================
def officer_dashboard():
    page_title("Dashboard", "Overview of this month's payroll for all client companies")

    pending = 0
    for emp_id in data["payroll"]:
        if data["payroll"][emp_id]["status"] == "Pending":
            pending = pending + 1

    cards = tk.Frame(content, bg=PAPER)
    cards.pack(fill="x", pady=(0, 20))
    stat_card(cards, "Employees", str(len(data["employees"])), 0)
    stat_card(cards, "Client companies", str(len(data["clients"])), 1)
    stat_card(cards, "Bonuses waiting for approval", str(pending), 2)
    stat_card(cards, "Payslips generated", str(len(data["payslips"])), 3)

    # The 4 steps of the monthly payroll cycle (SOP 1 from Deliverable 6).
    steps = [
        ("Import the client data", len(data["attendance"]) > 0),
        ("Calculate salary, bonus and tax", len(data["payroll"]) > 0),
        ("Clients approve the bonuses", len(data["payroll"]) > 0 and pending == 0),
        ("Generate payslips and the bank file", len(data["payslips"]) > 0),
    ]
    box = tk.Frame(content, bg="white", highlightbackground=BLUE_LIGHT, highlightthickness=2)
    box.pack(fill="x")
    tk.Label(box, text="Monthly payroll cycle", font=(FONT, 14, "bold"), fg=INK, bg="white").pack(anchor="w", padx=18, pady=(14, 6))
    number = 1
    for text, done in steps:
        if done:
            mark, colour = "✓", GREEN
        else:
            mark, colour = "○", GREY
        tk.Label(box, text=mark + "   Step " + str(number) + ":  " + text, font=(FONT, 13),
                 fg=colour, bg="white").pack(anchor="w", padx=22, pady=4)
        number = number + 1
    tk.Label(box, text="", bg="white").pack(pady=2)


def employees_page():
    page_title("Employees", "Manage employee records for every client company")

    table = make_table(content, ["ID", "Name", "Company", "Basic salary", "Bank account", "Leave balance"],
                       [70, 160, 150, 120, 170, 110], height=6)
    for employee in data["employees"]:
        table.insert("", "end", iid=employee["id"], values=(
            employee["id"], employee["name"], client_name(employee["client"]),
            payroll.money(employee["basic"]), employee["bank"], str(employee["leave_balance"]) + " days"))

    def update_salary():
        selected = table.selection()
        if not selected:
            messagebox.showinfo("Select an employee", "Click an employee in the table first.")
            return
        employee = get_employee(selected[0])
        new_salary = simpledialog.askinteger("Update salary", "New basic salary for " + employee["name"] + ":",
                                             parent=window, minvalue=1, initialvalue=employee["basic"])
        if new_salary is None:
            return
        employee["basic"] = new_salary
        save()
        messagebox.showinfo("Saved", "Salary updated to " + payroll.money(new_salary) +
                            ".\nIt will be used the next time payroll is calculated.")
        go_to("Employees")

    row = button_row(content)
    ttk.Button(row, text="Update salary of selected", style="Light.TButton", command=update_salary).pack(side="left")

    # ---- Form to add a new employee ----
    box = form_box("Add a new employee")
    id_entry = ttk.Entry(box, width=12)
    name_entry = ttk.Entry(box, width=28)
    company_names = []
    for client in data["clients"]:
        company_names.append(client["name"])
    company_box = ttk.Combobox(box, values=company_names, state="readonly", width=25)
    salary_entry = ttk.Entry(box, width=14)
    bank_entry = ttk.Entry(box, width=28)
    form_field(box, "Employee ID", 1, id_entry)
    form_field(box, "Full name", 1, name_entry, column=2)
    form_field(box, "Company", 2, company_box)
    form_field(box, "Basic salary (₹)", 2, salary_entry, column=2)
    form_field(box, "Bank account", 3, bank_entry)

    def add_employee():
        emp_id = id_entry.get().strip().upper()
        name = name_entry.get().strip()
        company = company_box.get()
        salary_text = salary_entry.get().strip()
        bank = bank_entry.get().strip()

        if emp_id == "" or name == "" or company == "" or salary_text == "":
            messagebox.showerror("Missing details", "Please fill in every field.")
            return
        if bank == "":
            messagebox.showerror("Bank details missing", "The bank account is missing.\nThe record was NOT saved.")
            return
        if get_employee(emp_id) is not None:
            messagebox.showerror("Duplicate ID", "An employee with ID " + emp_id + " already exists.")
            return
        if not salary_text.isdigit() or int(salary_text) <= 0:
            messagebox.showerror("Wrong salary", "Basic salary must be a whole number above 0.")
            return

        client_id = ""
        for client in data["clients"]:
            if client["name"] == company:
                client_id = client["id"]

        data["employees"].append({"id": emp_id, "name": name, "client": client_id,
                                  "basic": int(salary_text), "bank": bank, "leave_balance": 12})
        # Every new employee also gets a login for the Employee Portal.
        data["users"].append({"username": emp_id, "password": "emp123", "name": name,
                              "role": "Employee", "client": client_id, "failed": 0, "locked": False})
        save()
        messagebox.showinfo("Employee added", name + " was added.\nPortal login: " + emp_id + " / emp123")
        go_to("Employees")

    ttk.Button(box, text="Add employee", style="Primary.TButton", command=add_employee).grid(
        row=3, column=3, sticky="w", pady=(6, 14))


def import_page():
    page_title("Import Client Data", "Bring in attendance and project data from the client companies (CSV file)")
    notice("The file must have these columns:  employee_id, unpaid_leave_days, extra_hours, project_on_time (yes/no), rating (1-5).\n"
           "Every row is checked first. If any row has an error, the whole import stops.")

    status = tk.Label(content, text="", font=(FONT, 12, "bold"), bg=PAPER)
    status.pack(anchor="w", pady=(0, 8))
    log = tk.Text(content, height=5, font=(FONT, 11), fg=RED, bg="white", relief="flat",
                  highlightbackground=BLUE_LIGHT, highlightthickness=1)

    def choose_file():
        start_folder = os.path.join(storage.FOLDER, "sample_data")
        if not os.path.exists(start_folder):
            start_folder = storage.FOLDER   # the CSV files may sit next to app.py
        path = filedialog.askopenfilename(title="Choose the client data file", initialdir=start_folder,
                                          filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        records, errors = payroll.read_attendance_file(path, data["employees"])
        if len(errors) > 0:
            status.configure(text="Import stopped: " + str(len(errors)) + " error(s) found. The client has been informed.", fg=RED)
            log.pack(fill="x", pady=(0, 10))
            log.delete("1.0", "end")
            log.insert("end", "Error log:\n" + "\n".join(errors))
            return
        data["attendance"] = records
        save()
        messagebox.showinfo("Import complete", "Successfully uploaded: " + str(len(records)) + " records.")
        go_to("Import Client Data")

    row = button_row(content)
    ttk.Button(row, text="Choose CSV file and import", style="Primary.TButton", command=choose_file).pack(side="left")

    if len(data["attendance"]) > 0:
        status.configure(text="✓ Successfully uploaded: " + str(len(data["attendance"])) + " records", fg=GREEN)
        table = make_table(content, ["Employee ID", "Name", "Unpaid leave", "Extra hours", "Project on time", "Rating"],
                           [100, 170, 110, 110, 130, 80], height=7)
        for emp_id in data["attendance"]:
            record = data["attendance"][emp_id]
            employee = get_employee(emp_id)
            table.insert("", "end", values=(emp_id, employee["name"], str(record["unpaid_leave"]) + " days",
                                            str(record["extra_hours"]) + " h", record["project_on_time"], record["rating"]))


def run_payroll_page():
    page_title("Run Payroll", "Calculate salary, bonus, deductions and tax for every employee of every client")

    def calculate():
        if len(data["attendance"]) == 0:
            messagebox.showerror("No client data", "Please import the client data first (Import Client Data page).")
            return
        results = {}
        bonuses_sent = 0
        for employee in data["employees"]:
            record = data["attendance"].get(employee["id"])
            has_data = record is not None
            if not has_data:
                record = payroll.NO_DATA
            bonus, reasons = payroll.calculate_bonus(employee["client"], record, data["rules"])
            pay = payroll.calculate_pay(employee["basic"], record, bonus)

            if not has_data:
                status = "No project data"
            elif bonus > 0:
                status = "Pending"
                bonuses_sent = bonuses_sent + 1
            else:
                status = "No bonus"
            results[employee["id"]] = {"pay": pay, "bonus": bonus, "reasons": reasons, "status": status}

        data["payroll"] = results
        data["payslips"] = {}   # old payslips are cleared when payroll is recalculated
        save()
        messagebox.showinfo("Payroll calculated", "Payroll calculated for " + str(len(results)) + " employees.\n" +
                            str(bonuses_sent) + " bonuses were sent to the clients for approval.")
        go_to("Run Payroll")

    row = button_row(content)
    ttk.Button(row, text="Calculate payroll for " + data["month"], style="Primary.TButton", command=calculate).pack(side="left")

    if len(data["payroll"]) > 0:
        table = make_table(content, ["ID", "Name", "Company", "Basic", "Bonus", "Bonus status", "Gross", "PF", "Tax", "Net pay*"],
                           [55, 120, 125, 80, 75, 120, 85, 70, 65, 90], height=8)
        for employee in data["employees"]:
            result = data["payroll"].get(employee["id"])
            if result is None:
                continue
            pay = result["pay"]
            table.insert("", "end", values=(employee["id"], employee["name"], client_name(employee["client"]),
                                            payroll.money(pay["basic"]), payroll.money(result["bonus"]), result["status"],
                                            payroll.money(pay["gross"]), payroll.money(pay["pf"]),
                                            payroll.money(pay["tax"]), payroll.money(pay["net"])))
        tk.Label(content, text="* Net pay includes the bonus, if the client approves it.  "
                               "PF = 12% of basic.  Tax (TDS) = 5% of basic (simplified for this prototype).",
                 font=(FONT, 10), fg=GREY, bg=PAPER).pack(anchor="w")


def payslips_page():
    page_title("Payslips & Bank File", "Create the final payslips and the salary transfer file for the bank")

    def generate():
        if len(data["payroll"]) == 0:
            messagebox.showerror("No payroll yet", "Please calculate the payroll first (Run Payroll page).")
            return
        waiting = []
        for emp_id in data["payroll"]:
            if data["payroll"][emp_id]["status"] == "Pending":
                waiting.append(get_employee(emp_id)["name"])
        if len(waiting) > 0:
            messagebox.showerror("Waiting for approval", str(len(waiting)) + " bonus(es) still need client approval:\n\n" +
                                 "\n".join(waiting))
            return

        payslips = {}
        for employee in data["employees"]:
            result = data["payroll"].get(employee["id"])
            if result is None:
                continue
            record = data["attendance"].get(employee["id"], payroll.NO_DATA)
            # Only approved bonuses are paid.
            if result["status"] == "Approved":
                final_bonus = result["bonus"]
                reasons = result["reasons"]
            else:
                final_bonus = 0
                reasons = []
            slip = payroll.calculate_pay(employee["basic"], record, final_bonus)
            slip["bonus_reasons"] = reasons
            payslips[employee["id"]] = slip
        data["payslips"] = payslips
        save()
        messagebox.showinfo("Done", "Payslips generated for " + str(len(payslips)) + " employees.\n"
                                    "Employees can now see them in the Employee Portal.")
        go_to("Payslips & Bank File")

    row = button_row(content)
    ttk.Button(row, text="Generate payslips & bank file", style="Primary.TButton", command=generate).pack(side="left")

    if len(data["payslips"]) == 0:
        notice("No payslips yet. Steps: import client data → run payroll → clients approve bonuses → generate payslips.")
        return

    table = make_table(content, ["ID", "Name", "Company", "Gross", "Deductions", "Net pay", "Bank account"],
                       [60, 150, 140, 100, 100, 100, 170], height=8)
    total = 0
    for employee in data["employees"]:
        slip = data["payslips"].get(employee["id"])
        if slip is None:
            continue
        total = total + slip["net"]
        table.insert("", "end", iid=employee["id"], values=(
            employee["id"], employee["name"], client_name(employee["client"]), payroll.money(slip["gross"]),
            payroll.money(slip["pf"] + slip["tax"]), payroll.money(slip["net"]), employee["bank"]))

    tk.Label(content, text="Total to transfer:  " + payroll.money(total) + "   (" + str(len(data["payslips"])) + " employees)",
             font=(FONT, 14, "bold"), fg=BLUE_DARK, bg=PAPER).pack(anchor="w", pady=(2, 10))

    def view_selected():
        selected = table.selection()
        if not selected:
            messagebox.showinfo("Select an employee", "Click an employee in the table first.")
            return
        open_payslip_window(get_employee(selected[0]))

    def save_bank_file():
        path = filedialog.asksaveasfilename(title="Save bank file", defaultextension=".csv",
                                            initialfile="bank_transfer_" + data["month"].replace(" ", "_") + ".csv",
                                            filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["employee_id", "name", "bank_account", "net_pay"])
            for employee in data["employees"]:
                slip = data["payslips"].get(employee["id"])
                if slip is not None:
                    writer.writerow([employee["id"], employee["name"], employee["bank"], slip["net"]])
            writer.writerow(["TOTAL", "", "", total])
        messagebox.showinfo("Bank file saved", "Bank file saved.\nTotal " + payroll.money(total) +
                            " matches the sum of all net pay.")

    row2 = button_row(content)
    ttk.Button(row2, text="View payslip of selected", style="Light.TButton", command=view_selected).pack(side="left", padx=(0, 10))
    ttk.Button(row2, text="Save bank file (CSV)", style="Accent.TButton", command=save_bank_file).pack(side="left")


# ============================================================
# 8. CLIENT REPRESENTATIVE PAGES
# ============================================================
def client_dashboard():
    my_client = current_user["client"]
    page_title("Dashboard", client_name(my_client) + "  ·  bonuses and payroll for your company")

    pending = 0
    approved = 0
    for employee in employees_of(my_client):
        result = data["payroll"].get(employee["id"])
        if result is not None and result["status"] == "Pending":
            pending = pending + 1
        if result is not None and result["status"] == "Approved":
            approved = approved + 1

    cards = tk.Frame(content, bg=PAPER)
    cards.pack(fill="x", pady=(0, 20))
    stat_card(cards, "Your employees", str(len(employees_of(my_client))), 0)
    stat_card(cards, "Bonuses waiting for you", str(pending), 1)
    stat_card(cards, "Bonuses approved", str(approved), 2)

    if pending > 0:
        notice("Action required:  " + str(pending) + " bonus(es) are waiting for your approval before the payroll runs.\n"
               "Open  Bonus Approvals  in the sidebar.")
    elif len(data["payroll"]) == 0:
        notice("Payroll for " + data["month"] + " has not been calculated yet. You can review your bonus rules meanwhile.")
    else:
        notice("All bonuses are reviewed. Thank you!", colour="#E3F2EA")


def rules_page():
    my_client = current_user["client"]
    page_title("Bonus Rules", "Decide how your employees earn bonuses from project results")

    table = make_table(content, ["Rule name", "Condition", "Bonus amount"], [240, 300, 140], height=5)
    for i in range(len(data["rules"])):
        rule = data["rules"][i]
        if rule["client"] == my_client:
            table.insert("", "end", iid=str(i), values=(rule["name"], rule["condition"], payroll.money(rule["amount"])))

    def delete_rule():
        selected = table.selection()
        if not selected:
            messagebox.showinfo("Select a rule", "Click a rule in the table first.")
            return
        if messagebox.askyesno("Delete rule", "Delete this rule?"):
            data["rules"].pop(int(selected[0]))
            save()
            go_to("Bonus Rules")

    def test_rules():
        if len(data["attendance"]) == 0:
            messagebox.showinfo("No data yet", "Your project data has not been imported yet, so rules can't be tested.")
            return
        lines = []
        for employee in employees_of(my_client):
            record = data["attendance"].get(employee["id"], payroll.NO_DATA)
            bonus, reasons = payroll.calculate_bonus(my_client, record, data["rules"])
            lines.append(employee["name"] + ":  " + payroll.money(bonus) +
                         "   (on time: " + record["project_on_time"] + ", rating: " + str(record["rating"]) + ")")
        messagebox.showinfo("Test results", "Bonus each employee would get:\n\n" + "\n".join(lines))

    row = button_row(content)
    ttk.Button(row, text="Test rules on my employees", style="Accent.TButton", command=test_rules).pack(side="left", padx=(0, 10))
    ttk.Button(row, text="Delete selected rule", style="Light.TButton", command=delete_rule).pack(side="left")

    box = form_box("Add a new bonus rule")
    name_entry = ttk.Entry(box, width=30)
    condition_box = ttk.Combobox(box, values=payroll.CONDITIONS, state="readonly", width=30)
    amount_entry = ttk.Entry(box, width=14)
    form_field(box, "Rule name", 1, name_entry)
    form_field(box, "Condition", 1, condition_box, column=2)
    form_field(box, "Bonus amount (₹)", 2, amount_entry)

    def add_rule():
        name = name_entry.get().strip()
        condition = condition_box.get()
        amount_text = amount_entry.get().strip()
        if name == "" or condition == "" or amount_text == "":
            messagebox.showerror("Missing details", "Please fill in the rule name, condition and amount.")
            return
        if not amount_text.isdigit() or int(amount_text) <= 0:
            messagebox.showerror("Wrong amount", "The bonus amount must be a whole number above 0.")
            return
        data["rules"].append({"client": my_client, "name": name, "condition": condition, "amount": int(amount_text)})
        save()
        message = "Rule saved."
        if len(data["payroll"]) > 0:
            message = message + "\nIt will apply the next time payroll is calculated."
        messagebox.showinfo("Saved", message)
        go_to("Bonus Rules")

    ttk.Button(box, text="Save rule", style="Primary.TButton", command=add_rule).grid(row=2, column=3, sticky="w", pady=(6, 14))


def approvals_page():
    my_client = current_user["client"]
    page_title("Bonus Approvals", "Review each bonus before payment. You can select several rows at once.")

    if len(data["payroll"]) == 0:
        notice("Payroll has not been calculated yet, so there are no bonuses to review.")
        return
    locked = len(data["payslips"]) > 0
    if locked:
        notice("Payroll has already run, so approvals are now locked.")

    table = make_table(content, ["ID", "Employee", "Bonus", "Status", "Warning"], [70, 190, 110, 150, 260],
                       height=7, multi_select=True)
    for employee in employees_of(my_client):
        result = data["payroll"].get(employee["id"])
        if result is None:
            continue
        warning = ""
        if result["status"] == "No project data":
            warning = "⚠ Project data missing - approval blocked"
        elif payroll.is_unusual(result["bonus"], employee["basic"]):
            warning = "⚠ Unusually high bonus"
        table.insert("", "end", iid=employee["id"], values=(
            employee["id"], employee["name"], payroll.money(result["bonus"]), result["status"], warning))

    def selected_ids():
        ids = list(table.selection())
        if len(ids) == 0:
            messagebox.showinfo("Select bonuses", "Click one or more rows first (hold Cmd to select several).")
        return ids

    def show_details():
        ids = selected_ids()
        if len(ids) == 0:
            return
        employee = get_employee(ids[0])
        result = data["payroll"][ids[0]]
        record = data["attendance"].get(ids[0], payroll.NO_DATA)
        rules_text = "\n".join(result["reasons"]) if result["reasons"] else "No rules met"
        messagebox.showinfo("How the bonus was calculated",
                            employee["name"] + "\n\nProject finished on time: " + record["project_on_time"] +
                            "\nPerformance rating: " + str(record["rating"]) +
                            "\nExtra hours: " + str(record["extra_hours"]) +
                            "\n\nRules met:\n" + rules_text +
                            "\n\nTotal bonus: " + payroll.money(result["bonus"]))

    def change_status(new_status):
        if locked:
            messagebox.showerror("Locked", "Payroll has already run, so bonuses can't be changed now.")
            return
        ids = selected_ids()
        if len(ids) == 0:
            return

        to_change = []
        total = 0
        for emp_id in ids:
            status = data["payroll"][emp_id]["status"]
            if new_status == "Pending" and (status == "Approved" or status == "Rejected"):
                to_change.append(emp_id)
            elif new_status != "Pending" and status == "Pending":
                to_change.append(emp_id)
                total = total + data["payroll"][emp_id]["bonus"]
        if len(to_change) == 0:
            messagebox.showinfo("Nothing to change", "None of the selected bonuses can be changed this way.")
            return

        if new_status == "Approved":
            for emp_id in to_change:
                employee = get_employee(emp_id)
                if payroll.is_unusual(data["payroll"][emp_id]["bonus"], employee["basic"]):
                    ok = messagebox.askyesno("Unusual bonus", employee["name"] + "'s bonus of " +
                                             payroll.money(data["payroll"][emp_id]["bonus"]) +
                                             " is more than 30% of the basic salary.\n\nApprove it anyway?", icon="warning")
                    if not ok:
                        return
            if not messagebox.askyesno("Confirm approval", "Approve " + str(len(to_change)) +
                                       " bonus(es), total " + payroll.money(total) + "?"):
                return

        for emp_id in to_change:
            data["payroll"][emp_id]["status"] = new_status
        save()
        if new_status == "Approved":
            messagebox.showinfo("Approved", str(len(to_change)) + " bonus(es) approved.")
        go_to("Bonus Approvals")

    row = button_row(content)
    ttk.Button(row, text="View bonus details", style="Light.TButton", command=show_details).pack(side="left", padx=(0, 10))
    ttk.Button(row, text="Approve selected", style="Primary.TButton",
               command=lambda: change_status("Approved")).pack(side="left", padx=(0, 10))
    ttk.Button(row, text="Reject selected", style="Accent.TButton",
               command=lambda: change_status("Rejected")).pack(side="left", padx=(0, 10))
    ttk.Button(row, text="Undo (back to Pending)", style="Light.TButton",
               command=lambda: change_status("Pending")).pack(side="left")


def reports_page():
    my_client = current_user["client"]
    page_title("Reports", "Payroll and bonus report for " + client_name(my_client) + " · " + data["month"])

    if len(data["payslips"]) > 0:
        source, note = data["payslips"], "Final figures (payslips generated)."
    elif len(data["payroll"]) > 0:
        source, note = {}, "Estimated figures (payroll calculated, payslips not generated yet)."
        for emp_id in data["payroll"]:
            source[emp_id] = data["payroll"][emp_id]["pay"]
    else:
        notice("No payroll data for " + data["month"] + " yet.")
        return

    tk.Label(content, text=note, font=(FONT, 11), fg=GREY, bg=PAPER).pack(anchor="w", pady=(0, 8))
    table = make_table(content, ["ID", "Employee", "Gross", "Bonus", "Deductions", "Net pay"],
                       [70, 190, 120, 110, 120, 120], height=6)
    rows = []
    total_net = 0
    total_bonus = 0
    for employee in employees_of(my_client):
        slip = source.get(employee["id"])
        if slip is None:
            continue
        total_net = total_net + slip["net"]
        total_bonus = total_bonus + slip["bonus"]
        values = (employee["id"], employee["name"], payroll.money(slip["gross"]), payroll.money(slip["bonus"]),
                  payroll.money(slip["pf"] + slip["tax"]), payroll.money(slip["net"]))
        table.insert("", "end", values=values)
        rows.append([employee["id"], employee["name"], slip["gross"], slip["bonus"], slip["pf"] + slip["tax"], slip["net"]])

    tk.Label(content, text="Total net pay:  " + payroll.money(total_net) + "     Total bonuses:  " + payroll.money(total_bonus),
             font=(FONT, 14, "bold"), fg=BLUE_DARK, bg=PAPER).pack(anchor="w", pady=(2, 10))

    def download():
        path = filedialog.asksaveasfilename(title="Save report", defaultextension=".csv",
                                            initialfile="report_" + my_client + "_" + data["month"].replace(" ", "_") + ".csv",
                                            filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["employee_id", "name", "gross", "bonus", "deductions", "net_pay"])
            for row in rows:
                writer.writerow(row)
        messagebox.showinfo("Saved", "Report saved.")

    row = button_row(content)
    ttk.Button(row, text="Download report (CSV)", style="Accent.TButton", command=download).pack(side="left")


# ============================================================
# 9. EMPLOYEE PORTAL PAGES
# ============================================================
def build_payslip(parent, employee, slip):
    """Draws a payslip: header, earnings, deductions and net salary."""
    sheet = tk.Frame(parent, bg="white", highlightbackground=BLUE_LIGHT, highlightthickness=2)
    sheet.pack(fill="x", anchor="w")

    top = tk.Frame(sheet, bg=BLUE_DARK)
    top.pack(fill="x")
    tk.Label(top, text="PAYSLIP  ·  " + data["month"], font=(FONT, 15, "bold"), fg="white", bg=BLUE_DARK).pack(side="left", padx=18, pady=10)
    tk.Label(top, text=client_name(employee["client"]), font=(FONT, 12), fg=YELLOW_LIGHT, bg=BLUE_DARK).pack(side="right", padx=18)
    tk.Frame(sheet, bg=YELLOW, height=3).pack(fill="x")

    tk.Label(sheet, text=employee["name"] + "   (" + employee["id"] + ")   ·   Bank: " + employee["bank"],
             font=(FONT, 12), fg=INK, bg="white").pack(anchor="w", padx=18, pady=(10, 6))

    lines = tk.Frame(sheet, bg="white")
    lines.pack(fill="x", padx=18, pady=(0, 6))
    rows = [
        ("Basic salary", payroll.money(slip["basic"])),
        ("Leave deduction (" + str(slip["unpaid_leave"]) + " unpaid days)", "- " + payroll.money(slip["leave_deduction"])),
        ("Extra hours (" + str(slip["extra_hours"]) + " h × ₹300)", payroll.money(slip["extra_pay"])),
        ("Bonus", payroll.money(slip["bonus"])),
        ("Gross salary", payroll.money(slip["gross"])),
        ("Provident Fund (12% of basic)", "- " + payroll.money(slip["pf"])),
        ("Income tax, TDS (5% of basic)", "- " + payroll.money(slip["tax"])),
    ]
    for i in range(len(rows)):
        label, value = rows[i]
        bold = "bold" if label == "Gross salary" else "normal"
        tk.Label(lines, text=label, font=(FONT, 12, bold), fg=INK, bg="white").grid(row=i, column=0, sticky="w", pady=3)
        tk.Label(lines, text=value, font=(FONT, 12, bold), fg=INK, bg="white").grid(row=i, column=1, sticky="e", padx=(40, 0), pady=3)

    net_box = tk.Frame(sheet, bg=YELLOW_LIGHT)
    net_box.pack(fill="x", padx=18, pady=(6, 14))
    tk.Label(net_box, text="NET SALARY", font=(FONT, 13, "bold"), fg=INK, bg=YELLOW_LIGHT).pack(side="left", padx=12, pady=10)
    tk.Label(net_box, text=payroll.money(slip["net"]), font=(FONT, 18, "bold"), fg=BLUE_DARK, bg=YELLOW_LIGHT).pack(side="right", padx=12)

    if slip.get("bonus_reasons"):
        tk.Label(sheet, text="Bonus rules met: " + ", ".join(slip["bonus_reasons"]), font=(FONT, 10),
                 fg=GREY, bg="white").pack(anchor="w", padx=18, pady=(0, 12))

    def download():
        path = filedialog.asksaveasfilename(title="Save payslip", defaultextension=".txt",
                                            initialfile="payslip_" + employee["id"] + "_" + data["month"].replace(" ", "_") + ".txt",
                                            filetypes=[("Text files", "*.txt")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as file:
            file.write(payroll.make_payslip_text(employee, client_name(employee["client"]), data["month"], slip))
        messagebox.showinfo("Downloaded", "Payslip saved.")

    ttk.Button(parent, text="Download payslip", style="Primary.TButton", command=download).pack(anchor="w", pady=(12, 0))


def open_payslip_window(employee):
    """Shows a payslip in a separate small window (used by the payroll officer)."""
    popup = tk.Toplevel(window)
    popup.title("Payslip - " + employee["name"])
    popup.configure(bg=PAPER, padx=20, pady=20)
    build_payslip(popup, employee, data["payslips"][employee["id"]])


def my_payslip_page():
    employee = get_employee(current_user["username"])
    page_title("My Payslip", "Your salary for " + data["month"])
    slip = data["payslips"].get(employee["id"])
    if slip is None:
        notice("Your payslip for " + data["month"] + " is not ready yet.\nIt will appear here after the payroll runs.")
        return
    build_payslip(content, employee, slip)


def leaves_page():
    employee = get_employee(current_user["username"])
    page_title("Breaks & Leaves", "Check your leave balance and apply for leave")

    cards = tk.Frame(content, bg=PAPER)
    cards.pack(fill="x", pady=(0, 16))
    taken = 0
    for leave in data["leaves"]:
        if leave["emp_id"] == employee["id"]:
            taken = taken + leave["days"]
    stat_card(cards, "Leave days remaining", str(employee["leave_balance"]), 0)
    stat_card(cards, "Leave days requested", str(taken), 1)

    table = make_table(content, ["Start date", "Days", "Type", "Status"], [150, 80, 160, 160], height=3)
    for leave in data["leaves"]:
        if leave["emp_id"] == employee["id"]:
            table.insert("", "end", values=(leave["start"], leave["days"], leave["type"], leave["status"]))

    box = form_box("Apply for leave")
    start_entry = ttk.Entry(box, width=16)
    start_entry.insert(0, "2027-03-15")
    days_entry = ttk.Entry(box, width=8)
    type_box = ttk.Combobox(box, values=["Casual leave", "Sick leave", "Personal leave"], state="readonly", width=18)
    type_box.current(0)
    form_field(box, "Start date", 1, start_entry)
    form_field(box, "Number of days", 1, days_entry, column=2)
    form_field(box, "Leave type", 2, type_box)

    def apply_leave():
        days_text = days_entry.get().strip()
        if not days_text.isdigit() or int(days_text) <= 0:
            messagebox.showerror("Wrong number", "Please enter the number of days as a whole number.")
            return
        days = int(days_text)
        if days > employee["leave_balance"]:
            messagebox.showerror("Not enough leave balance",
                                 "You asked for " + str(days) + " days, but only " + str(employee["leave_balance"]) +
                                 " days are left.\nPlease edit your request.")
            return
        employee["leave_balance"] = employee["leave_balance"] - days
        data["leaves"].append({"emp_id": employee["id"], "start": start_entry.get().strip(),
                               "days": days, "type": type_box.get(), "status": "Submitted to HR"})
        save()
        messagebox.showinfo("Leave request submitted", "Leave request submitted.\n" +
                            str(employee["leave_balance"]) + " leave days remaining.")
        go_to("Breaks & Leaves")

    ttk.Button(box, text="Submit request", style="Primary.TButton", command=apply_leave).grid(row=2, column=3, sticky="w", pady=(6, 14))


# ============================================================
# 10. START THE APP
# ============================================================
show_login()
window.mainloop()
