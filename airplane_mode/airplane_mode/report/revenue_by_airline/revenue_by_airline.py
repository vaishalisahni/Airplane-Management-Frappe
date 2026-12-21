# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.query_builder.functions import Sum


def execute(filters=None):
	data = get_data()
	return get_columns(), data, None, get_chart(data), get_summary(data)


def get_columns():
	return [
		{"label": _("Airline"), "fieldname": "airline", "fieldtype": "Link", "options": "Airline", "width": 240},
		{"label": _("Revenue"), "fieldname": "revenue", "fieldtype": "Currency", "width": 160},
	]


def get_data():
	ticket = frappe.qb.DocType("Airplane Ticket")
	flight = frappe.qb.DocType("Airplane Flight")
	airplane = frappe.qb.DocType("Airplane")

	rows = (
		frappe.qb.from_(ticket)
		.inner_join(flight)
		.on(ticket.flight == flight.name)
		.inner_join(airplane)
		.on(flight.airplane == airplane.name)
		.select(airplane.airline, Sum(ticket.total_amount).as_("revenue"))
		.where(ticket.docstatus == 1)
		.groupby(airplane.airline)
	).run(as_dict=True)
	revenue = {row.airline: row.revenue for row in rows}

	# start from all airlines so that the ones with no revenue are listed too
	data = [
		{"airline": airline, "revenue": revenue.get(airline) or 0}
		for airline in frappe.get_all("Airline", pluck="name")
	]
	return sorted(data, key=lambda row: row["revenue"], reverse=True)


def get_chart(data):
	return {
		"data": {
			"labels": [row["airline"] for row in data],
			"datasets": [{"values": [row["revenue"] for row in data]}],
		},
		"type": "donut",
	}


def get_summary(data):
	return [
		{
			"label": _("Total Revenue"),
			"value": sum(row["revenue"] for row in data),
			"datatype": "Currency",
			"indicator": "Green",
		}
	]
