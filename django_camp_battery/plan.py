"""How long a battery lasts with a list of appliances."""
import math
import re
from dataclasses import dataclass

LOAD = re.compile(
    r"(?P<name>[^:]+):\s*(?P<watts>\d+(?:[.,]\d+)?)\s*:\s*(?P<hours>\d+(?:[.,]\d+)?)\s*(?::\s*(?P<quantity>\d{1,6}))?\s*"
)


@dataclass(frozen=True)
class Load:
    name: str
    watts: float
    hours: float
    quantity: int = 1

    def __post_init__(self):
        if not self.name:
            raise ValueError("the name is empty")
        if not 0 <= self.watts < math.inf:
            raise ValueError("watts must be zero or more")
        if not 0 <= self.hours <= 24:
            raise ValueError("hours must be from 0 to 24")
        if self.quantity < 1:
            raise ValueError("quantity must be at least 1")

    @property
    def wh(self):
        """Watt-hours a day."""
        return self.watts * self.hours * self.quantity


@dataclass(frozen=True)
class Plan:
    capacity: float
    used: float
    solar: float

    @property
    def net(self):
        """Watt-hours taken from the battery each day."""
        return self.used - self.solar

    @property
    def days(self):
        """Days until the battery is empty, or None if solar covers everything."""
        return self.capacity / self.net if self.net > 0 else None


def parse_load(text):
    """'Fridge:45:8' or 'Lamp:5:4:2' (name, watts, hours a day, quantity)."""
    match = LOAD.fullmatch(text.strip())
    if not match:
        raise ValueError("expected name:watts:hours or name:watts:hours:quantity")
    number = {key: float(match[key].replace(",", ".")) for key in ("watts", "hours")}
    return Load(match["name"].strip(), quantity=int(match["quantity"] or 1), **number)


def battery_wh(amp_hours, volts, usable=100):
    """Usable watt-hours of a battery."""
    if not (0 < amp_hours < math.inf and 0 < volts < math.inf):
        raise ValueError("capacity and voltage must be greater than zero")
    if not 0 < usable <= 100:
        raise ValueError("usable share must be above 0 and at most 100")
    return amp_hours * volts * usable / 100


def plan(capacity, loads, efficiency=100, solar=0):
    """A Plan for a battery of the given watt-hours."""
    if not 0 < capacity < math.inf:
        raise ValueError("capacity must be greater than zero")
    if not 0 < efficiency <= 100:
        raise ValueError("efficiency must be above 0 and at most 100")
    if not 0 <= solar < math.inf:
        raise ValueError("solar must be zero or more")
    return Plan(capacity, sum(load.wh for load in loads) * 100 / efficiency, solar)
