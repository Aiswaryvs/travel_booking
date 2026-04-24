import frappe
from frappe.model.document import Document
from frappe.utils import flt, today


class TravelBooking(Document):
    def validate(self):
        self.calculate_totals()
        self.validate_dates()
        self.validate_advance_paid()
        self.validate_status_rules()

    def before_submit(self):
        self.calculate_totals()

        if self.status == "Draft":
            self.status = "Confirmed"

        if self.status == "Confirmed" and flt(self.advance_paid) <= 0:
            frappe.throw("Booking cannot be Confirmed unless Advance Paid is greater than zero.")

    def on_cancel(self):
        if self.status == "Completed":
            frappe.throw("Completed bookings cannot be cancelled.")

        self.status = "Cancelled"

    def calculate_totals(self):
        total = 0

        for item in self.booking_items:
            total += flt(item.selling_price)

        self.total_amount = total
        self.balance_amount = flt(self.total_amount) - flt(self.advance_paid)

    def validate_dates(self):
        if self.booking_date and self.travel_start_date:
            if self.travel_start_date < self.booking_date:
                frappe.throw("Travel Start Date must be on or after Booking Date.")

        if self.travel_start_date and self.travel_end_date:
            if self.travel_end_date < self.travel_start_date:
                frappe.throw("Travel End Date must be on or after Travel Start Date.")

    def validate_advance_paid(self):
        if flt(self.advance_paid) > flt(self.total_amount):
            frappe.throw("Advance Paid must not exceed Total Amount.")

    def validate_status_rules(self):
        if self.status == "Confirmed" and flt(self.advance_paid) <= 0:
            frappe.throw("Booking cannot be marked as Confirmed unless Advance Paid is greater than zero.")

        if not self.is_new():
            old_status = frappe.db.get_value("Travel Booking", self.name, "status")

            if old_status == "Completed" and self.status == "Cancelled":
                frappe.throw("Completed bookings cannot be cancelled.")


@frappe.whitelist()
def create_sales_invoice(travel_booking):
    booking = frappe.get_doc("Travel Booking", travel_booking)

    if not booking.customer:
        frappe.throw("Customer is required.")

    if not booking.booking_items:
        frappe.throw("Booking Items are required.")

    invoice = frappe.new_doc("Sales Invoice")
    invoice.customer = booking.customer
    invoice.posting_date = today()
    invoice.due_date = today()
    invoice.set_posting_time = 1

    default_company = frappe.defaults.get_user_default("Company")

    if default_company:
        invoice.company = default_company

    income_account = None
    cost_center = None

    if invoice.company:
        income_account = frappe.db.get_value("Company", invoice.company, "default_income_account")
        cost_center = frappe.db.get_value("Company", invoice.company, "cost_center")

    for row in booking.booking_items:
        invoice.append("items", {
            "item_name": row.description or row.item_type,
            "description": row.description or row.item_type,
            "qty": 1,
            "rate": flt(row.selling_price),
            "amount": flt(row.selling_price),
            "income_account": income_account,
            "cost_center": cost_center
        })

    invoice.insert(ignore_permissions=True)

    frappe.msgprint(f"Sales Invoice {invoice.name} created successfully.")
    return invoice.name