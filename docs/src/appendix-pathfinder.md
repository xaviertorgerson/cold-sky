# Appendix A. CS-P16: an optional CubeSat flight

> This appendix describes an optional, low-cost early flight. The main plan is the proof ladder. A 16U CubeSat with a hinged radiator fin. It carries the same heat per square metre as the reference design at the same temperatures, and it measures each term of the heat budget in orbit. A small team can build it.

<!-- widget:viewer-pathfinder -->

![CS-P16 deployed: solar wings out, the radiator fin as a tail behind the bus](figures/pathfinder_deployed.png)

![CS-P16 stowed for the deployer](figures/pathfinder_stowed.png)

![CS-P16 exploded](figures/pathfinder_exploded.png)

## The claim it tests

The reference radiator rejects {flux_design} W per m² of panel in its worst case and {flux_new} W per m² when new. The pathfinder's fin is {pf_fin_cm2} cm² of panel. Feeding it {pf_d_w} W reproduces the first figure and {pf_f_w} W the second.

Radiation scales with area. If the fin holds those loads at the predicted temperatures, the same maths holds for {area} m².

## At a glance

<!-- table:pf-glance -->

## How the fin works

On the ground the fin is the back door of the satellite. Two compute modules are bolted to its inner face and sit inside the bus during launch.

In orbit a cord is cut, a spring swings the door through 90° and it latches as a tail that points away from the Sun. The modules ride out on the door. Their heat goes straight into the plate, so nothing hot has to cross the hinge. Only a flexible cable does.

The tail lies in the shadow of the bus, edge-on to the Sun, with one face fully open to space. The other face sees a low-emissivity closeout panel and a sliver of the solar wings, which together block {pf_view_loss}% of the fin's view.

## What the model predicts

<!-- widget:fin -->

<!-- table:pf-thermal -->

The reference radiator's surface runs from 41 to 56 °C. At {pf_f_w} W the fin's module seats sit at {pf_f_split} °C edge-on to Earth and {pf_f_face} °C with a face toward Earth. That is the same band at the same flux.

A solid aluminium plate has limits. With both modules sharing the load the plate works at {pf_f_eta}% of an ideal fin. With one module carrying everything it drops to {pf_f_eta1}% and that module's seat runs {pf_f_single_delta} °C hotter. The reference design meets the same physics with a heat pipe every 100 mm.

## Six experiments

| # | Experiment | What it checks in the full-scale budget |
|---|---|---|
| E1 | Design flux: {pf_d_w} W, fin edge-on to Earth | The radiation model at {pf_d_flux} W per m² |
| E2 | Full power: {pf_f_w} W | The new-coating case and the T⁴ slope |
| E3 | Stress: {pf_s_w} W across both modules | The model at {pf_s_split} °C |
| E4 | Roll one face toward Earth | Earth's infrared and reflected sunlight, the largest term |
| E5 | Tilt the Sun 2°, 5°, 10° and 20° off the fin plane | The pointing-error term and the coating's absorptance |
| E6 | One module carries the whole load | Loss of a heat path and the fin-efficiency model |

E1 to E3 pass if the module seats land inside the predicted bands: {pf_d_lo} to {pf_d_hi} °C, {pf_f_lo} to {pf_f_hi} °C and {pf_s_lo} to {pf_s_hi} °C. E5 should add {pf_tilt10_w} W at 10° and warm the seats from {pf_tilt0_c} to {pf_tilt10_c} °C. Three coating coupons, one of them facing the Sun, track how the paint ages until re-entry.

## Power

<!-- table:pf-power -->

In a mid-morning rideshare orbit the satellite spends {pf_mm_ecl} minutes of every orbit in shadow. The design-flux case still runs on every orbit with {pf_mm_d_margin}% margin. A stress run draws the battery down by {pf_mm_s_dod}% and needs the next orbit to recover.

## Which orbit

Most rideshare flights go to mid-morning sun-synchronous orbits. In January 2026 SpaceX flew its first rideshare to a dawn-dusk orbit [@nsf-twilight], the orbit of the reference design. There the pathfinder sees no shadow on {pf_dd_free} days of the year, reaches a true steady state and has power for every experiment.

The design works in either orbit. In a mid-morning orbit the fin never settles. At design flux, with 30 W of keep-warm power in shadow, it swings between {pf_trans_min} and {pf_trans_max} °C every orbit. The model predicts that swing, so the comparison still holds, but dawn-dusk gives cleaner data.

## How long it stays up

<!-- table:pf-decay -->

Wide wings make the satellite light for its area, so the air brings it down quickly. Satellites in low orbit must re-enter within five years of the end of their mission [@fcc-5yr]. From 525 km the deployed satellite meets that under any Sun. If nothing deploys, it is denser and takes {pf_decay_525_dead_avg} years under an average Sun, so 525 km is the ceiling for insertion.

The orbit also sets the mission length: about {pf_decay_525_fly_avg} years from 525 km under an average Sun, and less in an active year. The six experiments are planned for the first 90 days.

## Requirements

<!-- table:req-pf -->

## Among satellites that have flown

| | SAT GUS | Starcloud-1 | CS-P16 |
|---|---|---|---|
| Size | 12U, about 16 kg | About 60 kg | 16U, {pf_mass} kg |
| Purpose | Selfies from orbit | First data-center GPU in orbit | Radiator flux at server temperatures |
| Launched | January 2025 | November 2025 | Design only |
| Source | [@satgus] | [@starcloud-1] | This project |

Starcloud-1 showed that a data-center GPU runs in orbit. CS-P16 goes after the question that remains: how much radiator each kilowatt needs.
