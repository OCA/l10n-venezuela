# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestResPartner(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.state = cls.env.ref("l10n_ve_address.res_country_state_ve_01")
        cls.municipality = cls.env.ref(
            "l10n_ve_address.res_country_municipality_ve_01_01"
        )
        cls.parish = cls.env["res.country.parish"].search(
            [("municipality_id", "=", cls.municipality.id)], limit=1
        )

    def test_preloaded_data(self):
        self.assertEqual(self.state.country_id, self.env.ref("base.ve"))
        self.assertIn(self.state, self.municipality.state_id)
        self.assertTrue(self.parish)
        self.assertEqual(self.state.code, "01")
        self.assertEqual(self.state.l10n_ve_cne_code, "01")
        self.assertEqual(self.municipality.code, "01")
        self.assertEqual(self.municipality.l10n_ve_cne_code, "01")
        self.assertEqual(self.parish.code, "01")
        self.assertEqual(self.parish.l10n_ve_cne_code, "01")

    def test_territory_counts(self):
        ve = self.env.ref("base.ve")
        self.assertEqual(
            self.env["res.country.state"].search_count([("country_id", "=", ve.id)]),
            24,
        )
        self.assertEqual(self.env["res.country.municipality"].search_count([]), 335)
        self.assertEqual(self.env["res.country.parish"].search_count([]), 1125)

    def test_la_guaira_codes(self):
        state = self.env.ref("l10n_ve_address.res_country_state_ve_24")
        self.assertEqual(state.name, "La Guaira")
        self.assertEqual(state.code, "24")
        self.assertEqual(state.l10n_ve_cne_code, "24")

    def test_municipality_state_is_many2one(self):
        field = self.env["res.country.municipality"]._fields["state_id"]
        self.assertEqual(field.type, "many2one")
        self.assertEqual(field.ondelete, "restrict")

    def test_address_fields(self):
        address_fields = self.env["res.partner"]._address_fields()
        self.assertIn("municipality_id", address_fields)
        self.assertIn("parish_id", address_fields)

    def test_child_contact_syncs_territory(self):
        company = self.env["res.partner"].create(
            {
                "name": "Test Company",
                "is_company": True,
                "country_id": self.env.ref("base.ve").id,
                "state_id": self.state.id,
                "municipality_id": self.municipality.id,
                "parish_id": self.parish.id,
            }
        )
        contact = self.env["res.partner"].create(
            {
                "name": "Test Contact",
                "parent_id": company.id,
                "type": "contact",
            }
        )
        self.assertEqual(contact.municipality_id, self.municipality)
        self.assertEqual(contact.parish_id, self.parish)

    def test_onchange_municipality_clears_parish(self):
        partner = self.env["res.partner"].new(
            {
                "name": "Test",
                "municipality_id": self.municipality.id,
                "parish_id": self.parish.id,
            }
        )
        partner._onchange_municipality_id()
        self.assertFalse(partner.parish_id)

    def test_onchange_state_clears_municipality_and_parish(self):
        partner = self.env["res.partner"].new(
            {
                "name": "Test",
                "state_id": self.state.id,
                "municipality_id": self.municipality.id,
                "parish_id": self.parish.id,
            }
        )
        partner._onchange_state_id()
        self.assertFalse(partner.municipality_id)
        self.assertFalse(partner.parish_id)
