"""Interactive text interface for the parking lot.

    python cli.py

Commands: STD, VIP, EXIT <car id>, LIST, STATUS, RESET, QUIT
"""
from __future__ import annotations

from parking_lot import ParkingFullError, ParkingLot, SlotType, UnknownCarError

HELP = "Commands: STD | VIP | EXIT <car id> | LIST | STATUS | RESET | QUIT"


def render(lot: ParkingLot) -> str:
    """Text map of the lot: [ ] free, [X] taken."""
    std = " ".join("[ ]" if free else "[X]" for free in lot.standard)
    zones = "   ".join(
        f"Z{z + 1} " + "".join("[ ]" if free else "[X]" for free in lot.premium[z])
        for z in range(lot.n_zones)
    )
    s = lot.stats()
    return (f"Standard {s['standard_free']}/{s['standard_total']} free   {std}\n"
            f"Premium  {s['premium_free']}/{s['premium_total']} free   {zones}")


def handle(lot: ParkingLot, command: str) -> str:
    cmd = command.strip().upper()
    if cmd in ("STD", "VIP"):
        kind = SlotType.STANDARD if cmd == "STD" else SlotType.PREMIUM
        try:
            t = lot.park(kind)
            return f"Parked {t.car_id} in {t.slot}"
        except ParkingFullError as e:
            return f"Sorry, {e}"
    if cmd.startswith("EXIT "):
        try:
            t = lot.leave(cmd[5:])
            return f"{t.car_id} left {t.slot}"
        except UnknownCarError:
            return f"No parked car with ID {cmd[5:].strip()}"
    if cmd == "LIST":
        if not lot.tickets:
            return "No cars parked"
        return "\n".join(f"{t.car_id}  {t.slot:<6} {t.slot_type.value}" for t in lot.tickets.values())
    if cmd == "STATUS":
        return render(lot)
    if cmd == "RESET":
        lot.reset()
        return "Lot reset"
    return HELP


def main() -> None:
    lot = ParkingLot()
    print(HELP)
    print(render(lot))
    while True:
        try:
            command = input("> ")
        except (EOFError, KeyboardInterrupt):
            break
        if command.strip().upper() in ("QUIT", "NO", "Q"):
            break
        print(handle(lot, command))


if __name__ == "__main__":
    main()
