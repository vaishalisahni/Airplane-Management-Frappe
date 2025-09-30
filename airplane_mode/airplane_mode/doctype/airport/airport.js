frappe.ui.form.on('Airport', {
    refresh(frm) {
        frappe.call({
            method: "frappe.client.get_list",
            args: {
                doctype: "Airport Shop",
                filters: { "airport": frm.doc.name },
                fields: ["status"]
            },
            callback: function(r) {
                if(r.message) {
                    let total = r.message.length;
                    let occupied = r.message.filter(s => s.status === "Occupied").length;
                    let available = total - occupied;
                    frm.set_value("total_shops", total);
                    frm.set_value("occupied_shops", occupied);
                    frm.set_value("available_shops", available);
                }
            }
        });
    }
});
