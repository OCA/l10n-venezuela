from odoo import fields, models


class AccountJournal(models.Model):
    _inherit = "account.journal"

    l10n_ve_emission_medium = fields.Selection(
        selection=[
            ("contingency", "Contingency"),
            ("fiscal_machine", "Fiscal machine"),
            ("digital", "Digital invoicing"),
        ],
        string="Emission Medium",
        copy=False,
        help=(
            "Contingency: does not use the book; the control number is entered "
            "on the invoice before posting. Fiscal machine and digital "
            "invoicing: they do not generate the book correlative "
            "automatically either; the control number must be entered "
            "manually before posting."
        ),
    )
    l10n_ve_third_party_invoicing = fields.Boolean(
        string="Third-Party Invoicing",
        copy=False,
        help="Allow issuing invoices on behalf of third parties from this journal.",
    )
