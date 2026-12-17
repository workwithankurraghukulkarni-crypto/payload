# storage.py
# This file saves and loads all the app's data.
# The data is kept in one JSON file, so nothing is lost when the app closes.

import json
import os

# The data file sits in the same folder as this code file.
FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(FOLDER, "payload_data.json")


def sample_data():
    """Returns a fresh set of demo data (2 client companies, 6 employees)."""
    return {
        "month": "March 2027",

        # People who can log in. Staff roles need an OTP; employees don't.
        "users": [
            {"username": "officer", "password": "officer123", "name": "Asha Rao",
             "role": "Payroll Officer", "client": "", "failed": 0, "locked": False},
            {"username": "apex_hr", "password": "apex123", "name": "Vikram Patil",
             "role": "Client Representative", "client": "C01", "failed": 0, "locked": False},
            {"username": "skyline_hr", "password": "skyline123", "name": "Nisha Kapoor",
             "role": "Client Representative", "client": "C02", "failed": 0, "locked": False},
            {"username": "E101", "password": "emp123", "name": "Rahul Mehta",
             "role": "Employee", "client": "C01", "failed": 0, "locked": False},
            {"username": "E102", "password": "emp123", "name": "Priya Nair",
             "role": "Employee", "client": "C01", "failed": 0, "locked": False},
            {"username": "E103", "password": "emp123", "name": "Arjun Desai",
             "role": "Employee", "client": "C01", "failed": 0, "locked": False},
            {"username": "E201", "password": "emp123", "name": "Sneha Iyer",
             "role": "Employee", "client": "C02", "failed": 0, "locked": False},
            {"username": "E202", "password": "emp123", "name": "Karan Shah",
             "role": "Employee", "client": "C02", "failed": 0, "locked": False},
            {"username": "E203", "password": "emp123", "name": "Meera Joshi",
             "role": "Employee", "client": "C02", "failed": 0, "locked": False},
        ],

        # The client companies our payroll service works for.
        "clients": [
            {"id": "C01", "name": "Apex Motors"},
            {"id": "C02", "name": "Skyline Aviation"},
        ],

        # Employee records (Deliverable 9, Requirement 11).
        "employees": [
            {"id": "E101", "name": "Rahul Mehta", "client": "C01", "basic": 40000,
             "bank": "HDFC 50100234567", "leave_balance": 12},
            {"id": "E102", "name": "Priya Nair", "client": "C01", "basic": 52000,
             "bank": "ICICI 60200345678", "leave_balance": 12},
            {"id": "E103", "name": "Arjun Desai", "client": "C01", "basic": 35000,
             "bank": "SBI 30300456789", "leave_balance": 12},
            {"id": "E201", "name": "Sneha Iyer", "client": "C02", "basic": 60000,
             "bank": "Axis 91400567890", "leave_balance": 12},
            {"id": "E202", "name": "Karan Shah", "client": "C02", "basic": 45000,
             "bank": "HDFC 50100678901", "leave_balance": 12},
            {"id": "E203", "name": "Meera Joshi", "client": "C02", "basic": 38000,
             "bank": "Kotak 70500789012", "leave_balance": 12},
        ],

        # Bonus rules set by each client (Deliverable 9, Requirement 5).
        "rules": [
            {"client": "C01", "name": "On-time project bonus",
             "condition": "Project finished on time", "amount": 5000},
            {"client": "C02", "name": "On-time project bonus",
             "condition": "Project finished on time", "amount": 15000},
            {"client": "C02", "name": "Top performer bonus",
             "condition": "Performance rating 4 or above", "amount": 8000},
        ],

        "attendance": {},   # filled when client data is imported
        "payroll": {},      # filled when payroll is calculated
        "payslips": {},     # filled when payslips are generated
        "leaves": [],       # leave requests from employees
    }


def save_data(data):
    """Writes all the data into the JSON file."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_data():
    """Reads the data file. If it doesn't exist yet, starts with sample data."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    data = sample_data()
    save_data(data)
    return data
