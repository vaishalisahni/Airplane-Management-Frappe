import frappe
from frappe import _
from frappe.website.website_generator import WebsiteGenerator


class AirplaneFlight(WebsiteGenerator):
	def validate(self):
		self.validate_crew()

	def validate_crew(self):
		seen = set()
		for row in self.crew_members:
			if row.crew_member in seen:
				frappe.throw(_("Row {0}: {1} is added more than once as crew.").format(row.idx, row.crew_member))
			seen.add(row.crew_member)
			if not frappe.db.get_value("Crew Member", row.crew_member, "is_active"):
				frappe.throw(_("Row {0}: {1} is not an active crew member.").format(row.idx, row.crew_member))

	def on_update(self):
		# a brand new flight has no tickets yet, so only react to a gate change on an existing flight
		if self.flags.in_insert or not self.has_value_changed("gate_number"):
			return
		# the job needs the committed gate number, so queue it only after this request commits
		frappe.enqueue(
			"airplane_mode.airplane_mode.doctype.airplane_flight.airplane_flight.update_ticket_gate_numbers",
			flight=self.name,
			gate_number=self.gate_number,
			queue="short",
			enqueue_after_commit=True,
		)

	def on_submit(self):
		self.db_set("status", "Completed")


def update_ticket_gate_numbers(flight, gate_number):
	"""Background job: copy the flight's new gate number into every ticket of that flight."""
	frappe.db.set_value("Airplane Ticket", {"flight": flight}, "gate_number", gate_number)


def get_list_context(context=None):
	return {"title": "Flights"}
