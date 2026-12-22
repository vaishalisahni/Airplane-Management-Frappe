# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months, getdate


class LeaseContract(Document):
	def validate(self):
		if not self.contract_duration or self.contract_duration <= 0:
			frappe.throw(_("Contract duration (months) must be greater than 0."))
		self.end_date = add_months(self.start_date, self.contract_duration)

		busy = frappe.db.exists(
			"Lease Contract",
			{"shop": self.shop, "docstatus": 1, "status": "Active", "name": ["!=", self.name]},
		)
		if busy:
			frappe.throw(_("Shop {0} is already under contract ({1}).").format(self.shop, busy))

	def before_submit(self):
		# payment schedule: one row per month, the first rent is due on the start date
		self.payment_schedule = []
		for i in range(self.contract_duration):
			self.append(
				"payment_schedule",
				{"due_date": add_months(self.start_date, i), "amount": self.rent_amount, "status": "Pending"},
			)
		self.status = "Active"

	def on_submit(self):
		frappe.db.set_value(
			"Airport Shop",
			self.shop,
			{
				"tenant": self.tenant,
				"status": "Occupied",
				"contract_start_date": self.start_date,
				"contract_end_date": self.end_date,
				"rent_due_date": self.payment_schedule[0].due_date,
				"rent_amount": self.rent_amount,
			},
		)

	def on_cancel(self):
		self.db_set("status", "Terminated")
		release_shop(self.shop)


def release_shop(shop):
	frappe.db.set_value(
		"Airport Shop",
		shop,
		{
			"tenant": None,
			"status": "Available",
			"contract_start_date": None,
			"contract_end_date": None,
			"rent_due_date": None,
		},
	)
