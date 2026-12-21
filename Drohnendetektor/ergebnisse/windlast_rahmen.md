# Windlast Rahmen-Knoten (fem/wind, Toolchain beamshell)

Böengeschwindigkeitsdruck q_p = 0,65 kN/m² (Windzone 2 Binnenland, h ≤ 10 m), Platte c = 1,2 (195 N normal), Rohre c = 1,2. Lagerung: 4 Füße unverschieblich (Erdanker), ohne Spreizseil, Scharnier biegesteif. Reaktionen = Kraft des Bodens auf den Fuß (Fz < 0: Anker auf Zug). Für Windzone 4 bzw. Küste (q_p ≈ 0,95 kN/m²) Windanteile × 1.46.

## Fußkräfte

| Lastfall | Fuß Süd-Ost: Fx / Fy / Fz [N] | Fuß Süd-West: Fx / Fy / Fz [N] | Fuß Nord-Ost: Fx / Fy / Fz [N] | Fuß Nord-West: Fx / Fy / Fz [N] | größte Zugkraft im Anker [N] | Spreizkraft je Seite [N] |
|---|---|---|---|---|---|---|
| Eigengewicht | 0 / 8 / 17 | -0 / 8 / 17 | 1 / -8 / 8 | -1 / -8 / 8 | 0 | 8 |
| Wind aus Süden + G | 1 / -30 / 44 | -1 / -30 / 44 | 10 / -67 / 50 | -10 / -67 / 50 | 0 | 18 |
| Wind aus Norden + G | -0 / 47 / -10 | 0 / 47 / -11 | -8 / 51 / -34 | 8 / 51 / -33 | 34 | 2 |
| Wind aus Osten + G | 10 / 0 / 9 | 9 / 16 / 25 | 11 / -0 / 0 | 8 / -16 / 16 | 0 | 8 |

## Spannungen und Verformung

| Lastfall | Rahmen Süd σ_v p99 / max [MPa] | Rahmen Nord | Querstreben | Laschen | Achse | größte Verschiebung [mm] |
|---|---|---|---|---|---|---|
| Eigengewicht | 3 / 3 | 2 / 3 | 0 / 0 | 4 / 4 | 4 / 4 | 0.18 |
| Wind aus Süden + G | 29 / 29 | 19 / 22 | 1 / 1 | 31 / 31 | 32 / 33 | 1.78 |
| Wind aus Norden + G | 23 / 23 | 14 / 17 | 1 / 1 | 23 / 24 | 23 / 25 | 1.41 |
| Wind aus Osten + G | 5 / 6 | 4 / 5 | 8 / 9 | 4 / 4 | 5 / 5 | 0.47 |

## Netzstudie (Wind aus Norden)

| Netz h_beam [mm] | Rahmen Süd σ_v max [MPa] | größte Verschiebung [mm] |
|---|---|---|
| 30 | 22.7 | 1.402 |
| 15 | 22.8 | 1.406 |
| 7.5 | 23.0 | 1.410 |
