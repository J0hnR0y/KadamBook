async function loadSummary() {

    try {

        const response = await fetch("/summary");

        if (!response.ok) {
            throw new Error("Failed to load summary");
        }

        const data = await response.json();

        document.getElementById("total-payable").textContent =
            formatMoney(data.total_payable);

        document.getElementById("total-receivable").textContent =
            formatMoney(data.total_receivable);

    } catch (error) {

        console.error("Error loading summary:", error);

    }
}

function formatMoney(amount) {

    return amount.toLocaleString("en-IN", {
        style: "currency",
        currency: "INR"
    });

}

loadSummary();
let currentFilter = "all";

async function loadDebts() {

    try {

        const response = await fetch("/debts");

        if (!response.ok) {
            throw new Error("Failed to load debts");
        }

        let debts = await response.json();

        if (currentFilter !== "all") {

            debts = debts.filter(debt =>
                debt.debt_type === currentFilter
            );

}
        const debtsList = document.getElementById("debts-list");

        debtsList.innerHTML = "";

        if (debts.length === 0) {
            debtsList.textContent = "No debts to display.";
            return;
        }

        debts.forEach(debt => {

            const card = document.createElement("div");

            card.className = "debt-card";

            const progress = (debt.total_repaid / debt.amount) * 100;

            card.innerHTML = `
    <div class="debt-header">
        <div>
            <h3 class="person-name"></h3>
            <p class="debt-type"></p>
        </div>

        <span class="status ${debt.status}">
            ${debt.status}
        </span>
    </div>

    <div class="debt-amounts">
        <div>
            <p>Original</p>
            <h4>${formatMoney(debt.amount)}</h4>
        </div>

        <div>
            <p>Repaid</p>
            <h4>${formatMoney(debt.total_repaid)}</h4>
        </div>

        <div>
            <p>Remaining</p>
            <h4>${formatMoney(debt.remaining_balance)}</h4>
        </div>
    </div>

    <div class="progress-bar">
        <div class="progress-fill"
             style="width: ${progress}%">
        </div>
    </div>

    <p class="due-date"></p>

   <div class="debt-actions">

        <button type="button" class="repayment-btn">
            + Record Payment
        </button>

        <button type="button" class="edit-btn">
            Edit Debt
        </button>

        <button type="button" class="delete-btn">
            Delete
        </button>

    </div>
`;

            card.querySelector(".person-name").textContent =
                debt.person_name;

            card.querySelector(".debt-type").textContent =
                debt.debt_type;

            card.querySelector(".due-date").textContent =
                "Due date: " + (debt.due_date || "Not set");

            card.querySelector(".edit-btn").addEventListener("click", () => {

                openEditModal(debt);

            });
            card.querySelector(".delete-btn").addEventListener("click", () => {

                 deleteDebt(debt.id);

            });
            const repaymentBtn = card.querySelector(".repayment-btn");

            repaymentBtn.disabled = debt.remaining_balance <= 0;

            repaymentBtn.addEventListener("click", () => {

                openRepaymentModal(debt);

            });

            debtsList.appendChild(card);

        });

    } catch (error) {

        console.error("Error loading debts:", error);

        document.getElementById("debts-list").textContent =
            "Unable to load debts.";

    }
}

loadDebts();

const filterButtons = document.querySelectorAll(".filter-btn");

filterButtons.forEach(button => {

    button.addEventListener("click", () => {

        currentFilter = button.dataset.filter;

        filterButtons.forEach(btn => {
            btn.classList.remove("active");
        });

        button.classList.add("active");

        loadDebts();

    });

});

const debtModal = document.getElementById("debt-modal");

const addDebtBtn = document.getElementById("add-debt-btn");

const closeModalBtn = document.getElementById("close-modal");

const cancelBtn = document.getElementById("cancel-btn");


addDebtBtn.addEventListener("click", () => {

    editingDebtId = null;

    debtForm.reset();

    document.getElementById("modal-title").textContent =
        "Add New Debt";

    debtForm.querySelector('button[type="submit"]').textContent =
        "Save Debt";

    debtModal.showModal();

});


closeModalBtn.addEventListener("click", () => {

    debtModal.close();

});


cancelBtn.addEventListener("click", () => {

    debtModal.close();

});

const debtForm = document.getElementById("debt-form");

debtForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const debt = {
        person_name: document.getElementById("person-name").value.trim(),

        debt_type: document.getElementById("debt-type").value,

        amount: Number(document.getElementById("amount").value),

        debt_date: document.getElementById("debt-date").value,

        due_date: document.getElementById("due-date").value || null,

        note: document.getElementById("note").value.trim() || null
    };

    if (!debt.person_name) {
        alert("Please enter a person name.");
        return;
    }

    const isEditing = editingDebtId !== null;

    const url = isEditing
        ? `/debts/${editingDebtId}`
        : "/debts";

    const method = isEditing ? "PATCH" : "POST";

    const saveButton = debtForm.querySelector('button[type="submit"]');

    saveButton.disabled = true;
    saveButton.textContent = isEditing ? "Updating..." : "Saving...";

    try {

        const response = await fetch(url, {
            method: method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(debt)
        });

        if (!response.ok) {

            const errorData = await response.json();

            throw new Error(
                typeof errorData.detail === "string"
                    ? errorData.detail
                    : "Unable to save debt"
            );
        }

        debtForm.reset();

        debtModal.close();

        editingDebtId = null;

        await loadSummary();
        await loadDebts();

    } catch (error) {

        console.error(error);

        alert(error.message);

    } finally {

        saveButton.disabled = false;

        saveButton.textContent =
            editingDebtId !== null ? "Update Debt" : "Save Debt";

    }

});

let editingDebtId = null;

function openEditModal(debt) {

    editingDebtId = debt.id;

    document.getElementById("modal-title").textContent =
        "Edit Debt";

    document.getElementById("person-name").value =
        debt.person_name;

    document.getElementById("debt-type").value =
        debt.debt_type;

    document.getElementById("amount").value =
        debt.amount;

    document.getElementById("debt-date").value =
        debt.debt_date;

    document.getElementById("due-date").value =
        debt.due_date || "";

    document.getElementById("note").value =
        debt.note || "";

    debtForm.querySelector('button[type="submit"]').textContent =
        "Update Debt";

    debtModal.showModal();

}

async function deleteDebt(debtId) {

    const confirmed = confirm(
        "Are you sure you want to delete this debt? All associated repayments will also be deleted."
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(`/debts/${debtId}`, {
            method: "DELETE"
        });

        if (!response.ok) {

            const errorData = await response.json();

            throw new Error(
                errorData.detail || "Failed to delete debt"
            );

        }

        await loadSummary();
        await loadDebts();

    } catch (error) {

        console.error(error);
        alert(error.message);

    }
}

const repaymentModal = document.getElementById("repayment-modal");

const repaymentForm = document.getElementById("repayment-form");

let repaymentDebtId = null;


function openRepaymentModal(debt) {

    repaymentDebtId = debt.id;

    repaymentForm.reset();

    document.getElementById("repayment-person").textContent =
        debt.person_name;

    document.getElementById("repayment-balance").textContent =
        formatMoney(debt.remaining_balance);

    document.getElementById("repayment-amount").max =
        debt.remaining_balance;

    repaymentModal.showModal();

}


document.getElementById("close-repayment-modal")
    .addEventListener("click", () => {

        repaymentModal.close();

    });


document.getElementById("cancel-repayment")
    .addEventListener("click", () => {

        repaymentModal.close();

    });

    repaymentForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const repayment = {

        amount: Number(
            document.getElementById("repayment-amount").value
        ),

        payment_date: document.getElementById("payment-date").value

    };

    const saveButton = repaymentForm.querySelector(
        'button[type="submit"]'
    );

    saveButton.disabled = true;
    saveButton.textContent = "Saving...";

    try {

        const response = await fetch(
            `/debts/${repaymentDebtId}/repayments`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(repayment)
            }
        );

        if (!response.ok) {

            const errorData = await response.json();

            throw new Error(
                typeof errorData.detail === "string"
                    ? errorData.detail
                    : "Failed to save payment"
            );

        }

        repaymentForm.reset();

        repaymentModal.close();

        repaymentDebtId = null;

        await loadSummary();
        await loadDebts();

    } catch (error) {

        console.error(error);

        alert(error.message);

    } finally {

        saveButton.disabled = false;
        saveButton.textContent = "Save Payment";

    }

});