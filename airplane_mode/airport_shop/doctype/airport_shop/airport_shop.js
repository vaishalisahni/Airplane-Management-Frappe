// Copyright (c) 2025, Vaishali Sahni and contributors
// For license information, please see license.txt

frappe.ui.form.on("Airport Shop", {
	setup(frm) {
		// only enabled shop types can be picked
		frm.set_query("shop_type", () => ({ filters: { enabled: 1 } }));
	},

	async refresh(frm) {
		if (frm.is_new() && !frm.doc.rent_amount) {
			const rent = await frappe.db.get_single_value("Airport Shop Settings", "default_rent_amount");
			if (rent) frm.set_value("rent_amount", rent);
		}
	},
});
