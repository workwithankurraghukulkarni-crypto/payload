# payroll.py
# All the payroll rules and calculations live here.
# There are no screens in this file, only plain functions,
# so the maths is easy to read and test.

import csv

# ---------- Payroll settings (simplified rules for this prototype) ----------
PF_RATE = 0.12              # Provident Fund: 12% of basic salary
TAX_RATE = 0.05             # Income tax (TDS), simplified: 5% of basic salary
EXTRA_HOUR_RATE = 300       # Pay for each extra hour worked (in rupees)
DAYS_IN_MONTH = 30          # Used to work out one day's pay
UNUSUAL_BONUS_PERCENT = 30  # A bonus above 30% of basic salary gets a warning

# The conditions a client can choose when making a bonus rule.
CONDITIONS = [
    "Project finished on time",
    "Performance rating 4 or above",
    "Extra hours 10 or more",
]

# Used when an employee has no imported data: no leave, no extra hours, no bonus.
NO_DATA = {"unpaid_leave": 0, "extra_hours": 0, "project_on_time": "no", "rating": 0}


def money(amount):
    """Turns a number into rupees text, e.g. 38200 -> '₹38,200'."""
    return "₹" + format(round(amount), ",")


def rule_is_met(condition, record):
    """Checks if one employee's record meets one bonus condition."""
    if condition == "Project finished on time":
        return record["project_on_time"] == "yes"
    if condition == "Performance rating 4 or above":
        return record["rating"] >= 4
    if condition == "Extra hours 10 or more":
        return record["extra_hours"] >= 10
    return False


def calculate_bonus(client_id, record, rules):
    """Adds up every bonus rule of this client that the employee meets.
    Returns the total bonus and a list of the rules that were met."""
    total = 0
    reasons = []
    for rule in rules:
        if rule["client"] == client_id and rule_is_met(rule["condition"], record):
            total = total + rule["amount"]
            reasons.append(rule["name"] + " (" + money(rule["amount"]) + ")")
    return total, reasons


def calculate_pay(basic, record, bonus):
    """Works out the full salary for one employee (Deliverable 9, Requirement 9)."""
    leave_deduction = round(basic / DAYS_IN_MONTH * record["unpaid_leave"])
    extra_pay = record["extra_hours"] * EXTRA_HOUR_RATE
    gross = basic - leave_deduction + extra_pay + bonus

    pf = round(basic * PF_RATE)
    tax = round(basic * TAX_RATE)
    net = gross - pf - tax

    return {
        "basic": basic,
        "unpaid_leave": record["unpaid_leave"],
        "leave_deduction": leave_deduction,
        "extra_hours": record["extra_hours"],
        "extra_pay": extra_pay,
        "bonus": bonus,
        "gross": gross,
        "pf": pf,
        "tax": tax,
        "net": net,
    }


def is_unusual(bonus, basic):
    """True if the bonus is more than 30% of the basic salary."""
    return bonus > basic * UNUSUAL_BONUS_PERCENT / 100


def read_attendance_file(file_path, employees):
    """Reads a client's CSV data file and checks every row (Requirement 8).
    Returns (records, errors). If errors is not empty, the import must stop."""
    known_ids = []
    for employee in employees:
        known_ids.append(employee["id"])

    records = {}
    errors = []

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        row_number = 1  # row 1 is the header
        for row in reader:
            row_number = row_number + 1
            emp_id = (row.get("employee_id") or "").strip()

            if emp_id == "":
                errors.append("Row " + str(row_number) + ": employee ID is missing")
                continue
            if emp_id not in known_ids:
                errors.append("Row " + str(row_number) + ": unknown employee ID " + emp_id)
                continue

            try:
                unpaid_leave = int(row["unpaid_leave_days"])
                extra_hours = int(row["extra_hours"])
                rating = int(row["rating"])
            except (KeyError, TypeError, ValueError):
                errors.append("Row " + str(row_number) + ": a number is missing or not valid")
                continue

            on_time = (row.get("project_on_time") or "").strip().lower()
            if on_time != "yes" and on_time != "no":
                errors.append("Row " + str(row_number) + ": project_on_time must be yes or no")
                continue

            records[emp_id] = {
                "unpaid_leave": unpaid_leave,
                "extra_hours": extra_hours,
                "project_on_time": on_time,
                "rating": rating,
            }

    return records, errors


def make_payslip_text(employee, company, month, slip):
    """Builds the payslip as plain text, used for the download."""
    lines = [
        "PAYLOAD - PAYSLIP",
        "Month: " + month,
        "",
        "Employee:  " + employee["name"] + " (" + employee["id"] + ")",
        "Company:   " + company,
        "Bank:      " + employee["bank"],
        "",
        "EARNINGS",
        "  Basic salary            " + money(slip["basic"]),
        "  Leave deduction (" + str(slip["unpaid_leave"]) + " days)  -" + money(slip["leave_deduction"]),
        "  Extra hours (" + str(slip["extra_hours"]) + " h)       " + money(slip["extra_pay"]),
        "  Bonus                   " + money(slip["bonus"]),
        "  Gross salary            " + money(slip["gross"]),
        "",
        "DEDUCTIONS",
        "  Provident Fund (12%)    -" + money(slip["pf"]),
        "  Income tax (TDS 5%)     -" + money(slip["tax"]),
        "",
        "NET SALARY                " + money(slip["net"]),
    ]
    if slip.get("bonus_reasons"):
        lines.append("")
        lines.append("Bonus rules met: " + ", ".join(slip["bonus_reasons"]))
    return "\n".join(lines)
