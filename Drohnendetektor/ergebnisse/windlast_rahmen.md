# Windlast Rahmen-Knoten (fem/wind, Toolchain beamshell)

Böengeschwindigkeitsdruck q_p = 0,65 kN/m² (Windzone 2 Binnenland, h ≤ 10 m), Platte c = 1,2 (195 N normal), Rohre c = 1,2. Lagerung: 4 Füße unverschieblich (Erdanker), ohne Spreizseil, Scharnier biegesteif. Reaktionen = Kraft des Bodens auf den Fuß (Fz < 0: Anker auf Zug). Für Windzone 4 bzw. Küste (q_p ≈ 0,95 kN/m²) Windanteile × 1.46.

## Fußkräfte

| Lastfall | Fuß Süd-Ost: Fx / Fy / Fz [N] | Fuß Süd-West: Fx / Fy / Fz [N] | Fuß Nord-Ost: Fx / Fy / Fz [N] | Fuß Nord-West: Fx / Fy / Fz [N] | größte Zugkraft im Anker [N] | Spreizkraft je Seite [N] |
|---|---|---|---|---|---|---|
| Eigengewicht | 0 / 6 / 11 | -0 / 6 / 11 | 1 / -6 / 6 | -1 / -6 / 6 | 0 | 6 |
| Wind aus Süden + G | 1 / -33 / 38 | -1 / -33 / 39 | 10 / -65 / 48 | -10 / -65 / 48 | 0 | 16 |
| Wind aus Norden + G | -0 / 44 / -16 | 0 / 44 / -17 | -8 / 53 / -36 | 8 / 53 / -35 | 36 | 4 |
| Wind aus Osten + G | 10 / -2 / 3 | 9 / 14 / 19 | 10 / 2 / -2 | 9 / -14 / 14 | 2 | 6 |

## Spannungen und Verformung

| Lastfall | Rahmen Süd σ_v p99 / max [MPa] | Rahmen Nord | Querstreben | Laschen | Achse | größte Verschiebung [mm] |
|---|---|---|---|---|---|---|
| Eigengewicht | 2 / 2 | 1 / 2 | 0 / 0 | 2 / 2 | 3 / 3 | 0.11 |
| Wind aus Süden + G | 27 / 27 | 18 / 21 | 1 / 1 | 29 / 30 | 30 / 31 | 1.70 |
| Wind aus Norden + G | 24 / 24 | 15 / 18 | 1 / 1 | 25 / 25 | 25 / 26 | 1.48 |
| Wind aus Osten + G | 4 / 5 | 4 / 4 | 8 / 9 | 3 / 3 | 4 / 4 | 0.47 |

## Netzstudie (Wind aus Norden)

| Netz h_beam [mm] | Rahmen Süd σ_v max [MPa] | größte Verschiebung [mm] |
|---|---|---|
| 30 | 23.9 | 1.480 |
| 15 | 24.0 | 1.484 |
| 7.5 | 24.2 | 1.487 |
