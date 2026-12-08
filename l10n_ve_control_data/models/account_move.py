# Copyright 2026 BWEALTHICS LLC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import date, datetime, timezone

from odoo import api, fields, models
from odoo.exceptions import UserError

# Emission media whose control number is assigned after posting by the
# medium itself (the digital printing house or the fiscal machine) and
# delivered by a connector, never typed. Contingency (pre-printed forms)
# stays editable by hand.
RECEIVED_MEDIUMS = ("digital", "fiscal_machine")


class AccountMove(models.Model):
    _inherit = "account.move"

    l10n_ve_control_received = fields.Boolean(
        string="Control Number Received",
        readonly=True,
        copy=False,
        help="Set when the digital printing house or the fiscal machine "
        "delivered the control number through its connector.",
    )

    def _l10n_ve_receives_control_number(self):
        """Whether the control number of this document comes from its medium."""
        self.ensure_one()
        return (
            self.country_code == "VE"
            and self.is_sale_document(include_receipts=True)
            and self.l10n_ve_journal_emission_medium in RECEIVED_MEDIUMS
        )

    def _l10n_ve_raise_control_locked(self):
        raise UserError(
            self.env._(
                "The Control Number of %s is assigned by its emission medium "
                "(digital printing house or fiscal machine): it cannot be "
                "typed or changed, nor can its document date or journal once "
                "received.",
                self.display_name,
            )
        )

    def _l10n_ve_check_control_source(self):
        for move in self:
            if (
                move.l10n_ve_control_number
                and not move.l10n_ve_control_received
                and move._l10n_ve_receives_control_number()
            ):
                move._l10n_ve_raise_control_locked()

    def _l10n_ve_assign_control_data(self, control_number, document_datetime=None):
        """Receive the control number assigned by the emission medium.

        Entry point for connector modules. The number is written once on a
        posted document and never replaced; the same number again is a
        no-op so connectors can retry.
        """
        self.ensure_one()
        control_number = (control_number or "").strip()
        if not control_number:
            raise UserError(self.env._("A Control Number is required."))
        if self.state != "posted" or not self._l10n_ve_receives_control_number():
            raise UserError(
                self.env._(
                    "Control data can only be received on posted Venezuelan "
                    "customer documents of a digital invoicing or fiscal "
                    "machine journal."
                )
            )
        if self.l10n_ve_control_number == control_number:
            return True
        if self.l10n_ve_control_number:
            raise UserError(
                self.env._(
                    "%(document)s already has Control Number %(number)s.",
                    document=self.display_name,
                    number=self.l10n_ve_control_number,
                )
            )
        vals = {
            "l10n_ve_control_number": control_number,
            "l10n_ve_control_received": True,
        }
        if type(document_datetime) is date:
            # A bare date is a local day: stored at midnight UTC it would
            # show the day before in Venezuela. Use the current local time
            # on that day, as l10n_ve_base does when posting.
            local = fields.Datetime.context_timestamp(self, datetime.now()).replace(
                year=document_datetime.year,
                month=document_datetime.month,
                day=document_datetime.day,
            )
            document_datetime = local.astimezone(timezone.utc).replace(tzinfo=None)
        if document_datetime:
            vals["l10n_ve_invoice_date"] = document_datetime
        # super() skips the lock of this module's write() and keeps every
        # other check (the control number uniqueness, where installed). No
        # context key opens this path: any RPC client could send one.
        super().write(vals)
        return True

    @api.model_create_multi
    def create(self, vals_list):
        if any("l10n_ve_control_received" in vals for vals in vals_list):
            raise UserError(
                self.env._("Only the connector can mark control data as received.")
            )
        moves = super().create(vals_list)
        moves._l10n_ve_check_control_source()
        return moves

    def write(self, vals):
        if "l10n_ve_control_received" in vals:
            raise UserError(
                self.env._("Only the connector can mark control data as received.")
            )
        # Fields that decide whether the number must come from the medium.
        source = {"l10n_ve_control_number", "journal_id", "move_type", "company_id"}
        if (source | {"l10n_ve_invoice_date"}) & set(vals):
            for move in self.filtered("l10n_ve_control_received"):
                move._l10n_ve_raise_control_locked()
        res = super().write(vals)
        if source & set(vals):
            self._l10n_ve_check_control_source()
        return res

    def _post(self, soft=True):
        # Last gate for any path that skipped write(), e.g. SQL imports.
        self._l10n_ve_check_control_source()
        return super()._post(soft=soft)
