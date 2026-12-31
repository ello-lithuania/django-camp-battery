from django.template import Context, Template
from django.test import SimpleTestCase

from django_camp_battery.forms import BatteryForm
from django_camp_battery.plan import Load, battery_wh, parse_load, plan

DATA = {"amp_hours": "100", "volts": "12", "usable": "50", "efficiency": "100", "solar": "0"}


class PlanTest(SimpleTestCase):
    def test_parse(self):
        self.assertEqual(parse_load("Fridge:45:8"), Load("Fridge", 45, 8))
        self.assertEqual(parse_load(" LED lamp : 4,5 : 4 : 2 "), Load("LED lamp", 4.5, 4, 2))
        for text in ["", "Fridge", "Fridge:45", ":45:8", " :45:8", "Fridge:-1:8", "Fridge:45:25", "Fridge:45:8:0", "a:1:1:1:1"]:
            with self.assertRaises(ValueError, msg=text):
                parse_load(text)

    def test_plan(self):
        loads = [Load("Fridge", 45, 8), Load("Lamp", 5, 4, 2)]
        result = plan(battery_wh(100, 12, 50), loads)
        self.assertEqual((result.capacity, result.used), (600, 400))
        self.assertEqual(result.days, 1.5)
        self.assertEqual(plan(600, loads, efficiency=80, solar=200).net, 300)
        self.assertIsNone(plan(600, loads, solar=400).days)

    def test_bad_values(self):
        for call in [lambda: battery_wh(0, 12), lambda: battery_wh(1, 12, 101), lambda: plan(1, [], 0), lambda: plan(1, [], 100, -1)]:
            self.assertRaises(ValueError, call)


class FormTest(SimpleTestCase):
    def test_form(self):
        form = BatteryForm({**DATA, "loads": "Fridge:45:8\r\n\r\nLamp:5:4:2"})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.plan.days, 1.5)

    def test_every_bad_line_is_named(self):
        form = BatteryForm({**DATA, "loads": "Fridge\nLamp:5:4\nFan:5:30"})
        self.assertFalse(form.is_valid())
        self.assertEqual([e.split(":")[0] for e in form.errors["loads"]], ["Line 1", "Line 3"])


class TagTest(SimpleTestCase):
    def render(self, args):
        text = "{% load camp_battery %}{% battery_days " + args + " as d %}[{{ d|floatformat }}]"
        return Template(text).render(Context({"wh": 400}))

    def test_tag(self):
        self.assertEqual(self.render("100 12 wh usable=50"), "[1.5]")
        self.assertEqual(self.render("100 12 wh usable=50 efficiency=80 solar=200"), "[2]")
        self.assertEqual(self.render("100 12 wh solar=400"), "[]")
        self.assertEqual(self.render("100 12 missing"), "[]")
