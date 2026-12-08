from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    taxpayer_type = fields.Selection(
        related="partner_id.taxpayer_type",
        readonly=False,
    )
    l10n_ve_person_nature = fields.Selection(
        related="partner_id.l10n_ve_person_nature",
    )
    l10n_ve_tax_residence = fields.Selection(
        related="partner_id.l10n_ve_tax_residence",
        readonly=False,
    )
    l10n_ve_person_type = fields.Selection(
        related="partner_id.l10n_ve_person_type",
    )
