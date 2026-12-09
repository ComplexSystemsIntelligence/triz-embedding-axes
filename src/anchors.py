"""Pole sentences for zero-shot semantic-projection axes (no chemistry names)."""
ANCHORS = {
 "A": {
  "high": ["This battery stores a large amount of energy for its mass.",
           "The pack offers very high specific energy, so the device stays small and light.",
           "A compact, lightweight battery with long runtime per charge.",
           "High gravimetric energy density allows long range without a heavy pack.",
           "The cells pack a lot of energy into little weight.",
           "Its excellent energy-to-weight ratio suits weight-critical products."],
  "low":  ["This battery stores little energy for its mass.",
           "The pack has low specific energy, so it is bulky and heavy for the energy delivered.",
           "A large, heavy battery with short runtime per charge.",
           "Low gravimetric energy density makes the pack heavy for the range it gives.",
           "The cells hold only a modest amount of energy for their weight.",
           "Its poor energy-to-weight ratio limits it to applications where weight does not matter."]},
 "B": {
  "high": ["This battery withstands a very large number of charge and discharge cycles.",
           "The cells keep their capacity after many years of deep daily cycling.",
           "Exceptionally long cycle life with very slow capacity fade.",
           "A robust, durable battery that tolerates repeated deep discharges.",
           "The pack ages slowly and rarely needs replacement.",
           "Its cycling endurance is outstanding even under demanding duty."],
  "low":  ["This battery tolerates only a limited number of charge and discharge cycles.",
           "The cells lose capacity quickly under deep daily cycling.",
           "Short cycle life with rapid capacity fade.",
           "A fragile battery that degrades when repeatedly deeply discharged.",
           "The pack ages quickly and needs frequent replacement.",
           "Its cycling endurance is poor under demanding duty."]},
}
