import frappe
from frappe.utils import today

from airplane_mode.airport_shop.doctype.lease_contract.lease_contract import release_shop


def check_expired_contracts():
	"""Daily scheduler job: expire contracts whose end date has passed and free their shops."""
	contracts = frappe.get_all(
		"Lease Contract",
		filters={"docstatus": 1, "status": "Active", "end_date": ["<", today()]},
		fields=["name", "shop"],
	)
	for c in contracts:
		frappe.db.set_value("Lease Contract", c.name, "status", "Expired")
		release_shop(c.shop)
