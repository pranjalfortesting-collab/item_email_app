frappe.ui.form.on("Item", {
    refresh(frm) {
        frm.add_custom_button(
            __("Email Last 5 Sales Invoices"),
            () => {
                frappe.call({
                    method: "item_email_app.api.email_last_5_invoices",
                    args: {
                        item_code: frm.doc.item_code
                    }
                });
            },
            __("Actions")
        );
    }
});
