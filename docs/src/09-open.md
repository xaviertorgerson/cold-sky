# What is still open

> A design on paper cannot close everything. This page lists what remains, how each item closes, and what this project does not claim.

## Open items and how each one closes

<!-- table:open -->

## What this project does not claim

- **Nothing here is flight-qualified.** The models are checked against each other and against published figures. Only tests check them against hardware.
- **Costs are estimates** unless a table says published. The launch price that makes orbit competitive has not been offered by anyone.
- **The reference satellite is an industrial product.** No individual builds a 4-tonne satellite with a 97 m wingspan. This project is a design study and a public case, not a kit.
- **A design review by people who have flown hardware comes before any metal is cut.** This repository is a starting point for that review.

## Changes in Revision E

- The project is renamed Cold Sky, after the cold sky the radiators shed their heat into. The satellites are now CS-200 and CS-P16.
- The site leads with fleet economics: one gigawatt in orbit against one on the ground, with a learning curve and launch cadence.
- A hot-chip variant of CS-200 sizes the radiator for {hot_tc} °C coolant: {hot_area} m² instead of {area}.
- A new page sets CS-200 beside SpaceX AI1, Google's Suncatcher prototype, Starcloud and the Space Station.
- The proof ladder replaces the CubeSat build guide. The CubeSat moves to an appendix as an optional early flight.

## Changes in Revision D

Revision C was the single design document that came before this repository.

- The sunward edge of the radiator was counted as 0.15 m². The long edges of both wings face the Sun, so the right figure is {edge_area} m². That adds 0.5 kW. The radiator stays at {area} m².
- The two flight attitudes and their drag are now explicit. The radiator was already sized for the hotter one.
- The power dip at the end of life, in July, is now reported.
- The model was re-run with nine inputs varied at once, and through the worst orbit of the year.
- The pathfinder, its CAD, its parts list and its build guide are new.
