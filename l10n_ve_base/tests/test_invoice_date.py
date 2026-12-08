from odoo import fields
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestInvoiceDate(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        ve = cls.env.ref("base.ve")
        cls.env.company.write(
            {
                "country_id": ve.id,
                "account_fiscal_country_id": ve.id,
            }
        )

    def _create_invoice(self, invoice_date=None, document_datetime=None):
        invoice = self.init_invoice(
            "out_invoice",
            partner=self.partner_a,
            invoice_date=invoice_date or fields.Date.to_date("2024-06-10"),
            amounts=[100.0],
            taxes=self.env["account.tax"],
        )
        if document_datetime:
            invoice.write({"l10n_ve_invoice_date": document_datetime})
        return invoice

    def test_create_syncs_invoice_date_from_document_datetime(self):
        invoice = self._create_invoice()
        document_datetime = fields.Datetime.to_datetime("2024-06-15 10:30:00")
        copy = invoice.copy(
            {
                "invoice_date": False,
                "l10n_ve_invoice_date": document_datetime,
            }
        )
        self.assertEqual(copy.invoice_date, fields.Date.to_date("2024-06-15"))
        self.assertEqual(copy.l10n_ve_invoice_date, document_datetime)

    def test_write_syncs_invoice_date_from_document_datetime(self):
        invoice = self._create_invoice()
        document_datetime = fields.Datetime.to_datetime("2024-06-15 10:30:00")
        invoice.write({"l10n_ve_invoice_date": document_datetime})
        self.assertEqual(invoice.invoice_date, fields.Date.to_date("2024-06-15"))

    def test_post_fills_document_datetime_from_invoice_date(self):
        invoice = self._create_invoice(
            invoice_date=fields.Date.to_date("2024-06-10"),
        )
        self.assertFalse(invoice.l10n_ve_invoice_date)
        invoice.action_post()
        self.assertTrue(invoice.l10n_ve_invoice_date)
        local_date = fields.Datetime.context_timestamp(
            invoice, invoice.l10n_ve_invoice_date
        ).date()
        self.assertEqual(local_date, invoice.invoice_date)

    def test_post_keeps_existing_document_datetime(self):
        document_datetime = fields.Datetime.to_datetime("2024-06-15 10:30:00")
        invoice = self._create_invoice(document_datetime=document_datetime)
        invoice.action_post()
        self.assertEqual(invoice.l10n_ve_invoice_date, document_datetime)
        self.assertEqual(invoice.invoice_date, fields.Date.to_date("2024-06-15"))
