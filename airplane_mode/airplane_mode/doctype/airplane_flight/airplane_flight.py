from frappe.website.website_generator import WebsiteGenerator


class AirplaneFlight(WebsiteGenerator):
	def on_submit(self):
		self.db_set("status", "Completed")


def get_list_context(context=None):
	return {"title": "Flights"}
