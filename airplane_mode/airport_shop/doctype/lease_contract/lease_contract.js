// Copyright (c) 2025, Vaishali Sahni and contributors
// For license information, please see license.txt

frappe.ui.form.on('Lease Contract', {
    start_date: function(frm) {
        update_end_date(frm);
    },
    contract_duration: function(frm) {
        update_end_date(frm);
    }
});

// Helper function to calculate end date
function update_end_date(frm) {
    let start_date = frm.doc.start_date;
    let months = frm.doc.contract_duration;

    if (start_date && months) {
        // Use frappe.datetime.add_months to calculate end date
        let end_date = frappe.datetime.add_months(start_date, months);
        frm.set_value('end_date', end_date);
    }
}

