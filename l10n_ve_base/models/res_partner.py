from odoo import api, fields, models

VE_RIF_KINDS = frozenset("VEJCPG")

L10N_VE_TAXPAYER_TYPE_SELECTION = [
    ("ordinary", "Ordinary"),
    ("formal", "Formal"),
    ("special", "Special"),
]

L10N_VE_PERSON_NATURE_SELECTION = [
    ("natural", "Natural Person"),
    ("legal", "Legal Entity"),
]

L10N_VE_PERSON_TYPE_SELECTION = [
    ("pnr", "Natural - Resident"),
    ("pnnr", "Natural - Non-resident"),
    ("pjd", "Legal - Domiciled"),
    ("pjnd", "Legal - Non-domiciled"),
]

L10N_VE_TAX_RESIDENCE_SELECTION = [
    ("resident", "Resident / Domiciled"),
    ("non_resident", "Non-resident / Non-domiciled"),
]


class ResPartner(models.Model):
    _inherit = "res.partner"

    taxpayer_type = fields.Selection(
        L10N_VE_TAXPAYER_TYPE_SELECTION,
    )
    l10n_ve_person_nature = fields.Selection(
        L10N_VE_PERSON_NATURE_SELECTION,
        string="Person Nature",
        compute="_compute_l10n_ve_person_nature",
        store=True,
        precompute=True,
    )
    l10n_ve_tax_residence = fields.Selection(
        L10N_VE_TAX_RESIDENCE_SELECTION,
        string="Tax Residence",
        help=(
            "Residence (natural persons) or domicile (legal entities) of the "
            "contact for Venezuelan taxes."
        ),
    )
    l10n_ve_person_type = fields.Selection(
        L10N_VE_PERSON_TYPE_SELECTION,
        string="Person Type",
        compute="_compute_l10n_ve_person_type",
        store=True,
        precompute=True,
    )

    @api.model
    def _commercial_fields(self):
        return super()._commercial_fields() + [
            "taxpayer_type",
            "l10n_ve_tax_residence",
        ]

    @api.model
    def _l10n_ve_rif_kind_from_vat(self, vat):
        """Return the first letter of the RIF, if it is a known kind."""
        vat = (vat or "").strip()
        if not vat:
            return False
        kind = vat[0].upper()
        return kind if kind in VE_RIF_KINDS else False

    def _l10n_ve_derive_person_nature(self):
        self.ensure_one()
        kind = self._l10n_ve_rif_kind_from_vat(self.vat)
        if kind in ("V", "E", "P"):
            return "natural"
        if kind in ("J", "G", "C"):
            return "legal"
        return "legal" if self.is_company else "natural"

    @api.depends("vat", "is_company")
    def _compute_l10n_ve_person_nature(self):
        for partner in self:
            partner.l10n_ve_person_nature = partner._l10n_ve_derive_person_nature()

    @api.depends("l10n_ve_person_nature", "l10n_ve_tax_residence")
    def _compute_l10n_ve_person_type(self):
        for partner in self:
            residence = partner.l10n_ve_tax_residence
            if not residence:
                partner.l10n_ve_person_type = False
            elif partner.l10n_ve_person_nature == "legal":
                partner.l10n_ve_person_type = (
                    "pjd" if residence == "resident" else "pjnd"
                )
            else:
                partner.l10n_ve_person_type = (
                    "pnr" if residence == "resident" else "pnnr"
                )
