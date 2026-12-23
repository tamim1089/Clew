"""Bee: small sums behind rows P7.3.3, P7.8.6, P7.8.20. Calculated, nothing simulated."""
n = lambda eps: eps ** 0.5
for wall in (2.0, 2.5):                                  # m, garden wall; eye 1.7 m, 20 m outside it, house g behind it
    for g in (1.5, 4.0): print(f"wall {wall} m, house {g} m behind: house seen only above {wall + (wall - 1.7) * g / 20:.2f} m")
print(f"20 cm block, permittivity 3.5 -> 4.5: depths move {100 * 0.20 * (n(4.5) - n(3.5)):.1f} cm")
print(f"10 cm block wall at permittivity 3.5: marks behind it move {100 * 0.10 * (n(3.5) - 1):.1f} cm")
for wall, g in ((2.0, 4.0), (2.5, 1.5)):                 # P7.3.19: antennas at 2.8 m, 20 m outside a garden wall, house g behind it
    print(f"antennas 2.8 m, wall {wall} m, house {g} m behind: house face seen only above {wall + (wall - 2.8) * g / 20:.2f} m")
