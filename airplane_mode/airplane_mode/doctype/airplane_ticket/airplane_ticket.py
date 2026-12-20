import random

import frappe
from frappe.model.document import Document


def get_random_seat():
	return f"{random.randint(1, 99)}{random.choice('ABCDE')}"


class AirplaneTicket(Document):
	def before_insert(self):
		self.seat = get_random_seat()

	def validate(self):
		self.remove_duplicate_add_ons()
		self.calculate_total_amount()

	def before_submit(self):
		if self.status != "Boarded":
			frappe.throw("Only tickets with status 'Boarded' can be submitted.")

	def remove_duplicate_add_ons(self):
		seen = set()
		unique_add_ons = []
		for row in self.add_ons:
			if row.item not in seen:
				seen.add(row.item)
				unique_add_ons.append(row)
		self.set("add_ons", unique_add_ons)

	def calculate_total_amount(self):
		add_ons_total = sum(row.amount or 0 for row in self.add_ons)
		self.total_amount = (self.flight_price or 0) + add_ons_total
