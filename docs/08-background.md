<!-- Generated from docs/src/08-background.md by tools/content.py. Edit the source, not this file. -->

# How satellites get built

> Two examples show how satellites get built. Mark Rober's SAT GUS shows the steps any satellite goes through. Starlink shows what changes when you build thousands. This page borrows Rober's framing, with thanks.

## Six steps

Rober breaks the job into six steps [[33]](10-sources.md#s33). The same six organise this repository. The right-hand column refers to the optional CubeSat in the appendix unless it says otherwise.

| Step | SAT GUS | This project |
|---|---|---|
| 1. Design | A computer model of 7,836 parts | Parametric models in `cad/`, 28 part designs and 64 placed parts |
| 2. Analysis | Computer models of launch vibration and heat | Python models in `sim/`. Hand estimates are flagged for finite-element follow-up |
| 3. Build | Built with Tyvak International in Turin | Production line, see below |
| 4. Test | A minute on a shake table in each axis, three cycles in a thermal-vacuum chamber | The test table in the build guide |
| 5. Launch | Falcon 9 rideshare from Vandenberg on 14 January 2025 | Rideshare to 525 km or lower, dawn-dusk preferred |
| 6. Operate | Seven commissioning steps, ground stations near the poles | Seven commissioning steps, two passes a day |

## Four ways space breaks hardware

**Launch.** A few minutes of violent shaking. Any part that resonates at the wrong frequency tears itself loose. CS-P16 ties its fin down at six points and checks every mode above 40 Hz on a shake table.

**Temperature.** Rober quotes a swing from 100 °C to -80 °C on every 90-minute orbit for bare surfaces. CS-P16's fin is built to manage heat, and it still swings by more than 20 °C an orbit in a mid-morning orbit. Keep-warm power in shadow limits the stress on solder joints.

**Radiation.** SAT GUS put its phone behind 6 mm of aluminium and 5 mm of radiation-hard glass. CS-P16 puts each compute module under a 3 mm aluminium lid, uses error-correcting memory [[20]](10-sources.md#s20), cuts power to a module that latches up, and carries a second module.

**Vacuum.** Trapped gas and ordinary plastics boil off and settle on cold surfaces. A white radiator is one of those surfaces, so CS-P16 bakes out before flight and tracks its coating with coupons.

## Building thousands

SAT GUS took three years and about $5 million for one satellite [[32]](10-sources.md#s32). SpaceX builds about 70 Starlink satellites a week in Redmond [[39]](10-sources.md#s39). Analysts at Quilty Space put the rate above 4,000 a year, up from 2,880 in 2024 [[40]](10-sources.md#s40).

That rate changes the economics more than any single part. Fixed costs spread across thousands of units, the supplier base learns, and testing moves from every satellite to samples off the line. The break-even build cost on the [economics](04-economics.md) page assumes a line like that.

It also changes what testing means. A one-off satellite is tested until nothing is left to chance. A production line accepts that some units fail in orbit and plans spares into the fleet.

## The CubeSat standard

A CubeSat is built from 10 cm units and rides in a spring-loaded box called a deployer. The standard lets many small satellites share one rocket without the rocket's owner inspecting each design. Rober credits it with cutting development cost by about a hundred times, from tens of millions of dollars to hundreds of thousands.

A 16U measures 226.3 × 226.3 × 454 mm [[24]](10-sources.md#s24). Four rails at the corners slide in the deployer. Nothing else may stand more than 6.5 mm outside them. The CAD build checks that limit on every run: CS-P16 stows with 5.8 mm.

## SAT GUS in numbers

| | SAT GUS | CS-P16 |
|---|---|---|
| Size | 12U | 16U |
| Mass | About 16 kg | 15.5 kg |
| Solar | Two fixed panels | Five panels, four of them hinged, 133 W |
| Battery | 120 Wh | 160 Wh |
| Pointing | Three wheels, three torque rods, two star trackers | Four wheels, three torque rods, one star tracker |
| Radio | UHF and S-band | UHF and S-band |
| Orbit | About 500 km, sun-synchronous | 500 to 525 km, sun-synchronous |
| Cost | About $5 million over three years | $0.89 to $1.10 million before labour |

SAT GUS figures come from Rober's videos, Tyvak's mission page [[31]](10-sources.md#s31) and press coverage [[32]](10-sources.md#s32).

## Glossary

- **Absorptance.** The share of sunlight a surface takes in. White radiator paint: 0.15 new.
- **Albedo.** The share of sunlight a planet reflects. Earth: about 0.3.
- **Beta angle.** The angle between the Sun and the plane of the orbit. A high beta angle means little or no time in shadow.
- **Dawn-dusk orbit.** A sun-synchronous orbit that rides the line between day and night, in sunlight nearly all year.
- **Emissivity.** How well a surface radiates heat compared with a perfect radiator. White radiator paint: 0.91.
- **Heat pipe.** A sealed tube that moves heat by boiling a fluid at one end and condensing it at the other.
- **Sun-synchronous orbit.** A near-polar orbit that keeps the same angle to the Sun all year.
- **Throttle.** A computer lowering its own power to make less heat.
- **View factor.** The share of a surface's view that another object fills.
