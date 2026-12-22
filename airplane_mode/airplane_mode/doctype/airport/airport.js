frappe.ui.form.on("Airport", {
	async refresh(frm) {
		if (frm.is_new()) return;
		const count = (filters) => frappe.db.count("Airport Shop", { filters: { airport: frm.doc.name, ...filters } });
		const [total, occupied, available] = await Promise.all([
			count({}),
			count({ status: "Occupied" }),
			count({ status: "Available" }),
		]);
		frm.dashboard.add_indicator(__("Total Shops: {0}", [total]), "blue");
		frm.dashboard.add_indicator(__("Occupied: {0}", [occupied]), "orange");
		frm.dashboard.add_indicator(__("Available for Lease: {0}", [available]), "green");
	},
});
