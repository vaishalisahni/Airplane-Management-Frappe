# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.data import add_months


class LeaseContract(Document):
	def before_submit(self):

		if self.shop and self.tenant:
			rent_due_date = add_months(self.start_date, 1)
            # Update the tenant field and status in the Shop
			frappe.db.set_value("Airport Shop", self.shop, {
                "tenant": self.tenant,
                "status": "Occupied",
				"is_occupied": 1,
				"contract_start_date": self.start_date,
				"contract_end_date": self.end_date,
				"rent_due_date": rent_due_date,
				"rent_amount": self.rent_amount
            })
			frappe.db.commit()

		self.status="Active"

		# Generate rent payment schedule
		self.rent_payment_schedule = []
		for i in range(self.contract_duration):
			current_date = add_months(self.start_date, i + 1)  # due date is after each month
			self.append("payment_schedule", {
            "due_date": current_date,
            "amount": self.rent_amount,
            "status": "Pending"
        	})
	

	def validate(self):
    	# Validate contract data

		if not self.contract_duration or self.contract_duration <= 0:
			frappe.throw("Contract duration (months) must be greater than 0")

    	# Check if shop is already occupied
		existing_contract = frappe.db.exists('Lease Contract', {
        'shop': self.shop,
        'docstatus': 1,  # Submitted contracts
        'status': ['in', ['Active', 'Draft']],
        'name': ['!=', self.name]
    	})
    
		if existing_contract:
			frappe.throw(f"Shop {self.shop} is already under contract!")
    
		

	def on_cancel(self):
		if(self.shop):
			 # Make shop available again
			frappe.db.set_value("Airport Shop", self.shop, {
                "tenant": None,
                "status": "Available",
                "is_occupied": 0,
                "contract_start_date": None,
                "contract_end_date": None,
                "rent_due_date": None
            })
		self.status="Terminated"

	def before_save(self):
		if self.start_date and self.contract_duration:
			self.end_date = add_months(self.start_date, self.contract_duration)