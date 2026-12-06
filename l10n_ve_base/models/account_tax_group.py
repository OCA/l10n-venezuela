from odoo import fields, models

ALIQUOT_TYPE_SELECTION = [
    ("exempt", "E - Exempt"),
    ("general", "G - General"),
    ("reduced", "R - Reduced"),
    ("extend", "A - Extended"),
]


class AccountTaxGroup(models.Model):
    _inherit = "account.tax.group"

    l10n_ve_aliquot_type = fields.Selection(
        selection=ALIQUOT_TYPE_SELECTION,
        string="SENIAT Rate Type",
    )
