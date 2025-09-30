# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe.website.website_generator import WebsiteGenerator
from frappe.utils.background_jobs import enqueue


class AirplaneFlight(WebsiteGenerator):
	def before_submit(self):
		self.status="Completed"
	def on_update(self):
		# Check if gate_number has changed
		if self.has_value_changed('gate_number'):
			# Trigger background job to update gate numbers in tickets
			enqueue(
				'airplane_mode.airplane_mode.doctype.airplane_flight.airplane_flight.update_ticket_gate_numbers',
				flight_name=self.name,
				new_gate_number=self.gate_number,
				queue='default',
				timeout=300
			)

def update_ticket_gate_numbers(flight_name, new_gate_number):
	"""Background job to update gate numbers in all tickets for this flight"""
	try:
		# Get all tickets for this flight
		tickets = frappe.get_all('Airplane Ticket', 
		                        filters={'flight': flight_name},
		                        fields=['name'])
		
		# Update gate number for each ticket
		for ticket in tickets:
			frappe.db.set_value('Airplane Ticket', ticket.name, 
			                   'gate_number', new_gate_number)
		
		# Commit the changes
		frappe.db.commit()
		
		# Log the update
		frappe.logger().info(f"Updated gate number to {new_gate_number} for {len(tickets)} tickets of flight {flight_name}")
		
	except Exception as e:
		frappe.logger().error(f"Error updating ticket gate numbers for flight {flight_name}: {str(e)}")
		frappe.throw(f"Failed to update gate numbers in tickets: {str(e)}")