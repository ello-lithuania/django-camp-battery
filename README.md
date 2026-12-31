# Camp battery planner for Django

A form, a form field and a template tag that show how many days a battery runs camping appliances.

Documentation: <https://aktyviam.lt/django-camp-battery/>

Tests run on Django 4.2, 5.2, 6.0 and 6.1.

## Install

```sh
pip install git+https://github.com/ello-lithuania/django-camp-battery.git
```

Add `"django_camp_battery"` to `INSTALLED_APPS`.

## Form

```python
from django_camp_battery.forms import BatteryForm

def battery(request):
    form = BatteryForm(request.GET or None)
    result = form.plan if form.is_valid() else None
    return render(request, "battery.html", {"form": form, "result": result})
```

```django
{% if result.days %}{{ result.days|floatformat }} days{% elif result %}Solar covers everything{% endif %}
```

Visitors list appliances one per line as `name:watts:hours a day` with an optional `:quantity`:

```
Fridge:45:8
Lamp:5:4:2
```

With a 100 Ah 12 V battery used to 50 % this is 600 Wh for 400 Wh a day, so 1.5 days. If a line cannot be read, the form names that line.

The field is also usable on its own: `django_camp_battery.forms.LoadsField` cleans to a list of `Load` objects.

## Template tag

```django
{% load camp_battery %}
{% battery_days 100 12 400 usable=50 as days %}{{ days|floatformat }} days
```

The arguments are Ah, V and Wh used a day, then optional `usable` %, `efficiency` % and `solar` Wh a day. The tag prints nothing if a value is missing or the battery never runs out.

## Python

`django_camp_battery.plan` has `parse_load`, `battery_wh` and `plan`.

## Good to know

A compressor fridge does not run all the time, so enter the hours it really runs. Batteries give less in the cold, and the package does not correct for that.

## Author

Made for the Lithuanian camping and outdoor shop [aktyviam.lt](https://aktyviam.lt/), written with the help of AI (Claude).

## License

MIT
