import frappe

no_cache = 1


def get_context(context):
	context.title = "Airport Shops"
	context.shops = frappe.get_all(
		"Airport Shop",
		filters={"is_published": 1},
		fields=["name", "shop_name", "shop_number", "airport", "area", "status", "rent_amount", "shop_type"],
		order_by="airport, shop_number",
	)
