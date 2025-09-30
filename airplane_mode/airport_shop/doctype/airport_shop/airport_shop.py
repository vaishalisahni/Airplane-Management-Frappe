# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe.website.website_generator import WebsiteGenerator


class AirportShop(WebsiteGenerator):
	def before_insert(self):
		if not self.rent_amount:
			settings = frappe.get_single('Airport Shop Settings')
			if settings and settings.default_rent_amount:
				self.rent_amount = settings.default_rent_amount
