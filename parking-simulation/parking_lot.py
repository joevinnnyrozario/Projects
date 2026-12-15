"""Parking lot model with standard and premium slots.

Standard slots are filled first-free (S1, S2, ...), so freed gaps near the
entrance are reused first.

Premium slots are grouped into zones. Two allocation strategies are supported:

* ``"round_robin"`` - each premium car goes to the next zone in turn, skipping
  zones that are full, which spreads cars evenly across zones.
* ``"first_free"``  - each premium car takes the first free slot scanning
  Z1 -> Z2 -> ..., which packs the front zones first.

The class holds state only; printing and plotting live in ``cli.py`` and the
notebook, so the logic can be unit-tested.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np


class SlotType(str, Enum):
    STANDARD = "standard"
    PREMIUM = "premium"


class ParkingFullError(Exception):
    """Raised when no slot of the requested type is free."""


class UnknownCarError(KeyError):
    """Raised when a car ID is not currently parked."""


@dataclass(frozen=True)
class Ticket:
    car_id: str
    slot: str
    slot_type: SlotType


PREMIUM_STRATEGIES = ("round_robin", "first_free")


class ParkingLot:
    """A lot with ``n_standard`` standard slots and ``n_zones`` premium zones of ``zone_size`` slots."""

    def __init__(self, n_standard: int = 20, n_zones: int = 4, zone_size: int = 3,
                 premium_strategy: str = "round_robin"):
        if min(n_standard, n_zones, zone_size) < 1:
            raise ValueError("n_standard, n_zones and zone_size must all be at least 1")
        if premium_strategy not in PREMIUM_STRATEGIES:
            raise ValueError(f"premium_strategy must be one of {PREMIUM_STRATEGIES}")

        self.n_standard = n_standard
        self.n_zones = n_zones
        self.zone_size = zone_size
        self.premium_strategy = premium_strategy

        # True = free, False = occupied
        self.standard = np.ones(n_standard, dtype=bool)
        self.premium = np.ones((n_zones, zone_size), dtype=bool)

        self.tickets: dict[str, Ticket] = {}
        self._next_car_number = 1
        self._next_zone = 0  # round-robin pointer, used by premium cars only

    # ------------------------------------------------------------------ naming
    @staticmethod
    def standard_name(i: int) -> str:
        return f"S{i + 1}"

    @staticmethod
    def premium_name(zone: int, slot: int) -> str:
        return f"Z{zone + 1}-{slot + 1}"

    def _new_car_id(self) -> str:
        car_id = f"KA{self._next_car_number:03d}"
        self._next_car_number += 1
        return car_id

    # ----------------------------------------------------------------- parking
    def park(self, slot_type: SlotType | str, car_id: str | None = None) -> Ticket:
        """Park a car and return its ticket. Raises ParkingFullError if no slot is free.

        A car ID is only issued once a slot is found, so a failed attempt does not
        use up an ID.
        """
        slot_type = SlotType(slot_type)
        if car_id is not None and car_id in self.tickets:
            raise ValueError(f"{car_id} is already parked")

        if slot_type is SlotType.STANDARD:
            free = np.flatnonzero(self.standard)
            if free.size == 0:
                raise ParkingFullError("standard parking is full")
            i = int(free[0])
            self.standard[i] = False
            slot = self.standard_name(i)
        else:
            zone, s = self._choose_premium_slot()
            self.premium[zone, s] = False
            slot = self.premium_name(zone, s)

        ticket = Ticket(car_id or self._new_car_id(), slot, slot_type)
        self.tickets[ticket.car_id] = ticket
        return ticket

    def _choose_premium_slot(self) -> tuple[int, int]:
        if not self.premium.any():
            raise ParkingFullError("premium parking is full")

        if self.premium_strategy == "first_free":
            zone = int(np.flatnonzero(self.premium.any(axis=1))[0])
        else:  # round_robin: start at the pointer and skip full zones
            for step in range(self.n_zones):
                zone = (self._next_zone + step) % self.n_zones
                if self.premium[zone].any():
                    break
            self._next_zone = (zone + 1) % self.n_zones

        slot = int(np.flatnonzero(self.premium[zone])[0])
        return zone, slot

    # ------------------------------------------------------------------ exiting
    def leave(self, car_id: str) -> Ticket:
        """Free the slot held by ``car_id`` and return its ticket."""
        car_id = car_id.strip().upper()
        try:
            ticket = self.tickets.pop(car_id)
        except KeyError:
            raise UnknownCarError(car_id) from None

        if ticket.slot_type is SlotType.STANDARD:
            self.standard[int(ticket.slot[1:]) - 1] = True
        else:
            zone, slot = ticket.slot[1:].split("-")
            self.premium[int(zone) - 1, int(slot) - 1] = True
        return ticket

    def reset(self) -> None:
        self.__init__(self.n_standard, self.n_zones, self.zone_size, self.premium_strategy)

    # -------------------------------------------------------------------- stats
    @property
    def capacity(self) -> int:
        return self.n_standard + self.n_zones * self.zone_size

    def stats(self) -> dict[str, int]:
        std_free = int(self.standard.sum())
        prem_free = int(self.premium.sum())
        return {
            "standard_free": std_free,
            "standard_total": self.n_standard,
            "premium_free": prem_free,
            "premium_total": self.n_zones * self.zone_size,
            "parked": len(self.tickets),
            "free": std_free + prem_free,
            "capacity": self.capacity,
        }

    def zone_occupancy(self) -> np.ndarray:
        """Number of occupied slots in each premium zone."""
        return self.zone_size - self.premium.sum(axis=1)

    def car_in(self, slot: str) -> str | None:
        for ticket in self.tickets.values():
            if ticket.slot == slot:
                return ticket.car_id
        return None
