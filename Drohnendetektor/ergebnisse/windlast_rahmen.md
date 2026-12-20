# Windlast Rahmen-Knoten (fem/wind, Toolchain beamshell)

Böengeschwindigkeitsdruck q_p = 0,65 kN/m² (Windzone 2 Binnenland, h ≤ 10 m), Platte c = 1,2 (195 N normal), Rohre c = 1,2. Lagerung: 4 Füße unverschieblich (Erdanker), ohne Spreizseil, Scharnier biegesteif. Reaktionen = Kraft des Bodens auf den Fuß (Fz < 0: Anker auf Zug). Für Windzone 4 bzw. Küste (q_p ≈ 0,95 kN/m²) Windanteile × 1.46.

## Fußkräfte

| Lastfall | Fuß Süd-Ost: Fx / Fy / Fz [N] | Fuß Süd-West: Fx / Fy / Fz [N] | Fuß Nord-Ost: Fx / Fy / Fz [N] | Fuß Nord-West: Fx / Fy / Fz [N] | größte Zugkraft im Anker [N] | Spreizkraft je Seite [N] |
|---|---|---|---|---|---|---|
| Eigengewicht | -0 / 5 / 10 | 0 / 5 / 11 | 0 / -5 / 6 | -0 / -5 / 6 | 0 | 5 |
| Wind aus Süden + G | -1 / -35 / 37 | 2 / -35 / 37 | 6 / -63 / 48 | -6 / -63 / 48 | 0 | 14 |
| Wind aus Norden + G | 1 / 46 / -16 | -1 / 45 / -16 | -5 / 52 / -37 | 6 / 52 / -36 | 37 | 3 |
| Wind aus Osten + G | 9 / -3 / 3 | 10 / 13 / 18 | 10 / 3 / -2 | 9 / -13 / 14 | 2 | 5 |

## Spannungen und Verformung

| Lastfall | Rahmen Süd σ_v p99 / max [MPa] | Rahmen Nord | Querstreben | Laschen | Achse | größte Verschiebung [mm] |
|---|---|---|---|---|---|---|
| Eigengewicht | 2 / 2 | 1 / 1 | 0 / 0 | 3 / 3 | 7 / 7 | 0.11 |
| Wind aus Süden + G | 28 / 28 | 15 / 17 | 2 / 2 | 31 / 31 | 91 / 94 | 1.72 |
| Wind aus Norden + G | 24 / 24 | 13 / 15 | 2 / 2 | 26 / 27 | 78 / 80 | 1.50 |
| Wind aus Osten + G | 4 / 5 | 3 / 4 | 8 / 9 | 3 / 3 | 8 / 8 | 0.47 |

## Netzstudie (Wind aus Norden)

| Netz h_beam [mm] | Rahmen Süd σ_v max [MPa] | größte Verschiebung [mm] |
|---|---|---|
| 30 | 24.4 | 1.499 |
| 15 | 24.4 | 1.503 |
| 7.5 | 24.6 | 1.507 |
