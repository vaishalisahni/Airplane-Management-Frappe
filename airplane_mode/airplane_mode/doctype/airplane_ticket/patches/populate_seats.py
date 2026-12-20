import frappe

from airplane_mode.airplane_mode.doctype.airplane_ticket.airplane_ticket import get_random_seat


def execute():
	for name in frappe.get_all("Airplane Ticket", filters={"seat": ["in", ["", None]]}, pluck="name"):
		frappe.db.set_value("Airplane Ticket", name, "seat", get_random_seat(), update_modified=False)
