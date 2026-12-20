# Mikrofonwahl

Stand 16.12.2026. Rechnung: `sim/mikrofonwahl.py` → `ergebnisse/mikrofonwahl.md`. Kapsel: `KAPSELN.md` (Konzept C, Sinterkuppel aus rußstabilisiertem, grobporigem PE).

## Ergebnis

**Empfehlung: digitale MEMS-Mikrofone mit PDM-Ausgang, an allen 6 Plätzen dasselbe Modell, Infineon IM72D128VV01.**
Zweitquelle: TDK T5838. Kein Elektret.

## Elektret oder MEMS

| | Elektret (ECM) | MEMS (digital, PDM) |
|---|---|---|
| Eigenrauschen | sehr gut bei großen Kapseln (Ø10 mm: bis ca. 80 dB SNR) | 62–73 dB(A) üblich, optisch (sensiBel) 80 dB |
| Langzeitstabilität | Folienmembran nimmt Feuchte auf: Empfindlichkeit und Phase ändern sich mit Feuchte (ca. 0,05 dB je % r. F. in einem Patent) und Temperatur (bis ±4 dB über den Temperaturbereich, Herstellerforum, nicht belegt) | Siliziummembran: kaum Feuchte- und Temperaturdrift (ca. ±0,5 dB), enge Serienstreuung (±1 dB) |
| Gleichlauf im Array | ab Werk gut, im Feld driftend | ab Werk eng, bleibt stabil |
| Elektronik | Vorverstärker + 6 ADC-Kanäle nötig, analoge Kabel zu den Stützen störanfällig | PDM direkt in die MDF des STM32U5, digitale Kabel, kein ADC |
| Fertigung | meist Handlöten / Stecker | Reflow-Lötung auf die Kapselplatine |
| Größe, Preis | Ø6–10 mm, 0,3–1 € | 4 × 3 × 1,2 mm (IM72D128), 0,4–1,5 € |

Der Ausschlag gibt die **Laufzeitstabilität über Jahre im Freien**. Elektret gewinnt nur beim Eigenrauschen, und das rechnet sich nicht (siehe unten).

## Was das Eigenrauschen bringt

Array aus 6 Mikrofonen dauerhaft aktiv (wie in `KOSTEN.md`), Drohne schwebt in 50 m Höhe, Erkennungskriterium wie in `netzkosten.py`:

| Mikrofon | SNR | SSE 0,76 kg: sehr ruhig 25 dB(A) | ländlich Nacht 30 | ländlich Tag 40 |
|---|---|---|---|---|
| einfach (MSM261, Low-Power) | 62 | 602 m | 534 m | 304 m |
| MSM261 / IM66D130 | 64,5 | 690 m | 572 m | 304 m |
| TDK T5838 | 68 | 791 m | 623 m | 310 m |
| **Infineon IM72D128VV01** | **71,5** | **862 m** | **645 m** | **310 m** |
| Infineon IM73D122 | 73 | 877 m | 656 m | 315 m |
| sensiBel SBM100B (optisch) | 80 | 923 m | 667 m | 315 m |

- **Tagsüber ist das Mikrofon egal.** Bei 40 dB(A) überdeckt der Umgebungslärm das Eigenrauschen jedes Mikrofons. Das Netz in `KOSTEN.md` ist auf den Tag ausgelegt; seine Knotenzahl ändert sich durch die Mikrofonwahl also nicht.
- **Nachts und an ruhigen Orten zählt es.**
  - In einer stillen Nacht reicht das IM72D128VV01 43 % weiter als ein einfaches Mikrofon und 9 % weiter als der T5838.
  - Die überwachte Fläche wächst mit dem Quadrat der Reichweite: gegenüber dem einfachen Mikrofon etwa das Doppelte, gegenüber dem T5838 etwa 19 % mehr.
  - Gerade nachts werden Drohnen gern eingesetzt. Außerdem gewinnt jeder Knoten Peilreserve, und Doppelpeilungen werden häufiger.
- **Über etwa 71 dB SNR lohnt es sich kaum noch.** Dann begrenzt der Umgebungslärm, nicht mehr das Mikrofon. Das optische sensiBel-Mikrofon bringt nur noch 2–7 % mehr Reichweite, ist groß (6 × 3,8 × 4 mm), sein Preis ist unbekannt, und es kommt erst in die Serienfertigung.
- **Selbstprüfung:** Ein leiseres Mikrofon erkennt Verdeckung durch Schnee auch in ruhigen Nächten besser (`ROBUSTHEIT.md`: mit dem T5838 sind es dort nur 4–5 dB Abstand zum Eigenrauschen).

## Gleichlauf bei tiefen Frequenzen

Jedes MEMS-Mikrofon hat eine Tiefenabsenkung durch eine winzige Ausgleichsöffnung. Sie verschiebt die Phase, und diese Verschiebung streut von Exemplar zu Exemplar. Mit ±10 % Streuung der Eckfrequenz (Annahme; die Datenblätter nennen keine Streuung):

| Eckfrequenz | Laufzeitunterschied 150 Hz | Peilfehler | 300 Hz | Peilfehler |
|---|---|---|---|---|
| 11 Hz (IM72D128VV01) | 16 µs | 0,5° | 4 µs | 0,13° |
| 20 Hz (IM73D122, IM72D128V01) | 28 µs | 0,9° | 7 µs | 0,23° |
| 28 Hz (T5838) | 38 µs | 1,3° | 10 µs | 0,32° |

- Im Band des Rotortons (100–300 Hz) ist das deutlich mehr als die Peilgenauigkeit des Knotens. Eine niedrige Eckfrequenz halbiert den Fehler.
- **Der eingebaute Prüflautsprecher hilft hier nicht.** Ein Piezo strahlt unter etwa 1 kHz kaum ab. Deshalb misst die Endprüfung jedes Mikrofon mit einem richtigen Lautsprecher in der Prüfvorrichtung (Chirp 80 Hz–6 kHz) und speichert die Werte (siehe `KOSTEN.md`). Den Ausgleich übernimmt die Firmware; abgeglichen wird nichts.
- **Kein gemischtes Array.** Verschiedene Modelle haben verschiedene Eckfrequenzen und interne Laufzeiten. Das bisherige Konzept, 2 × T5838 als Wecker plus 4 einfache Mikrofone, ist deshalb nur noch die Sparvariante.

## Die Kandidaten

| Modell | SNR | Tiefenabsenkung | Strom | Besonderheit | Preis (1000+) |
|---|---|---|---|---|---|
| **Infineon IM72D128VV01** | 71,5 dB(A) | 11 Hz | 430 µA (High-Performance), 160 µA (Low-Power) | Mikrofon selbst nach IP57 staub- und wasserdicht (zweite Barriere hinter der ePTFE-Membran), AOP 128 dB, −40…+85 °C | ca. 1,15–1,5 € |
| TDK T5838 (Zweitquelle) | 68 dB(A) | 27–28 Hz | 330 / 130 µA, Geräuscherkennung (AAD) 20 µA | eingebaute Weckfunktion, AOP 133 dB | ca. 1,3 € |
| Infineon IM73D122 | 73 dB(A) | 20 Hz | ca. 1,1 mA | bestes Rauschen, aber 6 Stück brauchen ca. 12 mW | ca. 1,5–2 € (geschätzt) |
| MEMSensing MSM261, Infineon IM66D130 | 62–66 dB(A) | k. A. | gering | Sparvariante | 0,4–0,8 € |
| sensiBel SBM100B / SBM140B | 80 / 84 dB(A) | k. A. | k. A. | optisch, 24 Bit, erst in der Serienanlaufphase | unbekannt |

## Betrieb

- **Stromsparend schalten:** Ist die Umgebung lauter als etwa 35 dB(A) (Tag, Wind), laufen die Mikrofone im Low-Power-Modus: 6 × 160 µA ≈ 1,7 mW. Ist es ruhig (Nacht), im High-Performance-Modus: 6 × 430 µA ≈ 4,6 mW. Der Modus wird über den PDM-Takt der MDF umgeschaltet.
  - Geklärt mit dem Datenblatt: 71,5 dB SNR gelten bei 3,072 MHz Takt; bei 1,536 MHz sind es 70 dB (0,35 mA), bei 768 kHz 67 dB (0,16 mA). Details in `ELEKTRONIK.md`.
  - Das Energiebudget (`ENERGIEBILANZ.md`, unkritisch bis etwa 25 mW) verkraftet beides.
- **Die Weckfunktion des T5838 wird nicht gebraucht**, weil das Array ohnehin dauerhaft läuft. Fällt die Wahl doch auf „Array nur bei Verdacht“, ist der T5838 dafür die beste Wahl.
- **Kosten:** 6 × IM72D128VV01 kosten etwa 7–9 € statt 4,5 € (`KOSTEN.md` angepasst: 65–80 € Herstellkosten).
- **Lieferbarkeit:** Ein Distributor nennt 30 Wochen Lieferzeit, andere haben Lagerbestand. Deshalb die Platine so auslegen, dass auch der T5838 passt. Korrektur Dezember 2026: Das IM72D128VV01 misst laut Datenblatt 4 × 3 × 1,2 mm (PG-LLGA-5-3), der T5838 ist kleiner. Die Kapselplatine braucht deshalb zwei Footprint-Varianten. Das IM73D122V01 hat dasselbe Gehäuse und dieselbe Pinbelegung wie das IM72D128 (siehe `ELEKTRONIK.md`).

## Am Muster prüfen

1. Eigenrauschen und Eckfrequenz von 20 Exemplaren jedes Kandidaten messen, mit Kapsel C davor. Daraus ergibt sich die tatsächliche Streuung von Eckfrequenz und Phase.
2. Gleichlauf über −20…+50 °C in der Klimakammer.
3. Stromaufnahme in beiden Modi am STM32U5 mit 6 Kanälen.

## Quellen

- Infineon: [IM72D128 Produktbrief](https://www.infineon.com/content/dam/infineon/row/public/documents/24/45/infineon-mems-im72d128v01-productbrief-en.pdf), [IM72D128 Produktseite](https://infineon.com/cms/de/product/sensor/mems-microphones/mems-microphones-for-consumer/im72d128), [IM72D128V Datenblatt](https://www.infineon.com/assets/row/public/documents/24/49/infineon-im72d128v-datasheet-cn.pdf), [IM73D122](https://infineon.com/cms/en/product/sensor/mems-microphones/mems-microphones-for-consumer/im73d122), [IM73D122 Datenblatt](https://www.infineon.com/assets/row/public/documents/30/49/infineon-im73d122-datasheet-cn.pdf), [IM66D130M Datenblatt](https://www.infineon.com/assets/row/public/documents/24/49/infineon-im66d130m-datasheet-en.pdf)
- Preise und Lieferbarkeit: [Farnell IM72D128VV01](https://es.farnell.com/en-ES/infineon/im72d128vv01xtma1/mems-microphone-llga-5-40-to-85deg/dp/4538817), [element14](https://nz.element14.com/infineon/im72d128vv01xtma1/mems-microphone-llga-5-40-to-85deg/dp/4538817RL), [Future Electronics](https://www.futureelectronics.com/p/passives--sound-devices--microphones/im72d128vv01xtma1-infineon-technologies-5197068), [Farnell T5838](https://de.farnell.com/en-DE/tdk/mmict5838-00-012/mems-microphone-85deg-c-lga-cav/dp/4717225)
- TDK: [T5838 Produktseite](https://invensense.tdk.com/products/digital/t5838/), [T5838 Datenblatt v1.0](https://www.mouser.lt/catalog/specsheets/TDK_DS-000383-T5838-v1.0.pdf)
- MEMSensing: [MSM261D3526H1CPM](https://www.datasheets.com/memsensing/msm261d3526h1cpm)
- sensiBel: [SBM100B, audioXpress](https://audioxpress.com/news/sensibel-sbm140b-mems-microphone-sets-new-industry-benchmark), [Fertigung bei Silex, eeNews](https://www.eenewseurope.com/en/sensibel-mems-microphone-silex-production/)
- Elektret und MEMS: [Arrow](https://www.arrow.com/en/research-and-events/articles/mems-vs-electret-condenser-which-microphone-technology-should-you-use), [Canadian Audiologist](https://canadianaudiologist.ca/uncovering-the-complexity-of-micro-electronic-mechanical-systems-mems-microphones/?output=pdf), [US 8,280,082 (Feuchtekoeffizient Elektret)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8280082), [DigiKey-Forum](https://forum.digikey.com/t/electret-condenser-ecm-vs-mems-microphone/447)
- Tiefenabsenkung und Phase: [Knowles: Frequency Response and Latency of MEMS Microphones](https://www.knowles.com/docs/default-source/default-document-library/frequency-response-and-latency-of-mems-microphones---theory-and-practice.pdf?sfvrsn=4), [US 8,374,366](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8374366), [US 7,113,604](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7113604)
