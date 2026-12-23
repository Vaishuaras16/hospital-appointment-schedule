# Hospital Appointment Scheduler

A simple, local appointment management application built with Python, Streamlit, and SQLite. The dashboard helps clinic staff review appointment activity, add bookings, find records, and manage appointment statuses.

## Problem Statement

Managing hospital appointments manually can make it difficult to keep patient records organized and to quickly understand the clinic's schedule. This project provides a small web-based application for storing and reviewing appointment information in one place.

## Objectives

- Create and store appointment records in a SQLite database.
- Provide a clear dashboard of appointment totals and department activity.
- Make it easy to search, filter, and review appointments.
- Allow users to update appointment statuses or delete records.

## Technology Stack

- **Python** — application logic
- **Streamlit** — web interface and dashboard
- **SQLite** — local database storage
- **Pandas** — displaying and charting appointment data

SQLite is included with Python; it does not need to be installed separately.

## Features

- Add appointments with a patient name, department, date, and status.
- View appointment records in a table.
- See the total number of appointments and the busiest department.
- Review counts for Booked, Completed, and Cancelled appointments.
- View department-wise and status-wise charts.
- See appointments scheduled for today and the next seven days.
- Search appointments and filter by department or status.
- Update an appointment's status.
- Delete an appointment after confirming the action.

## Database

The application uses `clinic.db`, a SQLite database file created automatically beside `database.py` when the app starts. It stores records in the `appointments` table:

| Column | Type | Description |
| --- | --- | --- |
| `appointment_id` | INTEGER PRIMARY KEY AUTOINCREMENT | Unique ID for each appointment |
| `patient_name` | TEXT NOT NULL | Patient's name |
| `department` | TEXT NOT NULL | Hospital department |
| `appointment_date` | TEXT NOT NULL | Appointment date in ISO format (`YYYY-MM-DD`) |
| `status` | TEXT NOT NULL | Appointment status |

## Project Files

```text
hospital_appointment_scheduler/
├── app.py          # Streamlit user interface
├── database.py     # SQLite database operations
├── clinic.db       # Created automatically when the app starts
└── README.md
```

## Installation

Install Python 3 and Visual Studio Code. Open the project folder in VS Code, then open its integrated terminal (**Terminal → New Terminal**).

### Create a virtual environment

In the VS Code PowerShell terminal, run:

```powershell
py -m venv .venv
```

### Install dependencies

You can install the packages using the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install streamlit pandas
```

This method does not require activating the environment, which can be useful if PowerShell blocks activation scripts.

### Select the environment in VS Code

1. Open the Command Palette with **Ctrl+Shift+P**.
2. Select **Python: Select Interpreter**.
3. Choose the interpreter located at `.venv\Scripts\python.exe`.

## Run the Project in VS Code

Make sure the terminal is in the project folder, then run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run .\app.py
```

Streamlit prints a local URL, usually `http://localhost:8501`. Open it in your browser to use the scheduler. Keep the terminal open while the app is running; press **Ctrl+C** in that terminal to stop it.

## Conclusion

The Hospital Appointment Scheduler demonstrates how Python, Streamlit, and SQLite can be combined to create a straightforward appointment management system. It is suitable as a college project and as a starting point for adding features such as user authentication, appointment reminders, and more detailed reporting.

> **Note:** This project is intended for learning and demonstration. Do not use it to store real patient information without adding appropriate privacy, security, access-control, and backup measures.