<!-- Generated from docs/src/01-physics.md by tools/content.py. Edit the source, not this file. -->

# How heat leaves a spacecraft

> In orbit there is no air to carry heat away. Every watt the chips burn has to leave as infrared light. One equation decides how much surface that takes.

## One equation

A warm surface in vacuum radiates power in proportion to its area and to the fourth power of its absolute temperature:

**P = ε × σ × A × T⁴**

ε is the emissivity of the surface, between 0 and 1. White radiator paint reaches 0.91 [[34]](10-sources.md#s34). σ is the Stefan-Boltzmann constant, A is the area and T is the temperature in kelvin.

The fourth power does the work. A radiator at 60 °C sheds more than twice what the same radiator sheds at 0 °C.

| Surface temperature | Radiated per m² of one face, ε = 0.9 |
|---|---:|
| 0 °C | 284 W |
| 20 °C | 377 W |
| 45 °C | 523 W |
| 60 °C | 629 W |
| 100 °C | 989 W |


## Why the Space Station's radiators look enormous

Most people picture the International Space Station: wide white panels for a modest heat load. The Station rejects about 70 kW across 422 m² of radiator, or 166 W per m² [[3]](10-sources.md#s3). Its coolant runs cold because it keeps a crew cabin at room temperature.

AI servers are different. Liquid-cooled racks accept coolant at 45 °C and return it near 60 °C [[2]](10-sources.md#s2). A radiator fed with that coolant runs at 41 to 56 °C across its surface, and it radiates from both faces. The reference design in this project rejects 606 W per m² of panel in its worst case, about 3.6 times the Station's figure.

SpaceX's published AI1 design carries 160 m² of radiator for 175 kW of average compute [[3]](10-sources.md#s3). That is a higher flux than this project assumes.

## What the radiator has to fight

A radiator also absorbs. Four sources matter in low Earth orbit.

- **Earth's own glow.** The planet is a warm body that fills almost half the sky. It emits about 237 W per m² in the infrared.
- **Sunlight reflected from Earth.** Clouds, ice and oceans send back about 30% of the sunlight that reaches them.
- **Direct sunlight.** 1,361 W per m² at Earth's distance from the Sun.
- **Warm neighbours.** The back of a solar array runs near 50 °C and glows at anything that can see it.

The [thermal proof](03-thermal.md) counts each of these for the reference design, watt by watt.

## The edge-on idea

White paint absorbs 15 to 30% of the sunlight that lands on it. A radiator that faces the Sun takes in 200 to 400 W per m², which cancels much of what it radiates.

The fix is geometry. Hold the radiator so that its faces run parallel to the Sun's rays. The Sun then sees only the radiator's thin edge, like a knife blade pointed at a lamp. The solar array has to face the Sun squarely, so the radiator stands at right angles to the array.

Sunlight then reaches the radiator only through small leaks: a pointing error of a degree or two, the thin sunward edge, and light scattered from the array.

Earth is harder to hide from because it is close and wide. The design budgets for it.

## Ideas that lose the trade

- **A heat pump.** Pumping heat up to a hotter radiator shrinks the radiator. The compressor needs power, and that power needs more solar array. With coolant already at 45 to 60 °C, the added array outweighs the radiator it saves.
- **Turning waste heat back into electricity.** Heat at 60 °C dumped to a radiator near 0 °C has a theoretical conversion limit of 18%. Real machines reach a fraction of that. The generator would weigh more than the solar array it replaces.
- **Sharing heat with the solar array.** The array runs near 52 °C, hotter than the coolant coming back from the radiator. It has no cold to offer.
