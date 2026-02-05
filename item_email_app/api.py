import frappe
from frappe.utils.pdf import get_pdf

@frappe.whitelist()
def email_last_5_invoices(item_code):

    invoice_items = frappe.get_all(
        "Sales Invoice Item",
        filters={"item_code": item_code},
        fields=["parent"],
        order_by="creation desc",
        limit=5
    )

    if not invoice_items:
        frappe.throw("No Sales Invoices found")

    invoice_names = list({row.parent for row in invoice_items})

    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"name": ["in", invoice_names]},
        fields=["name", "posting_date"],
        order_by="posting_date desc"
    )

    attachments = []

    for inv in invoices:
        html = frappe.get_print(
            doctype="Sales Invoice",
            name=inv.name,
            print_format="Standard"
        )

        pdf = get_pdf(html)

        attachments.append({
            "fname": f"{inv.name}.pdf",
            "fcontent": pdf
        })

    user_email = frappe.db.get_value(
        "User",
        frappe.session.user,
        "email"
    )

    if not user_email:
        frappe.throw("Logged-in user does not have an email set")

    frappe.sendmail(
        recipients=user_email,
        subject="Last 5 Sales Invoice PDFs",
        template="last_5_invoices",
        args={"invoices": invoices},
        attachments=attachments
    )
