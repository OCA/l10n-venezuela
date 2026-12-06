from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestChartTemplateVe(TransactionCase):
    def test_template_is_registered_in_base(self):
        tpl = self.env["account.chart.template"]
        self.assertIn("ve_ven_nif", tpl._template_register)
        mapping = tpl._get_chart_template_mapping()
        self.assertEqual(mapping["ve_ven_nif"]["module"], "l10n_ve_base")

    def test_template_data(self):
        tpl = self.env["account.chart.template"]
        data = tpl._get_chart_template_data("ve_ven_nif")

        self.assertEqual(data["template_data"]["code_digits"], "7")
        self.assertEqual(
            data["template_data"]["property_account_receivable_id"],
            "account_vennif_1101001",
        )
        self.assertIn("account_vennif_1101001", data["account.account"])
        self.assertNotIn("account_vennif_1014001", data["account.account"])
        self.assertNotIn("account_vennif_1014016", data["account.account"])
        self.assertNotIn("account_vennif_1014017", data["account.account"])
        self.assertIn("account_vennif_1102005", data["account.account"])
        self.assertNotIn("account_vennif_1014019", data["account.account"])
        self.assertIn("account_vennif_1206001", data["account.account"])
        self.assertIn("account_vennif_1201002", data["account.account"])
        self.assertIn("account_vennif_1201003", data["account.account"])
        self.assertIn("account_vennif_1702001", data["account.account"])
        self.assertIn("account_vennif_2109001", data["account.account"])
        self.assertIn("account_vennif_2203001", data["account.account"])
        self.assertIn("account_vennif_2204001", data["account.account"])
        self.assertIn("account_vennif_4301007", data["account.account"])
        self.assertIn("account_vennif_6501008", data["account.account"])
        self.assertIn("account_group_1", data["account.group"])
        self.assertIn("tax1sale", data["account.tax"])
        self.assertIn("tax_group_exempt", data["account.tax.group"])
        self.assertEqual(
            data["account.tax"]["tax0sale"]["tax_group_id"],
            "tax_group_exempt",
        )
        self.assertEqual(
            data["account.tax"]["tax_export_sale"]["tax_group_id"],
            "tax_group_iva_0",
        )
        self.assertIn("fiscal_position_puerto_libre", data["account.fiscal.position"])
        self.assertEqual(
            data["account.tax"]["tax0sale"]["fiscal_position_ids"],
            "fiscal_position_puerto_libre",
        )
        self.assertEqual(
            data["account.tax"]["tax_export_sale"]["original_tax_ids"],
            "tax1sale,tax2sale,tax3sale,tax0sale",
        )

        company_data = data["res.company"][self.env.company.id]
        self.assertEqual(company_data["account_sale_tax_id"], "tax1sale")
        self.assertEqual(
            company_data["account_journal_suspense_account_id"],
            "account_vennif_1012001",
        )
