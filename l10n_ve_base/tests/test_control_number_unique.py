from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class ControlNumberCommon(AccountTestInvoicingCommon):
    country_ref = "base.ve"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        country = cls.env.ref(cls.country_ref)
        cls.env.company.write(
            {"country_id": country.id, "account_fiscal_country_id": country.id}
        )
        cls.vendor = cls.env["res.partner"].create(
            {"name": "Vendor", "is_company": True, "vat": "J-98765432-4"}
        )
        cls.vendor_contact = cls.env["res.partner"].create(
            {"name": "Vendor Billing", "parent_id": cls.vendor.id, "type": "invoice"}
        )
        cls.other_vendor = cls.env["res.partner"].create(
            {"name": "Other Vendor", "vat": "V-98765432-1"}
        )

    def _document(self, move_type, number, partner=None):
        move = self.init_invoice(
            move_type,
            partner=partner or self.partner_a,
            invoice_date=fields.Date.to_date("2026-01-15"),
            amounts=[100.0],
            taxes=self.env["account.tax"],
        )
        move.l10n_ve_control_number = number
        return move


@tagged("post_install", "-at_install")
class TestControlNumberUnique(ControlNumberCommon):
    def test_sales_series_spans_document_types(self):
        self._document("out_invoice", "00-00000001")
        with self.assertRaises(ValidationError):
            self._document("out_refund", "00-00000001")

    def test_spacing_does_not_dodge_uniqueness(self):
        first = self._document("out_invoice", " 00-00000005 ")
        self.assertEqual(first.l10n_ve_control_number, "00-00000005")
        with self.assertRaises(ValidationError):
            self._document("out_invoice", "00-00000005  ")

    def test_purchase_series_is_per_vendor(self):
        self._document("in_invoice", "00-00000002", self.vendor)
        # Another vendor and the company's own sales use other series.
        self._document("in_invoice", "00-00000002", self.other_vendor)
        self._document("out_invoice", "00-00000002")
        # A contact of the same vendor is the same issuer.
        with self.assertRaises(ValidationError):
            self._document("in_refund", "00-00000002", self.vendor_contact)

    def test_cancelled_document_frees_number(self):
        first = self._document("out_invoice", "00-00000003")
        first.button_cancel()
        second = self._document("out_invoice", "00-00000003")
        # Reviving the cancelled document would duplicate the number.
        with self.assertRaises(ValidationError):
            first.button_draft()
        self.assertEqual(second.state, "draft")


@tagged("post_install", "-at_install")
class TestControlNumberNonVe(ControlNumberCommon):
    country_ref = "base.us"

    def test_other_countries_unconstrained(self):
        self._document("out_invoice", "00-00000004")
        self._document("out_invoice", "00-00000004")
