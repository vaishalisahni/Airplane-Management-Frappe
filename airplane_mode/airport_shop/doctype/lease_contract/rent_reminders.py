import frappe
from frappe.utils import today, add_days

def send_rent_reminders():
    # Check settings first
    settings = frappe.get_single("Shop Settings")
    if not settings.enable_rent_reminders:
        return

    # Look for active, submitted contracts
    contracts = frappe.get_all(
        "Lease Contract",
        filters={"docstatus": 1, "status": "Active"},
        fields=["name", "tenant", "shop"]
    )

    for c in contracts:
        contract = frappe.get_doc("Lease Contract", c.name)

        for row in contract.payment_schedule:
            # Reminder 2 days before due date
            if row.status == "Pending" and str(row.due_date) == str(add_days(today(), 2)):
                tenant = frappe.get_doc("Airport Shop Tenant", contract.tenant)

                if tenant.email:  # prevent errors if email is blank
                    frappe.sendmail(
                        recipients=[tenant.email],
                        subject="Rent Due Reminder",
                        message=f"""
                        Dear {tenant.tenant_name},<br><br>
                        This is a friendly reminder that your rent of <b>{row.amount}</b> 
                        for shop <b>{contract.shop}</b> 
                        is due on <b>{row.due_date}</b>.<br><br>
                        Please ensure payment before the due date.<br><br>
                        Regards,<br>
                        Airport Management
                        """
                    )
                    frappe.logger().info(
                        f"Reminder sent to {tenant.email} for {contract.name}, due {row.due_date}"
                    )
