from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .plan import battery_wh, parse_load, plan


class LoadsField(forms.CharField):
    """A text area with one appliance per line. Cleans to a list of Load objects."""

    widget = forms.Textarea

    def clean(self, value):
        loads, errors = [], []
        for number, line in enumerate(super().clean(value).splitlines(), 1):
            if not line.strip():
                continue
            try:
                loads.append(parse_load(line))
            except ValueError as error:
                errors.append(
                    ValidationError(_("Line %(line)d: %(error)s"), code="load", params={"line": number, "error": error})
                )
        if errors:
            raise ValidationError(errors)
        return loads


class BatteryForm(forms.Form):
    """After is_valid(), form.plan has the used, net and days values."""

    amp_hours = forms.FloatField(label=_("Battery, Ah"), min_value=0.1, max_value=100000)
    volts = forms.FloatField(label=_("Voltage, V"), initial=12, min_value=1, max_value=1000)
    usable = forms.FloatField(label=_("Usable share, %"), initial=100, min_value=1, max_value=100)
    efficiency = forms.FloatField(label=_("Efficiency, %"), initial=100, min_value=1, max_value=100)
    solar = forms.FloatField(label=_("Solar, Wh a day"), initial=0, min_value=0, max_value=1000000)
    loads = LoadsField(label=_("Appliances"), help_text=_("One per line: name:watts:hours a day:quantity"))

    @property
    def plan(self):
        data = self.cleaned_data
        capacity = battery_wh(data["amp_hours"], data["volts"], data["usable"])
        return plan(capacity, data["loads"], data["efficiency"], data["solar"])
