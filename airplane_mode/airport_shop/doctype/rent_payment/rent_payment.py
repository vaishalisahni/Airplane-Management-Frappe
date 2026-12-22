# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_url


class RentPayment(Document):
	def validate(self):
		contract = frappe.get_doc("Lease Contract", self.contract)
		if contract.docstatus != 1 or contract.status != "Active":
			frappe.throw(_("Lease Contract {0} is not active.").format(self.contract))

		# a payment always settles the oldest unpaid month
		row = next(
			(r for r in sorted(contract.payment_schedule, key=lambda r: r.due_date) if r.status != "Paid"), None
		)
		if not row:
			frappe.throw(_("There are no pending payments for this contract."))

		self.tenant = contract.tenant
		self.shop = contract.shop
		self.due_date = row.due_date
		self.rent_amount = row.amount
		if not self.status:
			self.status = "Pending"

	def on_submit(self):
		contract = frappe.get_doc("Lease Contract", self.contract)
		row = next(r for r in contract.payment_schedule if str(r.due_date) == str(self.due_date))
		frappe.db.set_value("Rent Payment Schedule", row.name, "status", "Paid")
		self.db_set("status", "Paid")

		unpaid = [
			r.due_date
			for r in sorted(contract.payment_schedule, key=lambda r: r.due_date)
			if r.name != row.name and r.status != "Paid"
		]
		frappe.db.set_value(
			"Airport Shop",
			self.shop,
			{"last_rent_paid_date": self.payment_date or self.due_date, "rent_due_date": unpaid[0] if unpaid else None},
		)

		receipt = f"{get_url()}/printview?doctype=Rent%20Payment&name={self.name}&format=Rent%20Payment%20Receipt"
		frappe.msgprint(
			_("Rent for {0} recorded. <a href='{1}' target='_blank'>Print the rent receipt</a>").format(
				frappe.format(self.due_date, "Date"), receipt
			),
			title=_("Receipt Generated"),
			indicator="green",
		)

	def on_cancel(self):
		contract = frappe.get_doc("Lease Contract", self.contract)
		for r in contract.payment_schedule:
			if str(r.due_date) == str(self.due_date):
				frappe.db.set_value("Rent Payment Schedule", r.name, {"status": "Pending", "reminder_sent": 0})
		last_paid = frappe.db.get_value(
			"Rent Payment",
			{"shop": self.shop, "docstatus": 1, "name": ["!=", self.name]},
			"max(payment_date)",
		)
		frappe.db.set_value(
			"Airport Shop", self.shop, {"rent_due_date": self.due_date, "last_rent_paid_date": last_paid}
		)
		self.db_set("status", "Pending")
