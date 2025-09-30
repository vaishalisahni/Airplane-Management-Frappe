# Copyright (c) 2025, Vaishali Sahni and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import get_url
from frappe.utils.data import get_url_to_form
from frappe.utils.print_format import get_pdf

class RentPayment(Document):
    def on_submit(self):
        if self.contract and self.due_date:
            contract = frappe.get_doc("Lease Contract", self.contract)
            for row in contract.payment_schedule:
                if str(row.due_date) == str(self.due_date):
                    row.status = "Paid"
                    break
            contract.save()
            self.status = "Paid"
        
            print_url = (
                f"{get_url()}/printview?"
                f"doctype=Rent%20Payment"
                f"&name={self.name}"
                f"&format=Rent%20Payment%20Receipt"
                f"&no_letterhead=0"
            )

            frappe.msgprint(
                f"""
                ✅ Payment recorded, schedule updated for {self.due_date}. <br><br>
                <a href="{print_url}" target="_blank"
                   style="color: white; background: #007bff; padding: 6px 12px;
                          text-decoration: none; border-radius: 4px; display: inline-block;">
                   🖨 Print Rent Payment Receipt
                </a>
                """,
                title="Receipt Generated",
                indicator="green"
            )
            
            # frappe.msgprint(f"Payment recorded, schedule updated for {self.due_date}, Receipt Generated")

    def before_save(self):
        if self.contract:
            contract = frappe.get_doc("Lease Contract", self.contract)
            
            # Auto-fetch tenant and shop details from contract
            if not self.tenant:
                self.tenant = contract.tenant
            if not self.shop:
                self.shop = contract.shop
                
            # Find the next pending payment
            pending_row = None
            for row in contract.payment_schedule:
                if row.status == "Pending":
                    pending_row = row
                    break
            
            # Throw error if no pending payments
            if not pending_row:
                frappe.throw("There are no pending payments for this contract!")
            
            # Auto-fill amount and due_date
            self.due_date = pending_row.due_date
            self.rent_amount = pending_row.amount
            
            # Set status automatically if not filled
            if not self.status:
                self.status = "Pending"

    def validate(self):
        """ Optional: prevent duplicate payments for the same due_date """
        if self.contract and self.due_date:
            existing = frappe.db.exists("Rent Payment", {
                "contract": self.contract,
                "due_date": self.due_date,
                "status": "Paid",
                "name": ["!=", self.name]
            })
            if existing:
                frappe.throw(f"Rent for {self.due_date} has already been paid!")