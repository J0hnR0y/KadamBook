# KadamBook

**Track your debts with ease.**

KadamBook is a simple, responsive full-stack debt management application that helps users track borrowed and lent money, record partial repayments, and manage outstanding balances.

## Features

- Add, edit, and delete debts
- Track borrowed and lent money
- Record partial repayments
- Automatic remaining balance calculation
- Pending, overdue, and settled debt statuses
- Total payable and receivable dashboard
- Filter debts by type
- Optional due dates and notes
- Responsive, mobile-friendly interface
- Overpayment prevention

## Tech Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python, FastAPI
- Database: SQLite
- Data Validation: Pydantic

## Run Locally

Clone the repository and navigate to the project directory.

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
python -m uvicorn backend.main:app --reload
```

Open the application:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## What I Learned

- REST API development
- SQLite database relationships
- SQL JOIN, SUM, and GROUP BY
- Financial data validation
- Partial repayment management
- Frontend and backend integration
- JavaScript DOM manipulation
- Responsive web design

## Privacy Note

This project is built for learning and demonstration purposes. Authentication is not implemented, so public deployments should only be used with sample data.