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

    attachments = []
    invoice_names = set()

    for row in invoice_items:
        invoice_name = row.parent

        if invoice_name in invoice_names:
            continue

        invoice_names.add(invoice_name)

        html = frappe.get_print(
            doctype="Sales Invoice",
            name=invoice_name,
            print_format="Standard"
        )

        pdf = get_pdf(html)

        attachments.append({
            "fname": f"{invoice_name}.pdf",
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
        recipients= user_email,
        subject="Last 5 Sales Invoice PDFs",
        template="last_5_invoices",
        args={"invoices": list(invoice_names)},
        attachments=attachments
    )
