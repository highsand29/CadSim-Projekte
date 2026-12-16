#!/usr/bin/env bash
# Alle Läufe der Wannen-Thermik (THERMIK.md). Aufruf aus sim-toolchain/ (Repository highsand29/Simulations):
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

# ---- Sommer (35 °C, 1000 W/m² auf Modulebene)
run S0; run S1 $SCH; run S0_still --set loads.convection.0.h_W_m2K=4; run S1_still $SCH --set loads.convection.0.h_W_m2K=4
run S0_daemm $DM; run S1_daemm $SCH $DM; run S0_lade $LADE; run S1_lade $SCH $LADE; run S1_lade_daemm $SCH $LADE $DM
run S1_cav10 --set loads.convection.1.h_W_m2K=2.5 --set loads.convection.1.T_inf_C=45 --set loads.radiation.1.T_inf_C=45
run S1_hell_lade $SCH $HELL $LADE
run N12 --set mesh.h_max=12; run N5 --set mesh.h_max=5 --set mesh.h_min=0.8
run U1 $U $SCH; run U1_lade $U $SCH $LADE; run U1_hell $U $SCH $HELL; run U1_hell_lade $U $SCH $HELL $LADE
run U1_hell_daemm $U $SCH $HELL $DM; run U1_hell_daemm_lade $U $SCH $HELL $DM $LADE; run U0_hell_lade $U $HELL $LADE
run U1_hell_N12 $U $SCH $HELL --set mesh.h_max=12; run U1_hell_N5 $U $SCH $HELL --set mesh.h_max=5 --set mesh.h_min=0.8
P1="$(spalt 35 8.0 30 2.5 40 3.0 45 0.1 70)"
run P1 $S $P1; run P1_lade $S $P1 $LADE; run P1_daemm $S $P1 $DM; run P1_daemm_lade $S $P1 $DM $LADE
run P1_heiss_daemm_lade $S $(spalt 35 8.0 30 2.5 40 2.0 55 0.9 70) $DM $LADE
run P0_daemm_lade $S $(spalt 35 8.0 30 4.0 35 4.0 42 0.1 70) $DM $LADE     # ohne Schild (Strahlung unten 35 statt 38 °C)
run P1_daemm_lade_N12 $S $P1 $DM $LADE --set mesh.h_max=12
run P1_daemm_lade_N5 $S $P1 $DM $LADE --set mesh.h_max=5 --set mesh.h_min=0.8

# ---- Winter (-5 °C); Sonne 600 W/m² (Modul lädt), trüb 100 W/m², Heizung 1 W im Akku (Halbmodell 0,5 W)
WI="--set geometry.files.4.material=LuftEffWinter --set loads.T_ambient_C=-5 --set loads.convection.0.h_W_m2K=12 --set loads.convection.0.T_inf_C=-5 --set loads.radiation.0.T_inf_C=-15"
OHNE="--set loads.convection.1.h_W_m2K=8 --set loads.convection.1.T_inf_C=-5 --set loads.radiation.1.T_inf_C=-5"
MIT="--set loads.convection.1.h_W_m2K=3 --set loads.convection.1.T_inf_C=-3 --set loads.radiation.1.T_inf_C=-3"
SONNE_H="--set loads.surface_flux.0.q_W_m2=430 --set loads.surface_flux.1.q_W_m2=240"
SONNE_D="--set loads.surface_flux.0.q_W_m2=430 --set loads.surface_flux.1.q_W_m2=480"
TRUEB_H="--set loads.surface_flux.0.q_W_m2=72 --set loads.surface_flux.1.q_W_m2=40 --set loads.radiation.0.T_inf_C=-8"
TRUEB_D="--set loads.surface_flux.0.q_W_m2=72 --set loads.surface_flux.1.q_W_m2=80"
HEIZ="--set loads.heat_source=Akku --set loads.power_W=0.5"
run W0_sonne $U $WI $DM $OHNE $SONNE_H; run W1_sonne $U $WI $DM $MIT $SONNE_H
run W0_trueb $U $WI $DM $OHNE $TRUEB_H; run W1_trueb $U $WI $DM $MIT $TRUEB_H
run W0_trueb_heiz $U $WI $DM $OHNE $TRUEB_H $HEIZ; run W1_trueb_heiz $U $WI $DM $MIT $TRUEB_H $HEIZ
run W1L_trueb $U $WI --set geometry.files.3.material=LuftEffWinter $MIT $TRUEB_H
run W1L_trueb_heiz $U $WI --set geometry.files.3.material=LuftEffWinter $MIT $TRUEB_H $HEIZ
run W1_nacht_heiz $U $WI $DM $MIT --set loads.surface_flux.0.q_W_m2=0 --set loads.surface_flux.1.q_W_m2=0 --set loads.radiation.0.T_inf_C=-25 $HEIZ
WIS="--set geometry.files.4.material=LuftEffWinter --set loads.T_ambient_C=-5"
run PW1_sonne $S $WIS $DM $SONNE_D $(spalt -5 12.0 -15 3 -3 3 -3 0.1 -3)
run PW0_sonne $S $WIS $DM $SONNE_D $(spalt -5 12.0 -15 8 -5 8 -5 0.1 -5)
run PW1_trueb $S $WIS $DM $TRUEB_D $(spalt -5 12.0 -8 3 -3 3 -3 0.1 -3)
run PW1_trueb_heiz $S $WIS $DM $TRUEB_D $HEIZ $(spalt -5 12.0 -8 3 -3 3 -3 0.1 -3)
run PW0_trueb_heiz $S $WIS $DM $TRUEB_D $HEIZ $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
run SW1_trueb_heiz $WI $DM $TRUEB_D $HEIZ --set loads.radiation.0.T_inf_C=-8 --set loads.convection.1.h_W_m2K=3 --set loads.convection.1.T_inf_C=-3 --set loads.radiation.1.T_inf_C=-3
run SW1_sonne $WI $DM $SONNE_D --set loads.convection.1.h_W_m2K=3 --set loads.convection.1.T_inf_C=-3 --set loads.radiation.1.T_inf_C=-3

# ---- Akku auf 5 mm Schaumunterlage (hinterlüftete Wanne, mit Dämmung)
SPS="${SP//LUFT/LuftEffSommer}"; SPW="${SP//LUFT/LuftEffWinter}"
run Q1_lade $SPS $(spalt 35 8.0 30 2.5 40 3.0 45 0.1 70) $LADE
run Q1_heiss_lade $SPS $(spalt 35 8.0 30 2.5 40 2.0 55 0.9 70) $LADE
run QW1_sonne $SPW $WIS $SONNE_D $(spalt -5 12.0 -15 3 -3 3 -3 0.1 -3)
run QW1_trueb $SPW $WIS $TRUEB_D $(spalt -5 12.0 -8 3 -3 3 -3 0.1 -3)
run QW1_trueb_heiz $SPW $WIS $TRUEB_D $HEIZ $(spalt -5 12.0 -8 3 -3 3 -3 0.1 -3)
run QW0_trueb_heiz $SPW $WIS $TRUEB_D $HEIZ $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
run QW0_trueb $SPW $WIS $TRUEB_D $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
run PW0_trueb $S $WIS $DM $TRUEB_D $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
