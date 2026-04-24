import frappe


def travel_booking_on_update(doc, method=None):
    if doc.status != "Confirmed":
        return

    already_sent = frappe.db.get_value(
        "Comment",
        {
            "reference_doctype": doc.doctype,
            "reference_name": doc.name,
            "comment_type": "Info",
            "content": "Travel booking confirmation email sent"
        },
        "name"
    )

    if already_sent:
        return

    customer_email = frappe.db.get_value("Customer", doc.customer, "email_id")

    if not customer_email:
        return

    frappe.sendmail(
        recipients=[customer_email],
        subject=f"Travel Booking Confirmed - {doc.name}",
        message=f"""
            Dear Customer,<br><br>
            Your travel booking <b>{doc.name}</b> has been confirmed.<br><br>
            <b>Destination:</b> {doc.destination}<br>
            <b>Travel Start Date:</b> {doc.travel_start_date}<br>
            <b>Travel End Date:</b> {doc.travel_end_date}<br>
            <b>Total Amount:</b> {doc.total_amount}<br>
            <b>Advance Paid:</b> {doc.advance_paid}<br>
            <b>Balance Amount:</b> {doc.balance_amount}<br><br>
            Thank you.
        """
    )

    doc.add_comment("Info", "Travel booking confirmation email sent")