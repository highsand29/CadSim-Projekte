#!/usr/bin/env bash
# Wannen-Thermik Rahmen-Knoten mit voller Platte (Modul 470 x 440) und grosser flacher Wanne (340 x 220),
# Akku 3 x 26650 (G3) bzw. 6 x 26650 (G6) neben der Platine (PUFFER.md). Aufruf aus sim-toolchain/:
#   bash <pfad>/fem/thermik/rechnen_gross.sh     (vorher: python geometrie.py gross; python geometrie.py gross 6)
set -e
H="$(cd "$(dirname "$0")" && pwd)"
C="$H/wanne.yaml"
run(){ t=$1; shift; python run_case.py "$C" "$@" --tag "$t" | grep -E "GÜLTIG|FEHLER" || true; }
UNT='["PlatteUnten","PlatteRx","PlatteRy0","PlatteRy1","Bottom","WanneX","WanneY0","WanneY1"]'
URAD='["PlatteUnten","Bottom","WanneX","WanneY0","WanneY1"]'
spalt(){ echo "--set loads.convection=[{\"faces\":[\"Top\",\"ModulRx\",\"ModulRy0\",\"ModulRy1\",\"PlatteOben\"],\"h_W_m2K\":$2,\"T_inf_C\":$1},{\"faces\":$UNT,\"h_W_m2K\":$4,\"T_inf_C\":$5},{\"faces\":[\"WanneDeckel\"],\"h_W_m2K\":$6,\"T_inf_C\":$7}] --set loads.radiation=[{\"faces\":[\"Top\",\"PlatteOben\"],\"emissivity\":0.85,\"T_inf_C\":$3},{\"faces\":$URAD,\"emissivity\":0.9,\"T_inf_C\":$5},{\"faces\":[\"WanneDeckel\"],\"emissivity\":$8,\"T_inf_C\":$9}]"; }
geo(){ n=$1; LUFT=$2; echo "--set geometry.files=[{\"file\":\"platte.step\",\"name\":\"Platte\",\"material\":\"ASA\"},{\"file\":\"modul_g$n.step\",\"name\":\"Modul\",\"material\":\"GlasESG\"},{\"file\":\"wanne_g$n.step\",\"name\":\"Wanne\",\"material\":\"ASA\"},{\"file\":\"daemmung_g$n.step\",\"name\":\"Daemmung\",\"material\":\"PESchaum\"},{\"file\":\"luftwanne_g$n.step\",\"name\":\"LuftWanne\",\"material\":\"$LUFT\"},{\"file\":\"pcb_g$n.step\",\"name\":\"PCB\",\"material\":\"FR4\"},{\"file\":\"akku_g$n.step\",\"name\":\"Akku\",\"material\":\"AkkupackLFP\"},{\"file\":\"unterlage_g$n.step\",\"name\":\"Unterlage\",\"material\":\"PESchaum\"}]"; }
F="--set faces.ModulRx.plane.point.0=235 --set faces.ModulRx.box=[234,-471,-0.01,236,-29,3.3]"
F="$F --set faces.ModulRy0.plane.point.1=-30 --set faces.ModulRy0.box=[-1,-31,-0.01,236,-29,3.3]"
F="$F --set faces.ModulRy1.plane.point.1=-470 --set faces.ModulRy1.box=[-1,-471,-0.01,236,-469,3.3]"
F="$F --set faces.WanneX.plane.point.0=170 --set faces.Bottom.plane.point.2=-71"
F="$F --set faces.WanneY0.box=[-1,-61,-72,171,-59,-5.99] --set faces.WanneY1.plane.point.1=-280 --set faces.WanneY1.box=[-1,-281,-72,171,-279,-5.99]"
F="$F --set faces.WanneDeckel={\"plane\":{\"point\":[0,0,-26],\"normal\":[0,0,1]}}"
# Schutzgitter 8 % Verschattung; Laden: Modul gibt 18 % als Strom ab (wie rechnen_rahmen.sh)
LADE_G="--set loads.surface_flux.0.q_W_m2=662 --set loads.surface_flux.1.q_W_m2=736"
TRUEB_G="--set loads.surface_flux.0.q_W_m2=66 --set loads.surface_flux.1.q_W_m2=74"
WIS="--set loads.T_ambient_C=-5"
for n in 3 6; do
  run G${n}_sommer $(geo $n LuftEffSommer) $F $LADE_G $(spalt 35 8.0 30 4.0 35 3.0 45 0.1 70)
  run G${n}_sommer_stau $(geo $n LuftEffSommer) $F $LADE_G $(spalt 35 8.0 30 4.0 35 2.0 55 0.1 70)
  run G${n}_winter_trueb $(geo $n LuftEffWinter) $F $WIS $TRUEB_G $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
done
run G3_winter_heiz $(geo 3 LuftEffWinter) $F $WIS $TRUEB_G --set loads.heat_source=Akku --set loads.power_W=0.5 $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
run G6_winter_heiz $(geo 6 LuftEffWinter) $F $WIS $TRUEB_G --set loads.heat_source=Akku --set loads.power_W=1.0 $(spalt -5 12.0 -8 8 -5 8 -5 0.1 -5)
run G6_sommer_stau_N12 $(geo 6 LuftEffSommer) $F $LADE_G $(spalt 35 8.0 30 4.0 35 2.0 55 0.1 70) --set mesh.h_max=12
