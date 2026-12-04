<!-- Generated from docs/src/09-open.md by tools/content.py. Edit the source, not this file. -->

# What is still open

> A design on paper cannot close everything. This page lists what remains, how each item closes, and what this project does not claim.

## Open items and how each one closes

| ID | Open item | Applies to | How it closes |
|---|---|---|---|
| O-01 | The radiator model has not been checked against hardware. | Both | Thermal-vacuum test of a full-size wing section. Proof ladder step 1, then step 2 in orbit. |
| O-02 | Coating properties at year 7 are assumed: absorptance 0.30, emissivity 0.87. | Both | Ultraviolet and atomic-oxygen exposure of coupons on the ground. In orbit, coupons on proof-ladder step 2. |
| O-03 | Radiation dose and upset rates for the computer are not known. | CS-200 | Vendor data for the space-rated rack, then a proton test of flight-lot boards. |
| O-04 | The space-rated computer's mass, power and price are unpublished. | CS-200 | Vendor data sheet. Re-run sim/run_all.py with the real figures. |
| O-05 | A 250 W/kg, 250 W/m² solar wing of 500 m² has not been shown. | CS-200 | Supplier demonstration of a full wing, including deployment. |
| O-06 | Radiator panel mass of 3.0 kg/m² is an estimate. | CS-200 | Build one 3 × 5.5 m panel with heat pipes and weigh it. |
| O-07 | Deploying two 27.5 m radiator wings and two 45.5 m array wings is untested. | CS-200 | Ground deployment test with gravity off-load. |
| O-08 | Laser links and network integration are outside this design. | CS-200 | Needs a network operator as partner. |
| O-09 | Launch at $265 per kg has not been offered by anyone. | CS-200 | Track contract prices. The outlook page shows the sensitivity. |
| O-10 | Build cost of $450 per kg assumes Starlink-like volume. | CS-200 | Production study with supplier quotes. |
| O-17 | Whether a space-rated computer accepts 65 °C coolant is unknown. The hot-chip variant depends on it. | CS-200 | Vendor inlet limit and a hot-coolant test of a compute tray, then proof-ladder step 2. |
| O-11 | Pathfinder structure is checked by hand estimates only. | CubeSat (optional) | Finite-element model, then the vibration test in the build guide. |
| O-12 | Most pathfinder prices are estimates. | CubeSat (optional) | Supplier quotes for the lines marked estimate in the parts list. |
| O-13 | Orbit lifetime uses a simple atmosphere model. | CubeSat (optional) | NASA Debris Assessment Software run for the licence filing. |
| O-14 | Attitude control is sized by rule of thumb. | CubeSat (optional) | Pointing simulation with wheel momentum and the nadir-tracking roll. |
| O-15 | Flight software does not exist. | CubeSat (optional) | Write it on the flat-sat. Four weeks of unattended running before the flight build. |
| O-16 | Proton response of the compute module is unmeasured for this lot. | CubeSat (optional) | Proton test listed in the build guide. |

## What this project does not claim

- **Nothing here is flight-qualified.** The models are checked against each other and against published figures. Only tests check them against hardware.
- **Costs are estimates** unless a table says published. The launch price that makes orbit competitive has not been offered by anyone.
- **The reference satellite is an industrial product.** No individual builds a 4-tonne satellite with a 97 m wingspan. This project is a design study and a public case, not a kit.
- **A design review by people who have flown hardware comes before any metal is cut.** This repository is a starting point for that review.

## Changes in Revision E

- The project is renamed Cold Sky, after the cold sky the radiators shed their heat into. The satellites are now CS-200 and CS-P16.
- The site leads with fleet economics: one gigawatt in orbit against one on the ground, with a learning curve and launch cadence.
- A hot-chip variant of CS-200 sizes the radiator for 65 °C coolant: 230 m² instead of 330.
- A new page sets CS-200 beside SpaceX AI1, Google's Suncatcher prototype, Starcloud and the Space Station.
- The proof ladder replaces the CubeSat build guide. The CubeSat moves to an appendix as an optional early flight.

## Changes in Revision D

Revision C was the single design document that came before this repository.

- The sunward edge of the radiator was counted as 0.15 m². The long edges of both wings face the Sun, so the right figure is 1.4 m². That adds 0.5 kW. The radiator stays at 330 m².
- The two flight attitudes and their drag are now explicit. The radiator was already sized for the hotter one.
- The power dip at the end of life, in July, is now reported.
- The model was re-run with nine inputs varied at once, and through the worst orbit of the year.
- The pathfinder, its CAD, its parts list and its build guide are new.
