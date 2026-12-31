from django import template

from ..plan import battery_wh, plan

register = template.Library()


@register.simple_tag
def battery_days(amp_hours, volts, wh_a_day, usable=100, efficiency=100, solar=0):
    """Days a battery lasts, or an empty string if it cannot be worked out or never runs out."""
    try:
        numbers = [float(v) for v in (amp_hours, volts, usable, wh_a_day, efficiency, solar)]
        capacity = battery_wh(*numbers[:3])
        if not numbers[3] >= 0:
            return ""
        used = plan(capacity, [], *numbers[4:]).net + numbers[3] * 100 / numbers[4]
        return capacity / used if used > 0 else ""
    except (TypeError, ValueError):
        return ""
