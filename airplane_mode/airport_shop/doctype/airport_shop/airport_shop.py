# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class AirportShop(Document):
	def validate(self):
		if not self.rent_amount:
			self.rent_amount = frappe.db.get_single_value("Airport Shop Settings", "default_rent_amount")
		if not self.rent_amount:
			frappe.throw(_("Set a Rent Amount, or set a default rent in Airport Shop Settings."))
		if self.area is not None and self.area <= 0:
			frappe.throw(_("Area must be greater than zero."))
