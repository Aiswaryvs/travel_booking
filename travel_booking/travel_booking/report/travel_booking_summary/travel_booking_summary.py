import frappe


def execute(filters=None):
    filters = filters or {}

    columns = get_columns()
    data = get_data(filters)

    return columns, data


def get_columns():
    return [
        {
            "label": "Booking ID",
            "fieldname": "name",
            "fieldtype": "Link",
            "options": "Travel Booking",
            "width": 180
        },
        {
            "label": "Customer",
            "fieldname": "customer",
            "fieldtype": "Link",
            "options": "Customer",
            "width": 220
        },
        {
            "label": "Booking Date",
            "fieldname": "booking_date",
            "fieldtype": "Date",
            "width": 120
        },
        {
            "label": "Status",
            "fieldname": "status",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": "Total Amount",
            "fieldname": "total_amount",
            "fieldtype": "Currency",
            "width": 150
        },
        {
            "label": "Advance Paid",
            "fieldname": "advance_paid",
            "fieldtype": "Currency",
            "width": 150
        },
        {
            "label": "Balance Amount",
            "fieldname": "balance_amount",
            "fieldtype": "Currency",
            "width": 150
        }
    ]


def get_data(filters):
    conditions = []
    values = {}

    if filters.get("from_date"):
        conditions.append("booking_date >= %(from_date)s")
        values["from_date"] = filters.get("from_date")

    if filters.get("to_date"):
        conditions.append("booking_date <= %(to_date)s")
        values["to_date"] = filters.get("to_date")

    if filters.get("status"):
        conditions.append("status = %(status)s")
        values["status"] = filters.get("status")

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    return frappe.db.sql(f"""
        SELECT
            name,
            customer,
            booking_date,
            status,
            total_amount,
            advance_paid,
            balance_amount
        FROM `tabTravel Booking`
        {where_clause}
        ORDER BY booking_date DESC, creation DESC
    """, values, as_dict=True)