# Part of Odoo. See LICENSE file for full copyright and licensing details.
from odoo import models

from odoo.addons.account.models.chart_template import template


class AccountChartTemplate(models.AbstractModel):
    _inherit = "account.chart.template"

    @template("ve_ven_nif")
    def _get_ve_ven_nif_template_data(self):
        return {
            "name": "VEN-NIF",
            "code_digits": "7",
            "property_account_receivable_id": "account_vennif_1101001",
            "property_account_payable_id": "account_vennif_2101001",
            "property_account_expense_categ_id": "account_vennif_5101001",
            "property_account_income_categ_id": "account_vennif_4101001",
        }

    @template("ve_ven_nif", "res.company")
    def _get_ve_ven_nif_res_company(self):
        return {
            self.env.company.id: {
                "account_fiscal_country_id": "base.ve",
                "bank_account_code_prefix": "1014",
                "cash_account_code_prefix": "1015",
                "transfer_account_code_prefix": "1013",
                "transfer_account_id": "account_vennif_1013001",
                "account_default_pos_receivable_account_id": ("account_vennif_1101002"),
                "income_currency_exchange_account_id": "account_vennif_4301001",
                "expense_currency_exchange_account_id": "account_vennif_6501004",
                "account_journal_suspense_account_id": "account_vennif_1012001",
                "account_journal_payment_debit_account_id": ("account_vennif_1012002"),
                "account_journal_payment_credit_account_id": ("account_vennif_1012003"),
                "account_journal_early_pay_discount_gain_account_id": (
                    "account_vennif_4301004"
                ),
                "account_journal_early_pay_discount_loss_account_id": (
                    "account_vennif_6501006"
                ),
                "default_cash_difference_income_account_id": ("account_vennif_4301003"),
                "default_cash_difference_expense_account_id": (
                    "account_vennif_6501005"
                ),
                "expense_account_id": "account_vennif_5101001",
                "income_account_id": "account_vennif_4101001",
                "account_stock_journal_id": "inventory_valuation",
                "account_stock_valuation_id": "account_vennif_1201001",
                "account_sale_tax_id": "tax1sale",
                "account_purchase_tax_id": "tax1purchase",
            },
        }

    @template("ve_ven_nif", "account.account")
    def _get_ve_ven_nif_account_account(self):
        return {
            "account_vennif_1201001": {
                "account_stock_variation_id": "account_vennif_5101001",
            },
        }
