from fastapi import FastAPI, HTTPException
from backend.database import create_tables, get_connection
from backend.models import Debt, DebtUpdate, Repayment
from datetime import date
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

app = FastAPI()

create_tables()


BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)

@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")

    
@app.post("/debts")
def add_debt(debt: Debt):

    conn = get_connection()

    amount_paise = int(debt.amount * 100)

    debt_date = debt.debt_date.isoformat()

    due_date = debt.due_date.isoformat() if debt.due_date else None

    conn.execute(
        """
        INSERT INTO debts
        (person_name, debt_type, amount, debt_date, due_date, note)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            debt.person_name,
            debt.debt_type,
            amount_paise,
            debt_date,
            due_date,
            debt.note
        )
    )

    conn.commit()
    conn.close()

    return {"message": "Debt added successfully"}


@app.get("/debts")
@app.get("/debts")
def get_debts():

    conn = get_connection()

    kadams = conn.execute(
        """
        SELECT debts.*,
               COALESCE(SUM(repayments.amount), 0) AS total_repaid
        FROM debts
        LEFT JOIN repayments
        ON debts.id = repayments.debt_id
        GROUP BY debts.id
        """
    ).fetchall()

    conn.close()

    details = []
    today = date.today()

    for kadam in kadams:

        debt = dict(kadam)

        debt["remaining_balance"] = debt["amount"] - debt["total_repaid"]

        if debt["remaining_balance"] == 0:
            debt["status"] = "settled"

        elif debt["due_date"] and date.fromisoformat(debt["due_date"]) < today:
            debt["status"] = "overdue"

        else:
            debt["status"] = "pending"

        debt["amount"] = debt["amount"] / 100
        debt["total_repaid"] = debt["total_repaid"] / 100
        debt["remaining_balance"] = debt["remaining_balance"] / 100

        details.append(debt)

    return details
            
    
@app.patch("/debts/{debt_id}")
def update_debt(debt_id: int, debt: DebtUpdate):

    conn = get_connection()
    conn.execute("BEGIN IMMEDIATE")

    existing = conn.execute(
        "SELECT * FROM debts WHERE id = ?",
        (debt_id,)
    ).fetchone()

    if existing is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Debt not found"
        )

    changes = debt.model_dump(exclude_unset=True)

    for key in ["person_name", "debt_type", "amount", "debt_date"]:
        if key in changes and changes[key] is None:
            conn.close()
            raise HTTPException(
                status_code=422,
                detail=f"{key} cannot be null"
            )

    if "amount" in changes:

        changes["amount"] = int(changes["amount"] * 100)

        total_repaid = conn.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM repayments
            WHERE debt_id = ?
            """,
            (debt_id,)
        ).fetchone()[0]

        if changes["amount"] < total_repaid:
            conn.close()
            raise HTTPException(
            status_code=400,
            detail="Debt amount cannot be less than total repaid"
          )

    for key in ["debt_date", "due_date"]:
        if key in changes and changes[key] is not None:
            changes[key] = changes[key].isoformat()

    updated = dict(existing)
    updated.update(changes)

    conn.execute(
        """
        UPDATE debts
        SET person_name = ?, debt_type = ?, amount = ?,
            debt_date = ?, due_date = ?, note = ?
        WHERE id = ?
        """,
        (
            updated["person_name"],
            updated["debt_type"],
            updated["amount"],
            updated["debt_date"],
            updated["due_date"],
            updated["note"],
            debt_id
        )
    )

    conn.commit()
    conn.close()

    return {"message": "Debt updated successfully"}
    
    
@app.delete("/debts/{debt_id}")
def delete_debt(debt_id: int):
    
    conn = get_connection()
    
    cursor = conn.execute(
        "DELETE FROM debts WHERE id = ?",
        (debt_id,)
    )
    
    conn.commit()
    conn.close()
    
    if cursor.rowcount == 0:
        raise HTTPException(
        status_code=404,
        detail="Debt not found"
    )
    
    return {"message": "Debt deleted successfully"}


@app.post("/debts/{debt_id}/repayments")
def add_repayment(debt_id: int, repayment: Repayment):

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        debt = conn.execute(
            "SELECT * FROM debts WHERE id = ?",
            (debt_id,)
        ).fetchone()

        if debt is None:
            raise HTTPException(
                status_code=404,
                detail="Debt not found"
            )

        total_repaid = conn.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM repayments
            WHERE debt_id = ?
            """,
            (debt_id,)
        ).fetchone()[0]

        remaining = debt["amount"] - total_repaid

        amount_paise = int(repayment.amount * 100)

        if amount_paise > remaining:
            raise HTTPException(
                status_code=400,
                detail="Repayment exceeds remaining balance"
            )

        conn.execute(
            """
            INSERT INTO repayments
            (debt_id, amount, payment_date)
            VALUES (?, ?, ?)
            """,
            (
                debt_id,
                amount_paise,
                repayment.payment_date.isoformat()
            )
        )

        conn.commit()

        return {
            "message": "Repayment added successfully",
            "remaining_balance": (remaining - amount_paise) / 100
        }

    finally:
        conn.close()
        
@app.get("/debts/{debt_id}/repayments")
def get_repayments(debt_id: int):

    conn = get_connection()

    debt = conn.execute(
        "SELECT * FROM debts WHERE id = ?",
        (debt_id,)
    ).fetchone()

    if debt is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Debt not found"
        )

    rows = conn.execute(
        """
        SELECT * FROM repayments
        WHERE debt_id = ?
        ORDER BY payment_date DESC, id DESC
        """,
        (debt_id,)
    ).fetchall()

    conn.close()

    details = []

    for row in rows:
        repayment = dict(row)
        repayment["amount"] = repayment["amount"] / 100
        details.append(repayment)

    return details

@app.get("/summary")
def get_summary():

    debts = get_debts()

    total_payable = 0
    total_receivable = 0

    for debt in debts:

        balance_paise = round(debt["remaining_balance"] * 100)

        if debt["debt_type"] == "borrowed":
            total_payable = total_payable + balance_paise
        else:
            total_receivable = total_receivable + balance_paise

    return {
        "total_payable": total_payable / 100,
        "total_receivable": total_receivable / 100
    }