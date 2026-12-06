from odoo import fields, models


class ResCountryState(models.Model):
    _inherit = "res.country.state"

    l10n_ve_cne_code = fields.Char(
        string="CNE Code",
        size=2,
        copy=False,
        help="Code assigned by the National Electoral Council (CNE).",
    )
    l10n_ve_ine_code = fields.Char(
        string="INE Code",
        size=2,
        copy=False,
        help="Code assigned by the National Statistics Institute (INE).",
    )
