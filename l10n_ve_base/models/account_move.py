from datetime import timezone

from odoo import api, fields, models
from odoo.exceptions import ValidationError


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
    l10n_ve_third_party_partner_id = fields.Many2one(
        "res.partner",
        string="On Behalf of Third Party",
        copy=False,
        ondelete="restrict",
        check_company=True,
    )
    l10n_ve_journal_emission_medium = fields.Selection(
        related="journal_id.l10n_ve_emission_medium",
        string="Emission Medium (Journal)",
        readonly=True,
    )

    @api.constrains(
        "l10n_ve_control_number", "partner_id", "move_type", "company_id", "state"
    )
    def _check_l10n_ve_control_number_unique(self):
        for move in self:
            if (
                move.country_code != "VE"
                or not move.is_invoice(include_receipts=True)
                or not move.l10n_ve_control_number
            ):
                continue
            # sudo: record rules (e.g. salesmen restricted to their own
            # documents) would hide the duplicate; the domain keeps the
            # search inside the issuer's company.
            if self.sudo().search_count(
                move._l10n_ve_control_number_issuer_domain(), limit=1
            ):
                raise ValidationError(
                    self.env._(
                        "Control Number %s is already used by another "
                        "document of the same issuer.",
                        move.l10n_ve_control_number,
                    )
                )

    def _l10n_ve_control_number_issuer_domain(self):
        """Documents sharing the control number series of this document.

        The series covers invoices, credit and debit notes of one issuer:
        the company for sales documents, the supplier (commercial partner,
        so all its contacts count as one issuer) for purchase documents.
        """
        self.ensure_one()
        domain = [
            ("id", "!=", self.id),
            ("company_id", "=", self.company_id.id),
            ("l10n_ve_control_number", "=", self.l10n_ve_control_number),
            ("state", "!=", "cancel"),
        ]
        if self.is_sale_document(include_receipts=True):
            return domain + [
                ("move_type", "in", self.get_sale_types(include_receipts=True))
            ]
        return domain + [
            ("move_type", "in", self.get_purchase_types(include_receipts=True)),
            ("commercial_partner_id", "=", self.commercial_partner_id.id),
        ]

    @api.model
    def _l10n_ve_strip_control_number(self, vals):
        """Strip the control number so spacing cannot dodge uniqueness."""
        number = vals.get("l10n_ve_control_number")
        if isinstance(number, str):
            vals = dict(vals, l10n_ve_control_number=number.strip() or False)
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [self._l10n_ve_strip_control_number(v) for v in vals_list]
        records = super().create(vals_list)
        records._l10n_ve_sync_invoice_date()
        return records

    def write(self, vals):
        vals = self._l10n_ve_strip_control_number(vals)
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
