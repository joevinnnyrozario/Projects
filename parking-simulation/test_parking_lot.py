import pytest

from cli import handle
from parking_lot import ParkingFullError, ParkingLot, SlotType, UnknownCarError
from simulate import compare_strategies, run_simulation


def test_standard_fills_first_free_and_reuses_gaps():
    lot = ParkingLot(n_standard=3)
    a, b, c = (lot.park("standard") for _ in range(3))
    assert [a.slot, b.slot, c.slot] == ["S1", "S2", "S3"]
    lot.leave(b.car_id)
    assert lot.park("standard").slot == "S2"


def test_round_robin_spreads_premium_cars_across_zones():
    lot = ParkingLot(n_zones=3, zone_size=2)
    slots = [lot.park("premium").slot for _ in range(6)]
    assert slots == ["Z1-1", "Z2-1", "Z3-1", "Z1-2", "Z2-2", "Z3-2"]


def test_round_robin_skips_full_zones():
    # The old notebook said "PREMIUM FULL" here even though Z2 had space
    lot = ParkingLot(n_zones=2, zone_size=2)
    for _ in range(3):
        lot.park("premium")          # Z1-1, Z2-1, Z1-2 -> Z1 is now full
    assert lot.park("premium").slot == "Z2-2"
    with pytest.raises(ParkingFullError):
        lot.park("premium")


def test_standard_arrivals_do_not_shift_premium_rotation():
    lot = ParkingLot(n_zones=3)
    lot.park("premium")
    lot.park("standard")
    lot.park("standard")
    assert lot.park("premium").slot == "Z2-1"


def test_first_free_packs_front_zone():
    lot = ParkingLot(n_zones=3, zone_size=2, premium_strategy="first_free")
    slots = [lot.park("premium").slot for _ in range(3)]
    assert slots == ["Z1-1", "Z1-2", "Z2-1"]


def test_full_lot_raises_and_does_not_use_up_car_ids():
    lot = ParkingLot(n_standard=1)
    assert lot.park("standard").car_id == "KA001"
    with pytest.raises(ParkingFullError):
        lot.park("standard")
    assert lot.park("premium").car_id == "KA002"


def test_leave_frees_slot_and_unknown_car_raises():
    lot = ParkingLot(n_zones=1, zone_size=1)
    t = lot.park(SlotType.PREMIUM)
    assert lot.stats()["premium_free"] == 0
    lot.leave(t.car_id.lower())      # IDs are case-insensitive
    assert lot.stats()["premium_free"] == 1
    with pytest.raises(UnknownCarError):
        lot.leave(t.car_id)


def test_stats_and_reset():
    lot = ParkingLot(n_standard=5, n_zones=2, zone_size=3)
    lot.park("standard")
    lot.park("premium")
    s = lot.stats()
    assert (s["parked"], s["free"], s["capacity"]) == (2, 9, 11)
    lot.reset()
    assert lot.stats()["parked"] == 0 and lot.park("standard").car_id == "KA001"


@pytest.mark.parametrize("bad", [dict(n_standard=0), dict(premium_strategy="random")])
def test_invalid_config(bad):
    with pytest.raises(ValueError):
        ParkingLot(**bad)


def test_cli_commands():
    lot = ParkingLot(n_standard=1)
    assert handle(lot, "std") == "Parked KA001 in S1"
    assert handle(lot, "STD").startswith("Sorry")
    assert handle(lot, "exit ka001") == "KA001 left S1"
    assert handle(lot, "EXIT KA999") == "No parked car with ID KA999"


def test_simulation_is_reproducible_and_consistent():
    a = run_simulation(steps=200, seed=1)
    b = run_simulation(steps=200, seed=1)
    assert a.equals(b)
    assert a["occupancy_pct"].between(0, 100).all()
    assert a["rejected_standard"].is_monotonic_increasing


def test_round_robin_balances_zones_better():
    summary = compare_strategies(steps=600, seed=7)
    assert summary.loc["round_robin", "avg_zone_spread"] < summary.loc["first_free", "avg_zone_spread"]
