// USB-Beschreibung: ein serieller Anschluss (CDC). VID/PID: Raspberry Pi, Pico SDK CDC.
#include <string.h>
#include "tusb.h"
#include "pico/unique_id.h"

static const tusb_desc_device_t geraet = {
    .bLength = sizeof(tusb_desc_device_t), .bDescriptorType = TUSB_DESC_DEVICE, .bcdUSB = 0x0200,
    .bDeviceClass = TUSB_CLASS_MISC, .bDeviceSubClass = MISC_SUBCLASS_COMMON, .bDeviceProtocol = MISC_PROTOCOL_IAD,
    .bMaxPacketSize0 = CFG_TUD_ENDPOINT0_SIZE, .idVendor = 0x2E8A, .idProduct = 0x000A, .bcdDevice = 0x0100,
    .iManufacturer = 1, .iProduct = 2, .iSerialNumber = 3, .bNumConfigurations = 1};
const uint8_t *tud_descriptor_device_cb(void) { return (const uint8_t *)&geraet; }

#define LAENGE (TUD_CONFIG_DESC_LEN + TUD_CDC_DESC_LEN)
static const uint8_t konfig[] = {
    TUD_CONFIG_DESCRIPTOR(1, 2, 0, LAENGE, 0, 100),
    TUD_CDC_DESCRIPTOR(0, 4, 0x81, 8, 0x02, 0x82, 64)};
const uint8_t *tud_descriptor_configuration_cb(uint8_t i) { (void)i; return konfig; }

const uint16_t *tud_descriptor_string_cb(uint8_t i, uint16_t sprache) {
    (void)sprache;
    static uint16_t d[33];
    char id[2 * PICO_UNIQUE_BOARD_ID_SIZE_BYTES + 1];
    const char *t[] = {"", "Drohnendetektor", "Mikrofon-Messaufbau 6 Kanal", id, "Audiodaten"};
    if (i == 0) { d[0] = (TUSB_DESC_STRING << 8) | 4; d[1] = 0x0409; return d; }
    if (i >= 5) return NULL;
    if (i == 3) pico_get_unique_board_id_string(id, sizeof id);
    size_t n = strlen(t[i]); if (n > 32) n = 32;
    for (size_t k = 0; k < n; k++) d[1 + k] = t[i][k];
    d[0] = (TUSB_DESC_STRING << 8) | (2 * n + 2);
    return d;
}
