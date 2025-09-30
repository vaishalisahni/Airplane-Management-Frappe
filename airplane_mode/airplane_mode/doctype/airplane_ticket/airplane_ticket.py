# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
import random
from frappe.model.document import Document


class AirplaneTicket(Document):
	def validate(self):
		if not self.flight_price:
			frappe.throw("Please set Flight Price")

		# remove duplicate add-ons
		seen = set()
		unique_items = []
		for item in self.add_ons:
			if item.item not in seen:
				seen.add(item.item)
				unique_items.append(item)

		if len(unique_items) < len(self.add_ons):
			frappe.msgprint("Duplicate add-ons were removed")

		# replace child table with unique items
		self.set("add_ons", unique_items)
		
		total_add_ons_amt=0
		for item in self.add_ons:
			total_add_ons_amt+=item.amount
		
		self.total_amount=total_add_ons_amt+self.flight_price
		
	def before_submit(self):
		# check status boarded before submitting
		if self.status!= "Boarded":
			frappe.throw("You can only submit the ticket once the status is 'Boarded'.")
	
	# def before_insert(self):
	# 	# generate random seat - <int><A-E>
	# 	self.set_seat()
		
	# def set_seat(self):
	# 	seat_num=str(random.randint(1,99))+random.choice(["A","B","C","D","E"])
	# 	self.seat=seat_num
	
	def before_insert(self):
        # Get airplane linked to this flight
		airplane = frappe.db.get_value(
            "Airplane Flight", 
            self.flight,       
            "airplane"
        )

		if not airplane:
			frappe.throw("This ticket must be linked to a valid flight with an airplane.")

        # Get the airplane capacity
		capacity = frappe.db.get_value("Airplane", airplane, "capacity")

        # Count existing tickets for this flight
		booked = frappe.db.count("Airplane Ticket", {"flight": self.flight})

        # Check if capacity exceeded
		if booked >= capacity:
			frappe.throw(f"No more seats available for this flight. Capacity ({capacity}) reached.")
	
	def before_save(self):
		if self.flight:
			flight_doc = frappe.get_doc('Flight', self.flight)
			self.gate_number = flight_doc.gate_number

					
    