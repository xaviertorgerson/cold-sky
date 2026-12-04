// CS-P16 pathfinder. Every part is a module in its own coordinates. Units: mm.
// Body frame used by the assemblies: +Y to the Sun, Z along the long axis.
// Render one part:  openscad -D 'PART="fin_plate"' -o fin_plate.stl parts.scad
include <params.scad>

$fn = 28;
PART = "fin_plate";

module rbox(s, r = 2) {
  hull() for (x = [r, s[0] - r], y = [r, s[1] - r]) translate([x, y, 0]) cylinder(r = r, h = s[2]);
}

// ---------------------------------------------------------------- structure
// Corner rail. Outer corner at the origin, bus interior toward +x and +y.
// Make four, identical. The two outer faces of the square bar slide in the deployer.
module rail() {
  difference() {
    union() {
      cube([RAIL, RAIL, BZ]);
      translate([RAIL - 0.1, 3.5, 6]) cube([16.1, 2, BZ - 12]);       // flange behind one side panel
      translate([3.5, RAIL - 0.1, 6]) cube([2, 16.1, BZ - 12]);       // flange behind the other
      for (z = [6, BZ - 12]) translate([3.5, 3.5, z]) cube([17, 17, 6]);   // end-frame bosses
    }
    for (z = [27 : 40 : BZ - 20]) {
      translate([RAIL + 9, -0.1, z]) rotate([-90, 0, 0]) cylinder(d = 3.2, h = 12);
      translate([-0.1, RAIL + 9, z]) rotate([0, 90, 0]) cylinder(d = 3.2, h = 12);
    }
    for (z = [5.9, BZ - 12.1]) translate([12, 12, z]) cylinder(d = 2.5, h = 6.2);  // tapped M3
  }
}

// End frame. Centred on the long axis, 6 mm plate. Make two.
module end_frame() {
  difference() {
    translate([-BX / 2, -BY / 2, 0]) cube([BX, BY, 6]);
    for (sx = [-1, 1], sy = [-1, 1]) {
      translate([sx * (BX / 2 - RAIL / 2 + 0.2), sy * (BY / 2 - RAIL / 2 + 0.2), 3]) cube([RAIL + 0.5, RAIL + 0.5, 7], center = true);
      translate([sx * (BX / 2 - 12), sy * (BY / 2 - 12), -0.1]) cylinder(d = 3.2, h = 6.2);
    }
    translate([-75, -75, -0.1]) rbox([150, 150, 6.2], 12);                 // access window
    for (a = [0, 90, 180, 270]) rotate([0, 0, a]) translate([-60, 86, 2]) rbox([120, 16, 4.1], 4);  // pockets
  }
}

// Side shear panel, 1.5 mm sheet. Lies in its own XY plane.
module side_panel(windows = true) {
  difference() {
    cube([PW, PL, 1.5]);
    if (windows) for (i = [0 : 1], j = [0 : 3]) translate([22 + i * 90, 30 + j * 100, -0.1]) rbox([75, 78, 1.7], 8);
    for (y = [19 : 40 : PL]) for (x = [8.85, PW - 8.85]) translate([x, y, -0.1]) cylinder(d = 3.2, h = 1.7);
  }
}
module sun_panel() { side_panel(false); }

// Closeout panel behind the fin, 1 mm sheet.
module closeout() {
  difference() {
    cube([207, 436, 1]);
    for (y = [18 : 80 : 436]) for (x = [5, 202]) translate([x, y, -0.1]) cylinder(d = 3.2, h = 1.2);
  }
}

// Avionics shelf, 3 mm plate, centred.
module shelf() {
  difference() {
    translate([-102.5, -90, 0]) rbox([205, 180, 3], 4);
    for (sx = [-1, 1]) translate([sx * 88 - 9, -70, -0.1]) rbox([18, 140, 3.2], 6);   // harness slots
    translate([-30, -30, -0.1]) rbox([60, 60, 3.2], 8);
    for (sx = [-1, 1], sy = [-1, 1]) translate([sx * 96, sy * 84, -0.1]) cylinder(d = 3.2, h = 3.2);
  }
}

// --------------------------------------------------------------- payload fin
// Fin plate: the radiator. x across (0..FW), s along the fin from the hinge edge (0..FL).
// Outer face at z = 0, module face at z = FT.
module fin_plate() {
  difference() {
    rbox([FW, FL, FT], 3);
    for (sc = MOD_S) translate([FW / 2, sc, 0]) for (sx = [-1, 1], sy = [-1, 1]) {
      translate([sx * 37.5, sy * 44, -0.1]) cylinder(d = 2.5, h = FT + 0.2);   // module, tapped M3
      translate([sx * 59, sy * 50, -0.1]) cylinder(d = 2.5, h = FT + 0.2);     // lid, tapped M3
    }
    for (x = [FW / 2 - 70, FW / 2 + 70], dx = [-9, 9]) translate([x + dx, 7, -0.1]) cylinder(d = 3.2, h = FT + 0.2);  // hinge leaves
    for (s = TIE_S, x = [6.5, FW - 6.5]) translate([x, s, -0.1]) cylinder(d = 2.5, h = FT + 0.2);                  // tie cleats
    for (s = [20, 180, 250, 410], x = [15, FW / 2, FW - 15]) translate([x, s, FT - 0.8]) cylinder(d = 5, h = 1);     // sensor seats
  }
}

// Compute module envelope (bought). Thermal transfer plate at z = 0. Centred.
module jetson() {
  translate([-43.5, -50, 0]) cube([87, 100, 4]);
  translate([-41.5, -48, 3.9]) cube([83, 96, 9.1]);
  translate([-30, -44, 12.9]) cube([60, 9, 3.1]);         // board-to-board connector
}

// Carrier board envelope (bought). Centred.
module carrier() {
  translate([-50, -60, 0]) cube([100, 120, 1.6]);
  translate([-42, 38, 1.5]) cube([30, 16, 6]);
  translate([8, 36, 1.5]) cube([34, 18, 8]);
  translate([-44, -54, 1.5]) cube([20, 12, 5]);
}

// Module lid: radiation shield and radiating skin. 3 mm walls. Centred, open at z = 0.
module lid() {
  difference() {
    union() {
      translate([-54, -64, 0]) rbox([108, 128, 30], 4);
      for (sx = [-1, 1], sy = [-1, 1]) hull() {
        translate([sx * 59, sy * 50, 0]) cylinder(d = 10, h = 3);
        translate([sx * 52, sy * 50, 0]) cylinder(d = 10, h = 3);
      }
    }
    translate([-51, -61, -0.1]) rbox([102, 122, 27.1], 3);
    for (sx = [-1, 1], sy = [-1, 1]) translate([sx * 59, sy * 50, -0.1]) cylinder(d = 3.2, h = 3.2);
    translate([-10, -64.5, -0.1]) cube([20, 5, 5]);      // harness exit toward the hinge
  }
}

// Fin hinge, bus side: base, two knuckles and the pin. Axis along x through the origin.
module hinge_base() {
  difference() {
    union() {
      translate([-17, -1, -7]) cube([34, 12, 4]);                       // foot on the end frame
      for (x = [-17, 11]) hull() {
        translate([x, 0, 0]) rotate([0, 90, 0]) cylinder(d = 9, h = 6);
        translate([x, -1, -7]) cube([6, 10, 2]);
      }
      translate([-19, 0, 0]) rotate([0, 90, 0]) cylinder(d = 4, h = 38);   // pin
    }
    for (x = [-9, 9]) translate([x, 6, -7.1]) cylinder(d = 3.2, h = 4.2);
  }
}

// Fin hinge, fin side: leaf with one knuckle. Drawn in the deployed position (leaf toward -y).
module hinge_leaf() {
  difference() {
    union() {
      hull() {
        translate([-10.5, 0, 0]) rotate([0, 90, 0]) cylinder(d = 9, h = 21);
        translate([-10.5, -6, -3.5]) cube([21, 2, 2]);
      }
      translate([-14, -18, -3.5]) cube([28, 14, 2]);
    }
    translate([-11, 0, 0]) rotate([0, 90, 0]) cylinder(d = 4.2, h = 22);
    for (x = [-9, 9]) translate([x, -10, -3.6]) cylinder(d = 3.2, h = 2.2);
  }
}

// Tie cleat on the fin edge: the hold-down cord passes through the eye.
module tie_cleat() {
  difference() {
    union() { translate([-5, -6, 0]) cube([10, 12, 3]); translate([0, 0, 3]) rotate([90, 0, 0]) cylinder(d = 8, h = 4, center = true); }
    translate([0, 0, 4.5]) rotate([90, 0, 0]) cylinder(d = 2.5, h = 6, center = true);
    translate([0, 0, -0.1]) cylinder(d = 2.7, h = 2);
  }
}

// Cord cutter: bracket with two redundant heater resistors.
module cutter() {
  difference() {
    translate([-9, -7, 0]) rbox([18, 14, 10], 2);
    translate([-10, 0, 6.5]) rotate([0, 90, 0]) cylinder(d = 2.5, h = 20);
    for (x = [-5, 5]) translate([x, 0, -0.1]) cylinder(d = 2.7, h = 4);
  }
  for (x = [-4, 4]) translate([x, 0, 6.5]) rotate([90, 0, 0]) cylinder(d = 3, h = 9, center = true);
}

// Coating coupon on a thin-walled insulating post. Sample face at z = 0..1.2.
module coupon() {
  cylinder(d = 14, h = 1.2);
  translate([0, 0, -3]) difference() { cylinder(d = 5, h = 3); translate([0, 0, -0.1]) cylinder(d = 4, h = 3.2); }
  translate([0, 0, -4]) cylinder(d = 9, h = 1);
}

// ---------------------------------------------------------------------- power
// Solar panel: substrate with 30 cells (5 x 6, each 39.55 x 69.11 mm). Cells on the +z face.
module solar_panel() {
  cube([PW, PL, 2]);
  for (i = [0 : 4], j = [0 : 5]) translate([2.025 + i * 40.35, 9.65 + j * 69.91, 1.95]) cube([39.55, 69.11, 0.35]);
}

// Spring hinge for the solar wings. Axis along z through the origin; the leaf bolts to the back of a panel.
module panel_hinge() {
  cylinder(d = 5, h = 16, center = true);
  translate([0, -5, -8]) cube([13.5, 2, 16]);
  translate([0, -5, -8]) cube([2, 5, 16]);
}

module battery() { translate([-75, -47.5, 0]) rbox([150, 95, 62], 3); for (x = [-55, 55]) translate([x, 0, 61.9]) cylinder(d = 8, h = 3); }
module board(h = 14) { translate([-48, -45, 0]) cube([96, 90, 1.6]); translate([-40, -38, 1.5]) cube([80, 76, h - 1.5]); for (sx = [-1, 1], sy = [-1, 1]) translate([sx * 44, sy * 41, -5]) cylinder(d = 4.5, h = h + 5); }
module eps() { board(24); }
module obc() { board(12); }
module uhf_radio() { board(15); }
module sband_tx() { board(20); }
module wheel() { cylinder(d = 46, h = 24); translate([-25, -25, -2]) rbox([50, 50, 2], 3); }
module torquer() { cylinder(d = 10, h = 90); for (z = [4, 80]) translate([-7, -7, z]) cube([14, 14, 6]); }
module star_tracker() { translate([-27.5, -27.5, 0]) rbox([55, 55, 40], 3); translate([0, 0, 39.9]) cylinder(d1 = 34, d2 = 50, h = 56); }
module gnss() { translate([-17.5, -17.5, 0]) cube([35, 35, 6]); }
module sband_patch() { translate([-30, -30, 0]) cube([60, 60, 3]); translate([-23, -23, 2.9]) cube([46, 46, 2]); }
module uhf_antenna() {
  translate([-49, -49, 0]) rbox([98, 98, 5], 3);
  for (a = [0, 90, 180, 270]) rotate([0, 0, a]) translate([40, -3, 2]) cube([172, 6, 0.4]);    // deployed tapes
}

module part(name) {
  if (name == "rail") rail();
  if (name == "end_frame") end_frame();
  if (name == "side_panel") side_panel();
  if (name == "sun_panel") sun_panel();
  if (name == "closeout") closeout();
  if (name == "shelf") shelf();
  if (name == "fin_plate") fin_plate();
  if (name == "jetson") jetson();
  if (name == "carrier") carrier();
  if (name == "lid") lid();
  if (name == "hinge_base") hinge_base();
  if (name == "hinge_leaf") hinge_leaf();
  if (name == "tie_cleat") tie_cleat();
  if (name == "cutter") cutter();
  if (name == "coupon") coupon();
  if (name == "solar_panel") solar_panel();
  if (name == "panel_hinge") panel_hinge();
  if (name == "battery") battery();
  if (name == "eps") eps();
  if (name == "obc") obc();
  if (name == "uhf_radio") uhf_radio();
  if (name == "sband_tx") sband_tx();
  if (name == "wheel") wheel();
  if (name == "torquer") torquer();
  if (name == "star_tracker") star_tracker();
  if (name == "gnss") gnss();
  if (name == "sband_patch") sband_patch();
  if (name == "uhf_antenna") uhf_antenna();
}

part(PART);
