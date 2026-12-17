# Payload: Payroll Management System

**Every payment, delivered accurately and on time.**

Payload is a working desktop prototype of a payroll system run by a **third-party payroll service provider** for many client companies. It imports each client's project and attendance data, calculates salary, bonus and tax, lets the client approve bonuses, and then creates payslips and a bank transfer file.

The name comes from aviation: an aircraft's *payload* is everything it safely carries to its destination. Payload carries every employee's pay to their bank account.

> This prototype is based on our team project for **CS 100: Introduction to the Profession** at **Illinois Institute of Technology** (Mumbai campus), designed together with my teammate **Cheickna Traore** across 14 project deliverables (requirements, interfaces, SDLC, design, verification and validation).

---

## Screenshots

| Login | Run Payroll |
|---|---|
| ![Login](screenshot-login.png) | ![Run Payroll](screenshot-run-payroll.png) |

| Bonus Approvals | Employee Payslip |
|---|---|
| ![Bonus Approvals](screenshot-approvals.png) | ![Payslip](screenshot-payslip.png) |

---

## Features

**Login and security**
- Login with user ID and password for every user
- One-time password (OTP) for staff roles (simulated for the demo)
- Account locks after 5 wrong password attempts
- Role-based access: each role sees only its own screens
- Client data separation: a client only sees its own company's employees

**Payroll Officer**
- Add employees and update salaries (missing bank details are blocked)
- Import client data from a CSV file, with row-by-row checks and an error log
- Calculate salary, bonus, Provident Fund and tax for every employee
- Generate payslips and a bank transfer file (CSV) whose total matches the sum of all net pay
- Dashboard showing the 4 steps of the monthly payroll cycle

**Client Representative**
- Create, test and delete bonus rules (e.g. "Project finished on time → ₹5,000")
- Approve or reject bonuses (one at a time or several together)
- Warning for unusually high bonuses and for missing project data
- Undo a decision until the payroll runs
- Payroll and bonus report for their company, downloadable as CSV

**Employee**
- View the payslip with a full salary breakdown, and download it
- Check leave balance and apply for leave (requests above the balance are blocked)

---

## How the salary is calculated

| Item | Rule (simplified for this prototype) |
|---|---|
| Leave deduction | Basic salary ÷ 30 × unpaid leave days |
| Extra hours pay | Extra hours × ₹300 |
| Bonus | Sum of the client's bonus rules the employee meets (paid only if the client approves) |
| Gross salary | Basic − leave deduction + extra hours pay + bonus |
| Provident Fund | 12% of basic salary |
| Income tax (TDS) | 5% of basic salary |
| **Net salary** | **Gross − Provident Fund − tax** |

Example: basic ₹40,000 + bonus ₹5,000 − PF ₹4,800 − tax ₹2,000 = **₹38,200** net.

> The tax rule is simplified for learning purposes. It is not real Indian income tax law.

---

## How to run it (macOS)

1. Install Python 3 from [python.org/downloads](https://www.python.org/downloads/). It includes Tkinter, so nothing else is needed.
2. Download this repository (**Code → Download ZIP**) and unzip it. You get a folder called `payload-main`.
3. Open **Terminal**, go into the folder and run the app:

```bash
cd ~/Downloads/payload-main
python3 app.py
```

On Windows, use `python app.py` instead.

### Demo accounts

| Role | User ID | Password |
|---|---|---|
| Payroll Officer | `officer` | `officer123` |
| Client (Apex Motors) | `apex_hr` | `apex123` |
| Client (Skyline Aviation) | `skyline_hr` | `skyline123` |
| Employee | `E101` | `emp123` |

Staff accounts show a demo OTP in a pop-up. Click **Load sample data** on the login screen to reset everything.

### Demo flow

1. Log in as **officer** → *Import Client Data* → choose `client_data_march.csv`
2. *Run Payroll* → **Calculate payroll**
3. Log out, then log in as **skyline_hr** and **apex_hr** → *Bonus Approvals* → approve the bonuses
4. Log in as **officer** → *Payslips & Bank File* → **Generate payslips** → view a payslip and save the bank file
5. Log in as **E101** → *My Payslip* (net salary ₹38,200) → *Breaks & Leaves*

To see the error checks, try importing `client_data_with_errors.csv`.

---

## Project structure

| File | What it does |
|---|---|
| `app.py` | All the screens (Tkinter graphical interface) |
| `payroll.py` | Salary, bonus and tax calculations, and CSV checks |
| `storage.py` | Saves and loads data (JSON file), plus the sample data |
| `client_data_march.csv` | Sample client data for the demo |
| `client_data_with_errors.csv` | Sample file with mistakes, to show the error checks |
| `index.html`, `style.css`, `screenshot-*.png` | Project showcase website (GitHub Pages) |

**Live website:** https://workwithankurraghukulkarni-crypto.github.io/payload/

## Built with

- **Python 3**: no extra libraries needed
- **Tkinter**: the graphical interface
- **CSV and JSON**: data import, bank file and saving data

## Credits

- **Ankur Kulkarni**: prototype development
- **Cheickna Traore**: teammate on the CS 100 project design (Deliverables 1–14)
- Course: CS 100 Introduction to the Profession, Illinois Institute of Technology, Fall 2026

All names, companies and bank details in the sample data are fictional.
