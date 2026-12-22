# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class CrewMember(Document):
	def validate(self):
		self.full_name = f"{self.first_name} {self.last_name}".strip()
