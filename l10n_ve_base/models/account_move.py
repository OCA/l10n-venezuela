from datetime import timezone

from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    l10n_ve_invoice_date = fields.Datetime(
        string="Document Date",
        copy=False,
        tracking=True,
        help=(
            "Contingency: enter it before posting. Digital invoicing: "
            "synchronization date with the print shop. Fiscal machine: date "
            "the document was printed. If empty, it is set from the invoice "
            "date on posting."
        ),
    )
    l10n_ve_control_number = fields.Char(
        string="Control Number",
        copy=False,
        store=True,
        tracking=True,
    )
    l10n_ve_serial_number = fields.Char(
        string="Fiscal Machine Serial",
        copy=False,
        tracking=True,
        help="Serial number of the fiscal machine",
    )
    l10n_ve_invoice_number = fields.Char(
        string="Fiscal Invoice Number",
        copy=False,
        tracking=True,
        help="Invoice number from the fiscal machine",
    )
    l10n_ve_report_z = fields.Char(
        string="Report Z Number",
        copy=False,
        tracking=True,
        help="Report Z number from the fiscal machine",
    )
    l10n_ve_on_behalf_of_third_party = fields.Boolean(
        string="Third-Party Indicator",
        compute="_compute_l10n_ve_on_behalf_of_third_party",
        store=True,
        copy=False,
        help=(
            "True if there is a contact in On Behalf of Third Party on customer "
            "invoices. According to Art. 11 PA00071, those transactions must be "
            "identified as third-party operations."
        ),
    )
    l10n_ve_third_party_partner_id = fields.Many2one(
        "res.partner",
        string="On Behalf of Third Party",
        copy=False,
        ondelete="restrict",
    )
    l10n_ve_journal_emission_medium = fields.Selection(
        related="journal_id.l10n_ve_emission_medium",
        string="Emission Medium (Journal)",
        readonly=True,
    )
    l10n_ve_journal_third_party_invoicing = fields.Boolean(
        related="journal_id.l10n_ve_third_party_invoicing",
        string="Third-Party Invoicing (Journal)",
        readonly=True,
    )

    @api.depends("l10n_ve_third_party_partner_id", "move_type")
    def _compute_l10n_ve_on_behalf_of_third_party(self):
        """Marca documentos emitidos por cuenta de terceros.

        Notes
        -----
        Art. 10 Decreto con Rango, Valor y Fuerza de Ley del IVA.
        Art. 11 y Art. 32 PA SNAT/2011/0071: operaciones por cuenta de terceros.
        """

        for move in self:
            move.l10n_ve_on_behalf_of_third_party = bool(
                move.l10n_ve_third_party_partner_id
                and move.move_type in ("out_invoice", "out_refund")
            )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._l10n_ve_sync_invoice_date()
        return records

    def write(self, vals):
        res = super().write(vals)
        if "l10n_ve_invoice_date" in vals:
            self._l10n_ve_sync_invoice_date()
        return res

    def _post(self, soft=True):
        self._l10n_ve_sync_invoice_date()
        res = super()._post(soft=soft)
        self._l10n_ve_fill_document_datetime()
        return res

    def _l10n_ve_sync_invoice_date(self):
        """Set the invoice date from the document datetime on draft documents."""
        if self.env.context.get("install_mode"):
            return
        for move in self:
            if (
                move.state == "draft"
                and move.move_type in ("out_invoice", "out_refund")
                and move.l10n_ve_invoice_date
            ):
                move.invoice_date = fields.Datetime.context_timestamp(
                    move, move.l10n_ve_invoice_date
                ).date()

    def _l10n_ve_fill_document_datetime(self):
        """Fill the document datetime from the invoice date on posted documents."""
        if self.env.context.get("install_mode"):
            return
        for move in self:
            if (
                move.state == "posted"
                and move.move_type in ("out_invoice", "out_refund")
                and move.country_code == "VE"
                and not move.l10n_ve_invoice_date
            ):
                move.l10n_ve_invoice_date = move._l10n_ve_document_datetime()

    def _l10n_ve_document_datetime(self):
        """Return the current time on the invoice date, in UTC."""
        self.ensure_one()
        now = fields.Datetime.context_timestamp(self, fields.Datetime.now())
        if self.invoice_date:
            now = now.replace(
                year=self.invoice_date.year,
                month=self.invoice_date.month,
                day=self.invoice_date.day,
            )
        return now.astimezone(timezone.utc).replace(tzinfo=None)
