# Parking Lot Simulation

A Python simulation of a parking lot with standard and premium slots, built to compare slot-allocation strategies.

## What it models

- **Standard slots** – cars take the first free slot in order (S1, S2, …).
- **Premium zones** – several zones of 3 slots each, filled round-robin across zones so load is spread evenly.
- Slot availability is held in NumPy arrays (`1` = free, `0` = occupied); each car gets an ID and is tracked in a dictionary so it can be looked up or removed.
- Live status view of free/occupied slots, plus a Matplotlib layout drawing in the final version.

## Notebook versions

The notebook contains three iterations:

1. All customers share one queue across standard and premium zones.
2. Separate standard (sequential) and premium (zone-based) allocation.
3. `FixedInteractiveParking` class – 20 standard slots, 4 premium zones, car tracking and a visual layout.

## Run

Open `parking_simulation.ipynb` in Jupyter and run the cells top to bottom.

## Stack

Python, NumPy, Matplotlib
