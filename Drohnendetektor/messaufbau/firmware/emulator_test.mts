// Laesst mic6_usb.uf2 im Emulator rp2040js laufen, mit 6 nachgebildeten ICS-43434 (I2S, SEL = GND, Daten 75 ns
// nach fallender BCLK-Flanke). Jeder Abtastwert traegt Mikrofonnummer und laufende Nummer.
// Aufruf im rp2040js-Quellordner: npx tsx emulator_test.mts mic6_usb.uf2 ausgabe.bin [Pakete]
import * as fs from 'fs';
const R = process.cwd();
const { Simulator } = await import(R + '/src/simulator.ts');
const { USBCDC } = await import(R + '/src/usb/cdc.ts');
const { bootromB1 } = await import(R + '/demo/bootrom.ts');
const { loadUF2 } = await import(R + '/demo/load-flash.ts');
const { ConsoleLogger, LogLevel } = await import(R + '/src/utils/logging.ts');
const [uf2, aus, pakete = '12'] = process.argv.slice(2);
const sim = new Simulator();
const mcu = sim.rp2040;
mcu.loadBootrom(bootromB1);
loadUF2(uf2, mcu);
mcu.logger = new ConsoleLogger(LogLevel.Error);
const t = () => sim.clock.nanos;
// rp2040js laesst die PIO ohne Taktbezug und ohne Wartetakte laufen. Hier: PIO-Takt aus dem Teiler, Wartetakte
// eingehalten, im Gleichlauf mit der CPU-Zeit.
const pio = mcu.pio[0] as any;
pio.run = () => {};
let naechster = [0, 0, 0, 0], tick = 0, tPio = 0;
const altTick = sim.clock.tick.bind(sim.clock);
(sim.clock as any).tick = (d: number) => {
  const ende = t() + d;
  if (pio.stopped) { altTick(d); tPio = ende; return; }
  const dt = 8 * (pio.machines[0].clockDivInt || 1);
  while (tPio + dt <= ende) {
    tPio += dt;
    altTick(tPio - t());
    tick++;
    pio.machines.forEach((m: any, i: number) => {
      if (!m.enabled) { naechster[i] = tick + 1; return; }
      if (tick < naechster[i]) return;
      const vor = m.cycles;
      m.step();
      naechster[i] = tick + (m.cycles - vor);
    });
    pio.checkChangedPins();
  }
  if (ende > t()) altTick(ende - t());
};
const mess = { bclk: [] as number[], ws: [] as number[] };
for (let m = 0; m < 6; m++) {
  const bclk = mcu.gpio[6 + 2 * (m >> 1)], ws = mcu.gpio[7 + 2 * (m >> 1)], sd = mcu.gpio[m];
  let wsAlt = true, slot = 99, n = -1;
  const alarm = sim.clock.createAlarm(() => {
    const w = ws.value === 1;
    if (!w && wsAlt) { slot = 0; n++; if (m === 0) mess.ws.push(t()); } else slot++;
    wsAlt = w;
    let v = false;
    if (!w && slot >= 1 && slot <= 24) {
      const wert = (((n & 1) << 23) | ((m + 1) << 20) | (n & 0xfffff)) >>> 0;
      v = ((wert >>> (24 - slot)) & 1) === 1;
    }
    sd.setInputValue(v);
  });
  let alt = 0;
  bclk.addListener((s: number) => {
    if (s === 0 && alt === 1) { alarm.schedule(75); if (m === 0 && mess.bclk.length < 2000) mess.bclk.push(t()); }
    alt = s;
  });
}
const cdc = new USBCDC(mcu.usbCtrl);
const teile: Uint8Array[] = [];
let bytes = 0, t0 = 0;
cdc.onDeviceConnected = () => console.log('USB verbunden nach', (t() / 1e6).toFixed(1), 'ms');
cdc.onSerialData = (b: Uint8Array) => {
  if (!bytes) t0 = t();
  teile.push(b.slice()); bytes += b.length;
  if (bytes >= Number(pakete) * 1168) {
    fs.writeFileSync(aus, Buffer.concat(teile));
    const d = (a: number[]) => (a[a.length - 1] - a[10]) / (a.length - 11);
    console.log(`BCLK ${(1e3 / d(mess.bclk)).toFixed(4)} MHz, Abtastrate ${(1e9 / d(mess.ws)).toFixed(1)} Hz, ` +
      `${bytes} Byte in ${((t() - t0) / 1e6).toFixed(1)} ms`);
    process.exit(0);
  }
};
mcu.core.PC = 0x10000000;
sim.execute();
setTimeout(() => { console.log('Zeitgrenze', bytes, 'Byte', t() / 1e6, 'ms'); process.exit(1); }, 55000);
