import frappe

no_cache = 1


def get_context(context):
	shop = frappe.db.get_value(
		"Airport Shop",
		{"name": frappe.form_dict.shop, "is_published": 1},
		["name", "shop_name", "shop_number", "airport", "area", "status", "rent_amount", "shop_type"],
		as_dict=True,
	)
	if not shop:
		raise frappe.DoesNotExistError

	context.shop = shop
	context.title = shop.shop_name
	context.rent = frappe.format(shop.rent_amount, {"fieldtype": "Currency"})
