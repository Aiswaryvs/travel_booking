frappe.ui.form.on("Travel Booking", {
    refresh(frm) {
        calculate_totals(frm);
        show_balance_warning(frm);

        if (!frm.is_new() && frm.doc.docstatus !== 2) {
            frm.add_custom_button("Create Sales Invoice", function () {
                frappe.call({
                    method: "travel_booking.travel_booking.doctype.travel_booking.travel_booking.create_sales_invoice",
                    args: {
                        travel_booking: frm.doc.name
                    },
                    freeze: true,
                    freeze_message: "Creating Sales Invoice...",
                    callback: function (r) {
                        if (r.message) {
                            frappe.set_route("Form", "Sales Invoice", r.message);
                        }
                    }
                });
            });
        }
    },

    advance_paid(frm) {
        calculate_totals(frm);
        show_balance_warning(frm);
    }
});

frappe.ui.form.on("Booking Item", {
    selling_price(frm) {
        calculate_totals(frm);
        show_balance_warning(frm);
    },

    booking_items_add(frm) {
        calculate_totals(frm);
    },

    booking_items_remove(frm) {
        calculate_totals(frm);
        show_balance_warning(frm);
    }
});

function calculate_totals(frm) {
    let total = 0;

    (frm.doc.booking_items || []).forEach(row => {
        total += flt(row.selling_price);
    });

    frm.set_value("total_amount", total);
    frm.set_value("balance_amount", total - flt(frm.doc.advance_paid));
}

function show_balance_warning(frm) {
    let total = flt(frm.doc.total_amount);
    let balance = flt(frm.doc.balance_amount);

    if (total > 0 && balance > total * 0.5) {
        frappe.show_alert({
            message: "Warning: Balance Amount is greater than 50% of Total Amount.",
            indicator: "orange"
        });
    }
}