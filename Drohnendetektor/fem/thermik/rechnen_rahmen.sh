#!/usr/bin/env bash
# Wannen-Thermik für den Rahmen-Knoten (RAHMENKNOTEN.md): ohne Nordschild, Schutzgitter (8 % Verschattung), Regenhaube. Aufruf aus sim-toolchain/ (Repository highsand29/Simulations):
#   bash <pfad>/fem/thermik/rechnen.sh
# Vorher: python geometrie.py; python geometrie.py unten; python geometrie.py spalt (STEP-Dateien)
# und die Werkstoffe aus ../materials/ nach sim-toolchain/materials/ kopieren.
set -e
H="$(cd "$(dirname "$0")" && pwd)"; C="$H/wanne.yaml"
run(){ t=$1; shift; python run_case.py "$C" "$@" --tag "$t" | grep -E "GÜLTIG|FEHLER" || true; }

# ---- Bausteine
SCH="--set loads.convection.1.h_W_m2K=2.5 --set loads.convection.1.T_inf_C=40 --set loads.radiation.1.T_inf_C=40"
DM="--set geometry.files.3.material=PESchaum"
LADE="--set loads.surface_flux.0.q_W_m2=720"          # Modul liefert 18 % als Strom
HELL="--set loads.surface_flux.1.q_W_m2=400"          # helle Platte, Absorption 0,4
U=""; for i in 2:wanne 3:daemmung 4:luftwanne 5:pcb 6:akku; do U="$U --set geometry.files.${i%%:*}.file=${i#*:}_u.step"; done
U="$U --set faces.WanneY0.plane.point.1=-280 --set faces.WanneY0.box.1=-281 --set faces.WanneY0.box.4=-279"
U="$U --set faces.WanneY1.plane.point.1=-480 --set faces.WanneY1.box.1=-481 --set faces.WanneY1.box.4=-479"
S=""; for i in 2:wanne 3:daemmung 4:luftwanne 5:pcb 6:akku; do S="$S --set geometry.files.${i%%:*}.file=${i#*:}_s.step"; done
S="$S --set faces.Bottom.plane.point.2=-71 --set faces.WanneY0.box.2=-72 --set faces.WanneY1.box.2=-72"
S="$S --set faces.WanneDeckel={\"plane\":{\"point\":[0,0,-26],\"normal\":[0,0,1]}}"
# hinterlüftet + Akku auf 5 mm Schaumunterlage (eigener Körper, Werkstoffliste komplett ersetzt)
SP="$(echo "$S" | sed 's/_s.step/_sp.step/g') --set geometry.files=[{\"file\":\"platte.step\",\"name\":\"Platte\",\"material\":\"ASA\"},{\"file\":\"modul.step\",\"name\":\"Modul\",\"material\":\"GlasESG\"},{\"file\":\"wanne_sp.step\",\"name\":\"Wanne\",\"material\":\"ASA\"},{\"file\":\"daemmung_sp.step\",\"name\":\"Daemmung\",\"material\":\"PESchaum\"},{\"file\":\"luftwanne_sp.step\",\"name\":\"LuftWanne\",\"material\":\"LUFT\"},{\"file\":\"pcb_sp.step\",\"name\":\"PCB\",\"material\":\"FR4\"},{\"file\":\"akku_sp.step\",\"name\":\"Akku\",\"material\":\"AkkupackLFP\"},{\"file\":\"unterlage_sp.step\",\"name\":\"Unterlage\",\"material\":\"PESchaum\"}]"
UNT='["PlatteUnten","PlatteRx","PlatteRy0","PlatteRy1","Bottom","WanneX","WanneY0","WanneY1"]'
URAD='["PlatteUnten","Bottom","WanneX","WanneY0","WanneY1"]'
# Randbedingungen hinterlüftete Wanne: $1 T_amb, $2 h oben, $3 T Strahlung oben, $4 h unten, $5 T unten,
# $6 h Deckel, $7 T Spaltluft, $8 eps Deckel, $9 T Strahlung Deckel
spalt(){ echo "--set loads.convection=[{\"faces\":[\"Top\",\"ModulRx\",\"ModulRy0\",\"ModulRy1\",\"PlatteOben\"],\"h_W_m2K\":$2,\"T_inf_C\":$1},{\"faces\":$UNT,\"h_W_m2K\":$4,\"T_inf_C\":$5},{\"faces\":[\"WanneDeckel\"],\"h_W_m2K\":$6,\"T_inf_C\":$7}] --set loads.radiation=[{\"faces\":[\"Top\",\"PlatteOben\"],\"emissivity\":0.85,\"T_inf_C\":$3},{\"faces\":$URAD,\"emissivity\":0.9,\"T_inf_C\":$5},{\"faces\":[\"WanneDeckel\"],\"emissivity\":$8,\"T_inf_C\":$9}]"; }
# Randbedingungen hinterlüftete Wanne: $1 T_amb, $2 h oben, $3 T Strahlung oben, $4 h unten, $5 T unten,
WIS="--set geometry.files.4.material=LuftEffWinter --set loads.T_ambient_C=-5"
HEIZ="--set loads.heat_source=Akku --set loads.power_W=0.5"
SPS="${SP//LUFT/LuftEffSommer}"; SPW="${SP//LUFT/LuftEffWinter}"
# Schutzgitter: 8 % weniger Einstrahlung auf Modul und Platte (Werte x 0,92)
LADE_G="--set loads.surface_flux.0.q_W_m2=662 --set loads.surface_flux.1.q_W_m2=736"
SONNE_G="--set loads.surface_flux.0.q_W_m2=396 --set loads.surface_flux.1.q_W_m2=442"
TRUEB_G="--set loads.surface_flux.0.q_W_m2=66 --set loads.surface_flux.1.q_W_m2=74"

# ---- Sommer (35 °C, 1000 W/m²), Akku auf Schaumunterlage, ohne Nordschild (Unterseite 4 W/m²K, Strahlung 35 °C)
run R0_ohne_gitter $SPS $(spalt 35 8.0 30 4.0 35 4.0 42 0.1 70) $LADE
run R1_gitter $SPS $(spalt 35 8.0 30 4.0 35 4.0 42 0.1 70) $LADE_G
run R2_gitter_haube $SPS $(spalt 35 8.0 30 4.0 35 3.0 45 0.1 70) $LADE_G          # Haube bremst den Spalt etwas
run R3_gitter_haube_heiss $SPS $(spalt 35 8.0 30 4.0 35 2.0 55 0.1 70) $LADE_G    # Spaltluft staut sich
run R3_N12 $SPS $(spalt 35 8.0 30 4.0 35 2.0 55 0.1 70) $LADE_G --set mesh.h_max=12
# ---- Winter (-5 °C), ohne Nordschild
run RW_sonne $SPW $WIS $SONNE_G $(spalt -5 12.0 -15 8 -5 8 -5 0.1 -5)
run RW_trueb $SPW $WIS $TRUEB_G $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
run RW_trueb_heiz $SPW $WIS $TRUEB_G $HEIZ $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
