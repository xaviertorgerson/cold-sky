// CS-200 reference satellite. Configuration model, not a build drawing. Units: metres.
// Body frame: +Y to the Sun, solar wings along X, radiator wings along Z.
// Render one part:  openscad -D 'PART="radiator_wing"' -o radiator_wing.stl parts.scad
include <params.scad>

$fn = 20;
PART = "radiator_wing";

// Bus: 3 m frame holding the computer, pumps, power electronics and avionics.
module bus() {
  difference() {
    cube([BUS, BUS, BUS], center = true);
    for (a = [[0, 0, 0], [90, 0, 0], [0, 90, 0]]) rotate(a) for (s = [-1, 1]) translate([0, 0, s * (BUS / 2 - 0.03)]) cube([BUS - 0.5, BUS - 0.5, 0.1], center = true);
  }
}

// Computer: Kyber Galaxy class rack on its cold plates.
module computer() {
  translate([-0.5, -0.6, -0.9]) cube([1.0, 1.2, 1.8]);
  for (z = [-0.8 : 0.2 : 0.8]) translate([-0.52, -0.55, z]) cube([1.04, 1.1, 0.03]);
}

// Solar wing: folds like an accordion. Root at x = 0, cells on the +y face.
module array_wing() {
  n = 13; p = ARRAY_LEN / n;
  for (i = [0 : n - 1]) translate([i * p + 0.03, 0, -ARRAY_H / 2]) cube([p - 0.06, 0.02, ARRAY_H]);
  for (z = [-ARRAY_H / 4, ARRAY_H / 4]) translate([0, -0.12, z - 0.04]) cube([ARRAY_LEN, 0.1, 0.08]);
}

// Yoke between the bus and a solar wing.
module array_yoke() {
  for (z = [-ARRAY_H / 4, ARRAY_H / 4]) hull() {
    translate([0, 0, 0]) cube([0.1, 0.1, 0.1], center = true);
    translate([1.5, 0, z]) cube([0.1, 0.1, 0.1], center = true);
  }
}

// Radiator wing: thin sheet with heat pipes crossing it from a central coolant header.
// Root at z = 0, 6 m wide along y, both faces radiate.
module radiator_wing() {
  n = 5; p = RAD_LEN / n;
  for (i = [0 : n - 1]) translate([-RAD_T / 2, -RAD_W / 2, i * p + 0.03]) cube([RAD_T, RAD_W, p - 0.06]);
  for (s = [-1, 1]) translate([s * 0.05, 0, 0]) cylinder(d = 0.09, h = RAD_LEN);          // supply and return header
  for (z = [0.5 : 1.0 : RAD_LEN]) translate([-RAD_T / 2 - 0.012, -RAD_W / 2 + 0.05, z]) cube([RAD_T + 0.024, RAD_W - 0.1, 0.03]);  // every tenth heat pipe
}

module laser_terminal() { cylinder(d = 0.35, h = 0.3); translate([0, 0, 0.3]) sphere(d = 0.3); }
module antenna() { translate([-1.2, -0.6, 0]) cube([2.4, 1.2, 0.06]); }
module thruster() { cylinder(d1 = 0.12, d2 = 0.22, h = 0.25); }

module part(name) {
  if (name == "bus") bus();
  if (name == "computer") computer();
  if (name == "array_wing") array_wing();
  if (name == "array_yoke") array_yoke();
  if (name == "radiator_wing") radiator_wing();
  if (name == "laser_terminal") laser_terminal();
  if (name == "antenna") antenna();
  if (name == "thruster") thruster();
}

part(PART);
