from odoo import fields, models


class ResCountryParish(models.Model):
    _name = "res.country.parish"
    _description = "Parish"

    name = fields.Char(required=True)
    code = fields.Char(required=True)
    municipality_id = fields.Many2one(
        "res.country.municipality", string="Municipality", required=True
    )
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
