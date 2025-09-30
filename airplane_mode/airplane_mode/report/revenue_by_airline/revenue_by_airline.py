# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters: dict | None = None):
	"""Return columns and data for the report.

	This is the main entry point for the report. It accepts the filters as a
	dictionary and should return columns and data. It is called by the framework
	every time the report is refreshed or a filter is updated.
	"""
	columns = get_columns()
	
	airlines=frappe.get_all("Airline", fields=["name"])

	ticket_data = frappe.db.sql("""
    SELECT
        a.name AS airline,
        SUM(t.total_amount) AS revenue
    FROM
        `tabAirplane Ticket` t
    JOIN
        `tabAirplane Flight` f ON t.flight = f.name
    JOIN
        `tabAirplane` aplane ON f.airplane = aplane.name
    JOIN
        `tabAirline` a ON aplane.airline = a.name
    WHERE
        t.docstatus = 1
    GROUP BY
        a.name
	""", as_dict=True)

	
	revenue_map = {d["airline"]: d["revenue"] for d in ticket_data}

	data = []
	total_revenue = 0
	for airline in airlines:
		revenue = revenue_map.get(airline.name, 0) or 0
		data.append({"airline": airline.name, "revenue": revenue})
		total_revenue += revenue

	summary = [
        {"value": total_revenue, "indicator": "Green", "label": "Total Revenue", "datatype": "Currency"},
    ]

    # Step 5: chart (donut)
	chart = {
        "data": {
            "labels": [d["airline"] for d in data],
            "datasets": [{"values": [d["revenue"] for d in data]}],
        },
        "type": "donut",
        "height": 300,
    }

	return columns, data, None, chart, summary

def get_columns() -> list[dict]:
	"""Return columns for the report.

	One field definition per column, just like a DocType field definition.
	"""
	return [
		{
			"label": _("Airline"),
			"fieldname": "airline",
			"fieldtype": "Link",
			"options": "Airline"
		},
		{
			"label": _("Revenue"),
			"fieldname": "revenue",
			"fieldtype": "Currency",
		},
	]

