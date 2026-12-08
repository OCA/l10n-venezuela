# Copyright 2026 BWEALTHICS LLC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import date, datetime

from odoo import Command, fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class ControlDataCommon(AccountTestInvoicingCommon):
    country_ref = "base.ve"
    medium = "digital"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        country = cls.env.ref(cls.country_ref)
        cls.env.company.write(
            {"country_id": country.id, "account_fiscal_country_id": country.id}
        )
        cls.journal = cls.company_data["default_journal_sale"]
        cls.journal.l10n_ve_emission_medium = cls.medium
        cls.customer = cls.env["res.partner"].create(
            {"name": "Customer", "vat": "J-98765432-4"}
        )

    def _invoice(self, medium=None, post=False):
        self.journal.l10n_ve_emission_medium = medium or self.medium
        # Not init_invoice: its Form cannot evaluate the base view modifier
        # "journal_id.l10n_ve_third_party_invoicing" on digital journals.
        move = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.customer.id,
                "journal_id": self.journal.id,
                "invoice_date": fields.Date.to_date("2026-01-15"),
                "invoice_line_ids": [
                    Command.create({"name": "Line", "price_unit": 100.0, "tax_ids": []})
                ],
            }
        )
        if post:
            move.action_post()
        return move


@tagged("post_install", "-at_install")
class TestControlData(ControlDataCommon):
    def test_assign_once_and_retry(self):
        move = self._invoice(post=True)
        synced = datetime(2026, 1, 15, 14, 30)
        self.assertTrue(move._l10n_ve_assign_control_data(" 00-00000101 ", synced))
        self.assertEqual(move.l10n_ve_control_number, "00-00000101")
        self.assertEqual(move.l10n_ve_invoice_date, synced)
        self.assertTrue(move.l10n_ve_control_received)
        # Connector retry: same number, nothing changes.
        self.assertTrue(move._l10n_ve_assign_control_data("00-00000101"))
        with self.assertRaises(UserError):
            move._l10n_ve_assign_control_data("00-00000102")
        self.assertEqual(move.l10n_ve_control_number, "00-00000101")

    def test_assign_bare_date_keeps_local_day(self):
        move = self._invoice(post=True)
        move._l10n_ve_assign_control_data("00-00000111", date(2026, 1, 16))
        local = fields.Datetime.context_timestamp(move, move.l10n_ve_invoice_date)
        self.assertEqual(local.date(), date(2026, 1, 16))

    def test_assign_rejected_on_wrong_document(self):
        draft = self._invoice()
        contingency = self._invoice("contingency", post=True)
        for move in (draft, contingency):
            with self.subTest(move=move.display_name), self.assertRaises(UserError):
                move._l10n_ve_assign_control_data("00-00000201")
        with self.assertRaises(UserError):
            self._invoice(post=True)._l10n_ve_assign_control_data(" ")

    def test_number_cannot_be_typed(self):
        draft = self._invoice()
        posted = self._invoice(post=True)
        for move in (draft, posted):
            with self.subTest(state=move.state), self.assertRaises(UserError):
                # A context key must not open the lock.
                move.with_context(l10n_ve_allow_nro_ctrl=True).write(
                    {"l10n_ve_control_number": "00-00000301"}
                )
        with self.assertRaises(UserError):
            self.env["account.move"].create(
                {
                    "move_type": "out_invoice",
                    "partner_id": self.customer.id,
                    "journal_id": self.journal.id,
                    "l10n_ve_control_number": "00-00000302",
                }
            )

    def test_journal_switch_cannot_smuggle_number(self):
        received = self.env["account.journal"].create(
            {
                "name": "Received sales",
                "code": "VDCD",
                "type": "sale",
                "l10n_ve_emission_medium": self.medium,
            }
        )
        move = self._invoice("contingency")
        move.l10n_ve_control_number = "00-00000401"
        with self.assertRaises(UserError):
            move.journal_id = received

    def test_journal_medium_switch_blocked_by_typed_number(self):
        move = self._invoice("contingency")
        move.l10n_ve_control_number = "00-00000411"
        with self.assertRaises(UserError):
            self.journal.l10n_ve_emission_medium = self.medium
        self.assertEqual(self.journal.l10n_ve_emission_medium, "contingency")

    def test_post_rejects_number_written_past_the_orm(self):
        move = self._invoice()
        self.env.cr.execute(
            "UPDATE account_move SET l10n_ve_control_number = %s WHERE id = %s",
            ("00-00000421", move.id),
        )
        move.invalidate_recordset(["l10n_ve_control_number"])
        with self.assertRaises(UserError):
            move.action_post()
        self.assertEqual(move.state, "draft")

    def test_received_marker_not_writable(self):
        move = self._invoice(post=True)
        with self.assertRaises(UserError):
            move.write({"l10n_ve_control_received": True})
        with self.assertRaises(UserError):
            self.env["account.move"].create(
                {"move_type": "out_invoice", "l10n_ve_control_received": True}
            )
        self.assertFalse(move.l10n_ve_control_received)

    def test_reset_to_draft_keeps_received_data(self):
        move = self._invoice(post=True)
        move._l10n_ve_assign_control_data("00-00000501")
        move.button_draft()
        for vals in (
            {"l10n_ve_control_number": "00-00000502"},
            {"l10n_ve_control_number": False},
            {"l10n_ve_invoice_date": datetime(2026, 1, 20)},
            {"journal_id": self.company_data["default_journal_misc"].id},
        ):
            with self.subTest(vals=vals), self.assertRaises(UserError):
                move.write(vals)
        # Changing the journal medium does not release the number either.
        self.journal.l10n_ve_emission_medium = "contingency"
        with self.assertRaises(UserError):
            move.l10n_ve_control_number = "00-00000503"
        move.action_post()
        self.assertEqual(move.l10n_ve_control_number, "00-00000501")

    def test_contingency_number_editable(self):
        move = self._invoice("contingency")
        move.l10n_ve_control_number = "00-00000601"
        move.l10n_ve_control_number = "00-00000602"
        move.action_post()
        self.assertEqual(move.l10n_ve_control_number, "00-00000602")
        self.assertFalse(move.l10n_ve_control_received)

    def test_assign_strips_before_uniqueness(self):
        contingency = self.env["account.journal"].create(
            {
                "name": "Contingency sales",
                "code": "VCCD",
                "type": "sale",
                "l10n_ve_emission_medium": "contingency",
            }
        )
        self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.customer.id,
                "journal_id": contingency.id,
                "l10n_ve_control_number": "00-00000801",
            }
        )
        move = self._invoice(post=True)
        with self.assertRaises(ValidationError):
            move._l10n_ve_assign_control_data(" 00-00000801 ")

    def test_form_never_requires_typing_the_number(self):
        move = self._invoice()
        # A third party made l10n_ve_base require the fiscal machine number.
        move.l10n_ve_third_party_partner_id = self.partner_a
        form = Form(move)
        self.assertTrue(form._get_modifier("l10n_ve_control_number", "readonly"))
        self.assertFalse(form._get_modifier("l10n_ve_control_number", "required"))
        self.assertFalse(form._get_modifier("l10n_ve_control_received", "invisible"))
        self.assertTrue(form._get_modifier("l10n_ve_control_received", "readonly"))
        move.journal_id.l10n_ve_emission_medium = "contingency"
        form = Form(move)
        self.assertFalse(form._get_modifier("l10n_ve_control_number", "readonly"))
        self.assertTrue(form._get_modifier("l10n_ve_control_received", "invisible"))


@tagged("post_install", "-at_install")
class TestControlDataFiscalMachine(TestControlData):
    # The Odoo test loader only runs inherited test methods with this flag.
    allow_inherited_tests_method = True
    medium = "fiscal_machine"


@tagged("post_install", "-at_install")
class TestControlDataNonVe(ControlDataCommon):
    country_ref = "base.us"

    def test_other_countries_unaffected(self):
        move = self._invoice()
        move.l10n_ve_control_number = "00-00000701"
        move.action_post()
        with self.assertRaises(UserError):
            move._l10n_ve_assign_control_data("00-00000702")
