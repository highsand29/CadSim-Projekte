// Drohnendetektor Messaufbau Stufe 0: 6 I2S-Mikrofone -> USB (CDC), Raspberry Pi Pico (RP2040)
// Abtastrate 125 MHz / 15 / 4 / 64 = 32552,083 Hz.
// Paket: "DDM1" | u32 laufende Nummer | u32 verlorene Bloecke | u16 Abtastwerte (64) | u16 Kanaele (6)
//        | 64 x 18 Byte: 24 Zeitschritte (MSB zuerst) x 6 Datenleitungen (Bit 5 = Mikrofon 6 zuerst)
#include <string.h>
#include "pico/stdlib.h"
#include "hardware/pio.h"
#include "hardware/dma.h"
#include "hardware/irq.h"
#include "hardware/clocks.h"
#include "tusb.h"
#include "mic6.pio.h"

#define PIN_DATEN 0        // GP0..GP5  = DOUT Mikrofon 1..6
#define PIN_TAKT 6         // GP6/7, GP8/9, GP10/11 = BCLK/WS fuer Mikrofone 1+2, 3+4, 5+6
#define N_WERTE 64
#define WORTE (N_WERTE * 6)
#define N_BLOCK 32         // 63 ms Puffer

static uint32_t block[N_BLOCK][WORTE];
static volatile uint32_t geschrieben;       // Anzahl fertiger Bloecke
static uint dma_a, dma_b;

static void __isr dma_fertig(void) {
    for (int k = 0; k < 2; k++) {
        uint ch = k ? dma_b : dma_a;
        if (dma_channel_get_irq0_status(ch)) {
            dma_channel_acknowledge_irq0(ch);
            geschrieben++;
            // dieser Kanal ist nach dem anderen wieder dran
            dma_channel_set_write_addr(ch, block[(geschrieben + 1) % N_BLOCK], false);
        }
    }
}

static void dma_kanal(uint ch, uint kette, uint32_t *ziel, PIO pio) {
    dma_channel_config c = dma_channel_get_default_config(ch);
    channel_config_set_transfer_data_size(&c, DMA_SIZE_32);
    channel_config_set_read_increment(&c, false);
    channel_config_set_write_increment(&c, true);
    channel_config_set_dreq(&c, pio_get_dreq(pio, 0, false));
    channel_config_set_chain_to(&c, kette);
    dma_channel_configure(ch, &c, ziel, &pio->rxf[0], WORTE, false);
    dma_channel_set_irq0_enabled(ch, true);
}

static void aufnahme_starten(void) {
    PIO pio = pio0;
    uint off = pio_add_program(pio, &mic6_program);
    for (int i = 0; i < 6; i++) {
        pio_gpio_init(pio, PIN_DATEN + i);
        gpio_disable_pulls(PIN_DATEN + i);  // 100 kOhm nach GND sitzt auf der Platine
    }
    for (uint sm = 0; sm < 3; sm++) {
        uint p = PIN_TAKT + 2 * sm;
        for (uint i = 0; i < 2; i++) {
            pio_gpio_init(pio, p + i);
            gpio_set_drive_strength(p + i, GPIO_DRIVE_STRENGTH_8MA);
        }
        pio_sm_set_consecutive_pindirs(pio, sm, PIN_DATEN, 6, false);
        pio_sm_set_consecutive_pindirs(pio, sm, p, 2, true);
        pio_sm_config c = mic6_program_get_default_config(off);
        sm_config_set_in_pins(&c, PIN_DATEN);
        sm_config_set_sideset_pins(&c, p);
        sm_config_set_in_shift(&c, false, sm == 0, 24);   // links schieben, je 4 Bitzeiten ein Wort
        if (sm == 0) sm_config_set_fifo_join(&c, PIO_FIFO_JOIN_RX);
        sm_config_set_clkdiv_int_frac(&c, 15, 0);
        pio_sm_init(pio, sm, off, &c);
    }
    dma_a = dma_claim_unused_channel(true);
    dma_b = dma_claim_unused_channel(true);
    dma_kanal(dma_a, dma_b, block[0], pio);
    dma_kanal(dma_b, dma_a, block[1], pio);
    irq_set_exclusive_handler(DMA_IRQ_0, dma_fertig);
    irq_set_enabled(DMA_IRQ_0, true);
    dma_channel_start(dma_a);
    pio_enable_sm_mask_in_sync(pio, 0x7);
}

int main(void) {
    set_sys_clock_khz(125000, true);
    gpio_init(23); gpio_set_dir(23, true); gpio_put(23, 1);   // Spannungsregler in PWM-Betrieb: weniger Stoerungen
    gpio_init(25); gpio_set_dir(25, true);
    tusb_init();
    aufnahme_starten();

    static uint8_t paket[16 + N_WERTE * 18];
    uint32_t gelesen = 0, verloren = 0;
    size_t gesendet = sizeof paket;                          // nichts offen
    while (true) {
        tud_task();
        if (!tud_cdc_connected()) {
            gelesen = geschrieben;
            verloren = 0;
            gesendet = sizeof paket;
            tud_cdc_write_clear();
            gpio_put(25, (time_us_32() >> 19) & 1);          // blinkt: wartet auf den Raspberry Pi
            continue;
        }
        gpio_put(25, verloren == 0);                         // an: laeuft, aus: es gingen Daten verloren
        if (gesendet == sizeof paket && geschrieben != gelesen) {
            uint32_t rueck = geschrieben - gelesen;
            if (rueck > N_BLOCK - 4) {                       // Pi zu langsam: Rueckstand verwerfen
                verloren += rueck - 1;
                gelesen = geschrieben - 1;
            }
            const uint32_t *w = block[gelesen % N_BLOCK];
            uint16_t n = N_WERTE, k = 6;
            memcpy(paket, "DDM1", 4);
            memcpy(paket + 4, &gelesen, 4);
            memcpy(paket + 8, &verloren, 4);
            memcpy(paket + 12, &n, 2);
            memcpy(paket + 14, &k, 2);
            uint8_t *z = paket + 16;
            for (int i = 0; i < WORTE; i++) {
                *z++ = w[i] >> 16; *z++ = w[i] >> 8; *z++ = w[i];
            }
            gelesen++;
            gesendet = 0;
        }
        if (gesendet < sizeof paket) {
            uint32_t frei = tud_cdc_write_available();
            if (frei) {
                uint32_t n = sizeof paket - gesendet;
                gesendet += tud_cdc_write(paket + gesendet, n < frei ? n : frei);
                if (gesendet == sizeof paket) tud_cdc_write_flush();
            }
        }
    }
}
