# Part of Odoo. See LICENSE file for full copyright and licensing details.

from psycopg2 import IntegrityError

from odoo.tests import TransactionCase, tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestResCountryMunicipality(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.country = cls.env.ref("base.ve")
        cls.state = cls.env.ref("l10n_ve_address.res_country_state_ve_01")

    def test_onchange_name_uppercase(self):
        municipality = self.env["res.country.municipality"].new(
            {
                "country_id": self.country.id,
                "state_id": self.state.id,
                "name": "  test name  ",
            }
        )
        municipality.on_change_state()
        self.assertEqual(municipality.name, "TEST NAME")

    def test_constraint_unique_municipality_name(self):
        self.env["res.country.municipality"].sudo().create(
            {
                "name": "UNIQUE MUN",
                "code": "UM1",
                "country_id": self.country.id,
                "state_id": self.state.id,
            }
        )
        with (
            self.assertRaises(IntegrityError),
            mute_logger("odoo.sql_db"),
            self.env.cr.savepoint(),
        ):
            self.env["res.country.municipality"].sudo().create(
                {
                    "name": "UNIQUE MUN",
                    "code": "UM2",
                    "country_id": self.country.id,
                    "state_id": self.state.id,
                }
            )
            self.env.flush_all()

    def test_constraint_unique_municipality_code(self):
        self.env["res.country.municipality"].sudo().create(
            {
                "name": "UNIQUE CODE 1",
                "code": "UC",
                "country_id": self.country.id,
                "state_id": self.state.id,
            }
        )
        with (
            self.assertRaises(IntegrityError),
            mute_logger("odoo.sql_db"),
            self.env.cr.savepoint(),
        ):
            self.env["res.country.municipality"].sudo().create(
                {
                    "name": "UNIQUE CODE 2",
                    "code": "UC",
                    "country_id": self.country.id,
                    "state_id": self.state.id,
                }
            )
            self.env.flush_all()
