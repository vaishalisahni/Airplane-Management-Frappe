import frappe
from frappe import _
from frappe.utils import add_days, fmt_money, getdate, today


def send_rent_reminders():
	"""Daily scheduler job: email tenants whose rent is due soon (or already late), once per month's rent."""
	if not frappe.db.get_single_value("Airport Shop Settings", "enable_rent_reminders"):
		return

	days_before = frappe.db.get_single_value("Airport Shop Settings", "reminder_days_before") or 5

	# rows that became late are flagged Overdue, they can still be paid
	frappe.db.sql(
		"""update `tabRent Payment Schedule` set status = 'Overdue'
		where parenttype = 'Lease Contract' and status = 'Pending' and due_date < %s""",
		today(),
	)

	rows = frappe.get_all(
		"Rent Payment Schedule",
		filters={
			"parenttype": "Lease Contract",
			"status": ["in", ["Pending", "Overdue"]],
			"reminder_sent": 0,
			"due_date": ["<=", add_days(today(), days_before)],
		},
		fields=["name", "parent", "due_date", "amount"],
		parent_doctype="Lease Contract",
	)

	for row in rows:
		contract = frappe.db.get_value(
			"Lease Contract", row.parent, ["tenant", "shop", "docstatus", "status"], as_dict=True
		)
		if not contract or contract.docstatus != 1 or contract.status != "Active":
			continue

		tenant = frappe.db.get_value("Airport Shop Tenant", contract.tenant, ["tenant_name", "email"], as_dict=True)
		if not tenant or not tenant.email:
			continue

		try:
			frappe.sendmail(
				recipients=[tenant.email],
				subject=_("Rent due reminder for shop {0}").format(contract.shop),
				message=_(
					"Dear {0},<br><br>The rent of <b>{1}</b> for shop <b>{2}</b> is due on <b>{3}</b>.<br>"
					"Please pay it on time.<br><br>Regards,<br>Airport Management"
				).format(tenant.tenant_name, fmt_money(row.amount), contract.shop, frappe.format(row.due_date, "Date")),
				reference_doctype="Lease Contract",
				reference_name=row.parent,
			)
		except Exception:
			# one bad email (e.g. no outgoing email account) must not stop the other reminders
			frappe.log_error(title=_("Rent reminder failed for {0}").format(row.parent))
			continue

		frappe.db.set_value("Rent Payment Schedule", row.name, "reminder_sent", 1, update_modified=False)
