import frappe
from frappe.utils import today

def check_expired_contracts():
    """Mark contracts expired if end_date < today, and free up shops"""
    contracts = frappe.get_all("Lease Contract",
        filters={
            "docstatus": 1,   # only submitted contracts
            "status": "Active",
            "end_date": ("<", today())
        },
        fields=["name", "shop"]
    )

    for c in contracts:
        # expire contract
        frappe.db.set_value("Lease Contract", c.name, "status", "Expired")

        # free up shop
        frappe.db.set_value("Airport Shop", c.shop, {
            "tenant": None,
            "status": "Available",
            "is_occupied": 0,
            "contract_start_date": None,
            "contract_end_date": None,
            "rent_due_date": None,
            "rent_amount": None
        })

    if contracts:
        frappe.db.commit()
