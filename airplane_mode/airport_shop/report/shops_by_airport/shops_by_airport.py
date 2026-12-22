import frappe

def execute(filters=None):
    columns = [
        {"label": "Airport", "fieldname": "airport", "fieldtype": "Link", "options": "Airport", "width": 200},
        {"label": "Total Shops", "fieldname": "total", "fieldtype": "Int", "width": 120},
        {"label": "Occupied Shops", "fieldname": "occupied", "fieldtype": "Int", "width": 120},
        {"label": "Available Shops", "fieldname": "available", "fieldtype": "Int", "width": 120},
    ]

    data = []
    airports = frappe.get_all("Airport", pluck="name")

    for airport in airports:
        total = frappe.db.count("Airport Shop", {"airport": airport})
        occupied = frappe.db.count("Airport Shop", {"airport": airport, "status": "Occupied"})
        available = frappe.db.count("Airport Shop", {"airport": airport, "status": "Available"})

        data.append({
            "airport": airport,
            "total": total,
            "occupied": occupied,
            "available": available
        })

    return columns, data
