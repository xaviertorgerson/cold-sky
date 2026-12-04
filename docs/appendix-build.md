<!-- Generated from docs/src/appendix-build.md by tools/content.py. Edit the source, not this file. -->

# Appendix B. Building the CubeSat

> This appendix describes an optional, low-cost early flight. The main plan is the proof ladder. Everything needed to take CS-P16 from drawings to orbit: parts, processes, assembly order, tests, licence, launch and operations. Prices marked published come from supplier pages. The rest are estimates until a supplier quotes.

## Two routes

1. **Buy the bus.** A complete 16U platform with power, pointing and radios is a catalogue item. One is listed at EUR 800,000 with up to 200 W of peak payload power [[26]](10-sources.md#s26). You build the fin, its door frame and the experiment.
2. **Integrate it yourself** from the parts list below. The hardware costs about a third as much and takes more of your own time.

Either way the fin, its hinge and the experiment are yours to build.

## Parts list


| Group | Lines | Mass | Cost |
|---|---:|---:|---:|
| Structure | 8 | 3.46 kg | $5,850 |
| Payload fin | 13 | 2.51 kg | $17,248 |
| Power | 7 | 4.10 kg | $129,400 |
| Avionics | 3 | 0.27 kg | $17,200 |
| Attitude control | 6 | 1.36 kg | $82,600 |
| Communications | 4 | 0.51 kg | $35,400 |
| Thermal | 1 | 0.15 kg | $4,000 |
| Harness | 2 | 0.55 kg | $5,200 |
| Total before margin | 44 | 12.91 kg | $296,900 |

The list has 44 lines and $296,900 of flight hardware. 17% of that is at published prices. The full list is `bom/pathfinder_bom.csv`.

## Making the custom parts

| Part | Qty | Stock | Process | Key requirement |
|---|---|---|---|---|
| Corner rail | 4 | Aluminium 7075-T7351 bar | CNC mill; hard anodise the two sliding faces; Ra 1.6 um or better | Sliding surfaces for the deployer. Tolerance on the 226.3 mm rail spacing is +/-0.1 mm. |
| End frame | 2 | Aluminium 7075-T7351 plate 6 mm | CNC mill; chromate conversion coat | Carries the separation switches and the deployer spring contact pads. |
| Side shear panel | 2 | Aluminium 6061-T6 sheet 1.5 mm | Waterjet or CNC; chromate conversion coat | The stowed solar wings fold flat against these. |
| Sun-side panel | 1 | Aluminium 6061-T6 sheet 1.5 mm | Waterjet or CNC; chromate conversion coat | Backs the fixed solar panel. |
| Closeout panel | 1 | Aluminium 6061-T6 sheet 1.0 mm | Waterjet; chromate conversion coat; blanket bonded on | Closes the bus behind the fin. Outer blanket layer is aluminised film facing out. |
| Avionics shelf | 3 | Aluminium 6061-T6 plate 3 mm | CNC mill; chromate conversion coat | Card stack on shelf 1; battery on shelf 2; attitude control on shelf 3. |
| Fin plate | 1 | Aluminium 6061-T6 plate 3 mm | CNC mill; chromate conversion coat; white coating on both faces | The radiator. 209 x 438 x 3 mm. Flatness 0.2 mm under the module pads. |
| Module lid | 2 | Aluminium 6061-T6 3 mm | CNC mill; chromate conversion coat; white coating outside | Radiation shield and radiating surface in one part. |
| Fin hinge | 2 | 7075 leaves and titanium pin with torsion spring and latch | CNC mill; dry-film lubricant on the pin | Opens the fin 90 degrees and latches it. |
| Fin hold-down and release | 2 | Burn-wire release with redundant heaters | CNC bracket; hand-tied cord; resistance check | Cuts a cord with a hot wire. No pyrotechnics. |
| Coating coupons | 3 | White and black and bare samples on isolators | Same batch and same spray run as the fin | Track how the coating ages. One faces the Sun. |
| Panel hinge | 8 | Spring hinge with end stop | CNC mill; dry-film lubricant | Usually supplied with a bought array. |

Rules that apply to every part:

- Buy aluminium with material certificates and keep them with the part.
- Use chromate conversion coating wherever parts must conduct heat or charge to each other. Hard anodise only the rail faces that slide in the deployer.
- Use vacuum-rated materials only. Ordinary plastics, tapes and greases give off vapour in vacuum that fogs optics and coatings.
- Give every fastener a locking feature, a recorded torque and a paint stripe.
- Have the white coating applied by a coating house that flies it. Ship witness coupons from the same spray run with the fin.

Every part is modelled in `cad/pathfinder/parts.scad`. Change a dimension in `design/params.json`, run `cad/build.py`, and the meshes, the mass check and the stowed-envelope check update together.

## Assembly sequence

1. **Flat-sat.** Lay every electronic unit on a bench with the flight harness. Run the flight software for weeks before any structure exists.
2. **Structure.** Bolt rails, end frames and shelves. Check the 226.3 mm rail spacing to 0.1 mm and slide the frame through a test deployer.
3. **Power.** Fit the battery at 30% charge, the power unit and both separation switches. Prove that the satellite stays dead with either switch pressed.
4. **Card stack.** Fit the flight computer and radios. Fit the antennas.
5. **Pointing.** Fit wheels, torquers and the star tracker. Measure the star tracker's alignment to the rails.
6. **Closeout.** Fit the closeout panel and blankets, aluminised side out behind the fin.
7. **Fin on the bench.** Bond the temperature sensors. Bolt the modules down on their interface pads to torque. Fit lids and harness. Calibrate the power monitor. Run the fin alone in a vacuum chamber.
8. **Hang the fin.** Fit hinges and the flex cable. Set the latch. Run ten deployments with the fin's weight off-loaded.
9. **Skins and wings.** Fit the side panels, the Sun-side panel and the solar panels. Run wing deployments.
10. **Tie down.** Lace the hold-down cords. Record cord tension and the resistance of every cutter.
11. **Measure.** Weigh the satellite, find its centre of mass and repeat the deployer fit check.
12. **Test.** Run the campaign below, then a full functional test.
13. **Ship.** Set the battery to shipping charge. The pull pin stays in until the integrator removes it.

## Tests

| Test | Level | Pass |
|---|---|---|
| Fin thermal balance in vacuum | 55, 70 and 100 W against a cold shroud | Seat temperatures within 3 °C of the model for the chamber |
| Random vibration | Launch provider's qualification spectrum, three axes | No damage, no resonance below 40 Hz (estimate: 80 Hz), deployments work afterwards |
| Shock | Deployer release | Full function afterwards |
| Thermal vacuum | Four cycles from -20 to 60 °C, then bake-out | Full function hot and cold, outgassing under the provider's limit |
| Deployment | Wings and fin, hot and cold, after vibration | Release within 30 seconds on either heater |
| Proton beam | Flight-lot compute module, 60 to 200 MeV | Upset and latch-up rates measured, protection trips and recovers |
| Radio | UHF and S-band against the ground station | Links close with the planned margins |
| Day in the life | Seven days on a solar simulator and battery | No resets, energy balance as modelled |

## Licence

A US team can use the FCC's streamlined small-satellite process. CS-P16 qualifies: fewer than ten satellites, under 180 kg, released below 600 km and in orbit for less than six years [[16]](10-sources.md#s16). The application fee was set at $30,000 when the process was adopted [[17]](10-sources.md#s17). Check the current schedule.

The filing needs an orbital-debris assessment that shows re-entry within five years of the end of the mission [[18]](10-sources.md#s18). File about a year before launch. Teams elsewhere file through their national regulator.

The baseline carries no camera. Adding one that can image Earth may bring a remote-sensing licence into play.

## Launch

SpaceX lists rideshare to sun-synchronous orbit at $350,000 for up to 50 kg, and $7,000 for each kg beyond that [[13]](10-sources.md#s13). CS-P16 uses a third of that allowance. Launch integrators sell smaller slots that include the deployer [[28]](10-sources.md#s28) [[27]](10-sources.md#s27).

Book early. Reports in August 2026 said SpaceX had stopped taking rideshare bookings beyond late 2028 and that the remaining capacity was tight. Small launchers charge $15,000 to $25,000 per kg [[14]](10-sources.md#s14).

Ask for a dawn-dusk mission. Deliver the satellite on the integrator's date, usually a month or more before launch.

## First days in orbit

Mark Rober's SAT GUS needed seven steps to wake up, and missed its first ground contact before making the second [[33]](10-sources.md#s33). CS-P16's seven:

1. Wait 30 minutes after release, silent and folded. Boot.
2. Stop the tumble with the magnetorquers.
3. Release the UHF antenna. Make first contact.
4. Release the wings. Find the Sun. Charge.
5. Check the wheels and the star tracker. Start fine pointing.
6. Release the fin. Confirm the latch from its switch and from the fin's temperature.
7. Power each module at 15 W. Start experiment E1.

## Operations

Two eight-minute passes a day carry everything. Ground stations sell time by the minute, from about $3 a minute [[29]](10-sources.md#s29). The S-band link closes with 14 dB of margin at 2 Mbps over 1,755 km. Experiments run from stored scripts and the data is a few megabytes a day.

## Cost and schedule

| Item | Low | High | Basis |
|---|---:|---:|---|
| Flight hardware | $296,900 | $296,900 | parts list |
| Engineering model and spares | $30,000 | $50,000 | estimate |
| Launch to sun-synchronous orbit | $350,000 | $350,000 | published |
| Deployer and integration service | $40,000 | $80,000 | estimate |
| Environmental test campaign | $60,000 | $120,000 | estimate |
| Proton test of the compute module | $25,000 | $45,000 | estimate |
| Licence application | $30,000 | $30,000 | published |
| Regulatory and frequency coordination support | $20,000 | $40,000 | estimate |
| Ground stations for two years | $25,000 | $45,000 | estimate |
| Insurance and logistics | $15,000 | $40,000 | estimate |
| Total without labour | $891,900 | $1,096,900 |  |

Labour is excluded. For scale, SAT GUS took three years and about $5 million with a contractor building and operating it [[32]](10-sources.md#s32).

| Months | Work |
|---|---|
| 0 to 3 | Freeze requirements. Order long-lead parts: solar panels, compute modules, star tracker. |
| 3 to 9 | Flat-sat running. Engineering-model fin built and tested in vacuum. |
| 9 to 15 | Flight build. Licence filed at month 12. |
| 15 to 19 | Environmental tests. |
| 20 to 21 | Ship and integrate. |
| 22 | Launch. |
| 22 to 25 | Commissioning and the six experiments. |
