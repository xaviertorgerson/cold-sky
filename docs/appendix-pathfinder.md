<!-- Generated from docs/src/appendix-pathfinder.md by tools/content.py. Edit the source, not this file. -->

# Appendix A. CS-P16: an optional CubeSat flight

> This appendix describes an optional, low-cost early flight. The main plan is the proof ladder. A 16U CubeSat with a hinged radiator fin. It carries the same heat per square metre as the reference design at the same temperatures, and it measures each term of the heat budget in orbit. A small team can build it.


![CS-P16 deployed: solar wings out, the radiator fin as a tail behind the bus](figures/pathfinder_deployed.png)

![CS-P16 stowed for the deployer](figures/pathfinder_stowed.png)

![CS-P16 exploded](figures/pathfinder_exploded.png)

## The claim it tests

The reference radiator rejects 606 W per m² of panel in its worst case and 753 W per m² when new. The pathfinder's fin is 899 cm² of panel. Feeding it 55 W reproduces the first figure and 70 W the second.

Radiation scales with area. If the fin holds those loads at the predicted temperatures, the same maths holds for 330 m².

## At a glance

| Item | Value |
|---|---|
| Form | 16U CubeSat, 226.3 × 226.3 × 454 mm stowed |
| Mass | 15.5 kg including 20% margin |
| Radiator fin | 209 × 430 × 3 mm aluminium, white on both faces, 899 cm² of panel |
| Payload | Two compute modules, 15 to 75 W each, bolted to the fin |
| Solar array | 150 cells on five panels, 133 W in sunlight at end of life |
| Battery | 160 Wh |
| Pointing | Three-axis: reaction wheels, magnetorquers, star tracker |
| Radio | UHF for commands, S-band for data |
| Orbit | 500 to 525 km sun-synchronous. Dawn-dusk preferred |
| Mission | 90 days for the six experiments, coating coupons tracked until re-entry |

## How the fin works

On the ground the fin is the back door of the satellite. Two compute modules are bolted to its inner face and sit inside the bus during launch.

In orbit a cord is cut, a spring swings the door through 90° and it latches as a tail that points away from the Sun. The modules ride out on the door. Their heat goes straight into the plate, so nothing hot has to cross the hinge. Only a flexible cable does.

The tail lies in the shadow of the bus, edge-on to the Sun, with one face fully open to space. The other face sees a low-emissivity closeout panel and a sliver of the solar wings, which together block 4% of the fin's view.

## What the model predicts


| Case | Payload | Per m² of panel | Module seat, edge-on to Earth | Pass band | Face toward Earth | One module alone |
|---|---:|---:|---:|---:|---:|---:|
| Design flux | 55 W | 612 W | 29 °C | 25 to 34 °C | 36 °C | 47 °C |
| Full power | 70 W | 779 W | 45 °C | 41 to 50 °C | 51 °C | 68 °C |
| Stress | 100 W | 1113 W | 72 °C | 69 to 77 °C | 77 °C | 88 °C |

*Steady state, sunlit, new coating. The pass band covers cold and hot Earth, coating absorptance from 0.20 to 0.30 and emissivity from 0.85 to 0.90.*

The reference radiator's surface runs from 41 to 56 °C. At 70 W the fin's module seats sit at 45 °C edge-on to Earth and 51 °C with a face toward Earth. That is the same band at the same flux.

A solid aluminium plate has limits. With both modules sharing the load the plate works at 94% of an ideal fin. With one module carrying everything it drops to 72% and that module's seat runs 23 °C hotter. The reference design meets the same physics with a heat pipe every 100 mm.

## Six experiments

| # | Experiment | What it checks in the full-scale budget |
|---|---|---|
| E1 | Design flux: 55 W, fin edge-on to Earth | The radiation model at 612 W per m² |
| E2 | Full power: 70 W | The new-coating case and the T⁴ slope |
| E3 | Stress: 100 W across both modules | The model at 72 °C |
| E4 | Roll one face toward Earth | Earth's infrared and reflected sunlight, the largest term |
| E5 | Tilt the Sun 2°, 5°, 10° and 20° off the fin plane | The pointing-error term and the coating's absorptance |
| E6 | One module carries the whole load | Loss of a heat path and the fin-efficiency model |

E1 to E3 pass if the module seats land inside the predicted bands: 25 to 34 °C, 41 to 50 °C and 69 to 77 °C. E5 should add 4.2 W at 10° and warm the seats from 29 to 33 °C. Three coating coupons, one of them facing the Sun, track how the paint ages until re-entry.

## Power

| Orbit | Shadow per orbit | Case | Load in sunlight | Power margin | Battery depth of discharge |
|---|---:|---|---:|---:|---:|
| Mid-morning rideshare | 35 min | Design flux | 112 W | +16% | 19% |
| Mid-morning rideshare | 35 min | Full power | 129 W | +3% | 19% |
| Mid-morning rideshare | 35 min | Stress | 162 W | -22% | 37% |
| Dawn-dusk rideshare | 22 min | Design flux | 96 W | +28% | 12% |
| Dawn-dusk rideshare | 22 min | Full power | 113 W | +15% | 12% |
| Dawn-dusk rideshare | 22 min | Stress | 146 W | -10% | 22% |
| Dawn-dusk, outside eclipse season | 0 min | Design flux | 79 W | +41% | 0% |
| Dawn-dusk, outside eclipse season | 0 min | Full power | 96 W | +28% | 0% |
| Dawn-dusk, outside eclipse season | 0 min | Stress | 129 W | +3% | 0% |

*Load in sunlight includes the bus (18 W), converter losses and recharging the battery after the shadow pass. Array output 133 W.*

In a mid-morning rideshare orbit the satellite spends 35 minutes of every orbit in shadow. The design-flux case still runs on every orbit with +16% margin. A stress run draws the battery down by 37% and needs the next orbit to recover.

## Which orbit

Most rideshare flights go to mid-morning sun-synchronous orbits. In January 2026 SpaceX flew its first rideshare to a dawn-dusk orbit [[15]](10-sources.md#s15), the orbit of the reference design. There the pathfinder sees no shadow on 263 days of the year, reaches a true steady state and has power for every experiment.

The design works in either orbit. In a mid-morning orbit the fin never settles. At design flux, with 30 W of keep-warm power in shadow, it swings between 0 and 23 °C every orbit. The model predicts that swing, so the comparison still holds, but dawn-dusk gives cleaner data.

## How long it stays up

| Insertion altitude | Condition | Quiet Sun | Average Sun | Active Sun |
|---|---|---:|---:|---:|
| 500 km | Flying normally | 4.0 yr | 1.2 yr | 0.4 yr |
| 500 km | Wings and fin broadside to the airflow | 2.2 yr | 0.7 yr | 0.2 yr |
| 500 km | Tumbling, nothing deployed | 10.0 yr | 3.0 yr | 1.0 yr |
| 525 km | Flying normally | 6.1 yr | 1.8 yr | 0.6 yr |
| 525 km | Wings and fin broadside to the airflow | 3.3 yr | 1.0 yr | 0.3 yr |
| 525 km | Tumbling, nothing deployed | 15.2 yr | 4.6 yr | 1.5 yr |
| 550 km | Flying normally | 9.1 yr | 2.7 yr | 0.9 yr |
| 550 km | Wings and fin broadside to the airflow | 5.0 yr | 1.5 yr | 0.5 yr |
| 550 km | Tumbling, nothing deployed | 22.9 yr | 6.9 yr | 2.3 yr |

*Years to re-entry. Exponential atmosphere scaled by 0.3, 1 and 3 for solar activity. Good to a factor of two.*

Wide wings make the satellite light for its area, so the air brings it down quickly. Satellites in low orbit must re-enter within five years of the end of their mission [[18]](10-sources.md#s18). From 525 km the deployed satellite meets that under any Sun. If nothing deploys, it is denser and takes 4.6 years under an average Sun, so 525 km is the ceiling for insertion.

The orbit also sets the mission length: about 1.8 years from 525 km under an average Sun, and less in an active year. The six experiments are planned for the first 90 days.

## Requirements

| ID | Requirement | Verified by |
|---|---|---|
| P-01 | Reject 55 W through the fin with the module seats at or below 45 °C. | Test |
| P-02 | Reject 70 W through the fin with the module seats at or below 55 °C. | Test |
| P-03 | Keep the fin edge-on to the Sun and in the shadow of the bus in normal pointing. | Test |
| P-04 | Measure payload power to 1% and fin temperature at 12 points to 0.5 °C. | Test |
| P-05 | Fit a 16U deployer: 226.3 x 226.3 x 454 mm, with nothing more than 6.5 mm outside the rails when stowed. | Inspection |
| P-06 | Mass 16 kg or less, including 20% margin. | Inspection |
| P-07 | Generate at least 130 W in sunlight at end of life. | Test |
| P-08 | Run the design-flux case on every orbit of a mid-morning orbit with positive power margin. | Analysis |
| P-09 | No resonance below 40 Hz when stowed. Survive qualification random vibration. | Test |
| P-10 | Release the wings and the fin without pyrotechnics. Every release has two independent heaters. | Test |
| P-11 | Either compute module can carry the experiment alone. Each is protected against latch-up. | Test |
| P-12 | Command and telemetry on UHF, experiment data on S-band, each link with at least 6 dB of margin. | Analysis and test |
| P-13 | Re-enter within 5 years of the end of the mission with no propulsion. Insert at 525 km or lower. | Analysis |
| P-14 | Stay silent and folded for 30 minutes after release from the deployer. | Test |

## Among satellites that have flown

| | SAT GUS | Starcloud-1 | CS-P16 |
|---|---|---|---|
| Size | 12U, about 16 kg | About 60 kg | 16U, 15.5 kg |
| Purpose | Selfies from orbit | First data-center GPU in orbit | Radiator flux at server temperatures |
| Launched | January 2025 | November 2025 | Design only |
| Source | [[31]](10-sources.md#s31) | [[30]](10-sources.md#s30) | This project |

Starcloud-1 showed that a data-center GPU runs in orbit. CS-P16 goes after the question that remains: how much radiator each kilowatt needs.
