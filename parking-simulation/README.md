# Parking Lot Simulation

A parking lot model with **standard** and **premium** slots, an interactive command-line interface, and a simulation that compares slot-allocation strategies over a busy day.

![Tests](https://img.shields.io/badge/tests-13%20passing-brightgreen) ![Python](https://img.shields.io/badge/python-3.10%2B-blue)

## How the lot works

| Slot type | Default size | Allocation rule |
|---|---|---|
| Standard | 20 slots (S1–S20) | **First free**: freed gaps near the entrance are reused first |
| Premium | 4 zones × 3 slots (Z1-1 … Z4-3) | **Round-robin** across zones, skipping full zones (or `first_free` to pack front zones) |

Every car gets an ID (`KA001`, `KA002`, …) and a ticket recording its slot, so it can leave by ID.

## Files

| File | Purpose |
|---|---|
| `parking_lot.py` | `ParkingLot` class: park, leave, stats, zone occupancy. Pure logic, no printing |
| `cli.py` | Interactive text interface |
| `simulate.py` | Minute-by-minute simulation (Poisson arrivals, random departures) and strategy comparison |
| `test_parking_lot.py` | 13 pytest tests covering allocation rules, full-lot handling, exits, CLI and simulation |
| `parking_simulation.ipynb` | Walkthrough with a visual lot map, occupancy charts and the strategy comparison |

## Run it

```bash
pip install numpy pandas matplotlib pytest
python cli.py          # interactive: STD, VIP, EXIT KA001, LIST, STATUS, RESET, QUIT
python simulate.py     # strategy comparison table
pytest -q              # run the tests
```

Example session:

```
> STD
Parked KA001 in S1
> VIP
Parked KA002 in Z1-1
> VIP
Parked KA003 in Z2-1
> EXIT KA002
KA002 left Z1-1
```

## Simulation results

10 hours, 0.6 arrivals per minute (30% premium), mean stay about 50 minutes:

| Strategy | Avg occupancy | Cars turned away (std / premium) | Avg zone spread* |
|---|---|---|---|
| Round-robin | 79.3% | 47 / 8 | **1.45** |
| First-free | 79.3% | 47 / 8 | 1.99 |

\*Busiest premium zone minus quietest, averaged over 20 simulated days. Lower means more even.

**Takeaways**
- The strategy changes *where* cars park, not *how many* get in. Rejections depend only on capacity.
- Round-robin keeps zones about 27% more balanced.
- Standard parking is the bottleneck here: most rejected cars are standard.

## Bugs fixed from the first prototype

The original notebook (see git history) had three versions with global state and an input loop. Rebuilding it as a tested class fixed these bugs:
- Zones were created as `Zone2`–`Zone6` because of `range(1, 6)`, so exiting from `Z1x` never worked.
- The premium rotation was driven by the shared car counter, so standard arrivals changed which zone premium cars got.
- A premium car was rejected when its round-robin zone was full, even if other zones had free slots.
- Failed parking attempts still used up car IDs.

## Stack

Python · NumPy · Pandas · Matplotlib · pytest
