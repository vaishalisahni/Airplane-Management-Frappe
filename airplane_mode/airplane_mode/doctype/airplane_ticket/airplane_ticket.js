// Copyright (c) 2025, Vaishali Sahni and contributors
// For license information, please see license.txt

frappe.ui.form.on("Airplane Ticket", {
    refresh(frm) {
        frm.add_custom_button(__('Assign Seat'), function () {
            let d = new frappe.ui.Dialog({
                title: 'Select Seat',
                fields: [
                    {
                        label: 'Seat Number',
                        fieldname: 'seat_number',
                        fieldtype: 'Data'
                    }
                ],
                size: 'small', // small, large, extra-large 
                primary_action_label: 'Assign',
                primary_action(values) {
                    frm.set_value("seat", values.seat_number);
                    d.hide();
                }
            });

            d.show();

        }, __("Actions"));
    },
    flight_price(frm) {
        frm.trigger("update_total_amount");
    },
    update_total_amount(frm) {
        let total_add_ons_amt = 0;
        for (let item of frm.doc.add_ons || []) {
            total_add_ons_amt += item.amount;
        }
        const amt = frm.doc.flight_price + total_add_ons_amt;
        frm.set_value("total_amount", amt);
    },

    flight(frm) {
        if (frm.doc.flight) {
            frappe.db.get_doc("Airplane Flight", frm.doc.flight).then(flight => {

                frm.set_value("source_airport_code", flight.source_airport_code);
                frm.set_value("destination_airport_code", flight.destination_airport_code);

            });
        }
    }


});

frappe.ui.form.on("Airplane Ticket Add-on Item", {
    refresh(frm) {
    },
    amount(frm, cdt, cdn) {
        frm.trigger("update_total_amount");
    },
    add_ons_remove(frm, cdt, cdn) {
        frm.trigger("update_total_amount");
    },
    add_ons_add(frm, cdt, cdn) {
        frm.trigger("update_total_amount");
    }
});
