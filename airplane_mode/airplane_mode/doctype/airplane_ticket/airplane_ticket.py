import random

import frappe
from frappe import _
from frappe.model.document import Document


def get_random_seat():
	return f"{random.randint(1, 99)}{random.choice('ABCDE')}"


class AirplaneTicket(Document):
	def before_insert(self):
		self.check_flight_capacity()
		self.seat = get_random_seat()

	def validate(self):
		self.set_flight_price()
		self.remove_duplicate_add_ons()
		self.calculate_total_amount()

	def set_flight_price(self):
		if not self.flight:
			return
		flight_price = frappe.db.get_value("Airplane Flight", self.flight, "price")
		# a customer on the web form must not choose the price, so it always comes from the flight
		if frappe.flags.in_web_form and flight_price:
			self.flight_price = flight_price
		elif self.flight_price is None:
			self.flight_price = flight_price or 0

	def check_flight_capacity(self):
		airplane = frappe.db.get_value("Airplane Flight", self.flight, "airplane")
		capacity = frappe.db.get_value("Airplane", airplane, "capacity") or 0
		# cancelled tickets do not occupy a seat
		booked = frappe.db.count("Airplane Ticket", {"flight": self.flight, "docstatus": ["<", 2]})

		if booked >= capacity:
			frappe.throw(
				_("No seats left on flight {0}: the airplane has {1} seats.").format(self.flight, capacity)
			)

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
