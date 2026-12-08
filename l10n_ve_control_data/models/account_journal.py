# Copyright 2026 BWEALTHICS LLC
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models
from odoo.exceptions import UserError

from .account_move import RECEIVED_MEDIUMS


class AccountJournal(models.Model):
    _inherit = "account.journal"

    def write(self, vals):
        # The lock follows the journal medium, so switching it to or from a
        # received medium must not turn typed numbers into "received" ones
        # or release them. Simpler than a medium snapshot on every move.
        if "l10n_ve_emission_medium" in vals:
            new = vals["l10n_ve_emission_medium"] in RECEIVED_MEDIUMS
            switched = self.filtered(
                lambda j: (j.l10n_ve_emission_medium in RECEIVED_MEDIUMS) != new
            )
            # sudo: record rules must not hide a document from the check.
            if switched and self.env["account.move"].sudo().search_count(
                [
                    ("journal_id", "in", switched.ids),
                    ("l10n_ve_control_number", "!=", False),
                    ("l10n_ve_control_received", "=", False),
                ],
                limit=1,
            ):
                raise UserError(
                    self.env._(
                        "The emission medium cannot be switched to or from "
                        "digital invoicing or fiscal machine while the "
                        "journal has documents with a typed Control Number. "
                        "Use a new journal."
                    )
                )
        return super().write(vals)
