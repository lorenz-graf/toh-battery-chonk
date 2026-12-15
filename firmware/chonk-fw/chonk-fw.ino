// Chonk firmware v1.0: pack level on the RP2040-Zero's RGB LED, and the pack voltage for the phone over I2C.
// Board: Waveshare RP2040-Zero, Arduino core "Raspberry Pi Pico/RP2040" by Earle Philhower (rp2040:rp2040).
// Build: arduino-cli compile --fqbn rp2040:rp2040:waveshare_rp2040_zero --output-dir ../../build/fw chonk-fw
// (in firmware/, needs the Adafruit NeoPixel library). Flash: hold BOOT while plugging the Zero into the PC, copy
// build/fw/chonk-fw.ino.uf2 onto the RPI-RP2 drive. Later without the button: write 0xB0 to register 0xF0 over I2C.
//
// Power: the Zero only runs while it gets 5 V from one of two sources, diode-OR'd into its 5V pin:
//  - the level button (pack + -> button -> 5 V step-down -> Schottky -> 5V): shows the level while the button is held
//  - TOH pin 7 (phone -> Schottky -> 5V): the phone reads the pack voltage over I2C, the LED stays dark
//
// Wiring (all on the Zero's GP14/15/26-29 edge):
//   GP27  pack voltage: 1 MOhm from pack + to GP27, 330 kOhm GP27 -> GND, 100 nF GP27 -> GND
//   GP14  button sense: step-down output (before its Schottky) -> 10 kOhm -> GP14, 20 kOhm GP14 -> GND
//   GP26  SDA -> TOH pin 6      GP15  SCL -> TOH pin 5      (both on the RP2040's I2C1 block, as on the TOH DevKit)
//   GP28 bridged to GP26, GP29 bridged to GP15: the other I2C block (I2C0) answers 0x50 with the memory-chip image
//   GP16  on-board WS2812
//
// CHIP mode (10 kOhm ID on the contact board, as on the TOH IR / LoRa covers): symbiosis reads the memory-chip image at
// I2C 0x50 100 ms after power-on (toh_image.h from ../../scripts/make_toh_image.py: vendor 0x0002, product 0x0004,
// PO = false), then switches the 5 V off; it comes back on whenever a program borrows the bus to read 0x42.
//
// I2C target 0x42 (write [reg] then read N; the pointer auto-increments; values are a snapshot taken when the pointer
// is set to 0x00-0x09):
//   0x00-0x03  R   magic "CHNK"
//   0x04-0x05  R   firmware version major, minor
//   0x06-0x07  R   pack voltage in mV, uint16 little endian (0 = no measurement yet, read again shortly after power-on)
//   0x08       R   pack level in %, estimated from the voltage (0-100)
//   0x09       R   flags: bit 0 = level button held
//   0xF0       W   write 0xB0 = reboot into the USB bootloader (BOOTSEL), for flashing without the button
//
// The I2C part is the TOH DevKit's (../../../toh-devkit/firmware/devkit-fw): the TOH bus controller doesn't support
// clock stretching, so core 1 polls the I2C block from RAM and answers within a fraction of a microsecond (with the
// Wire library the phone read garbage).
//
// The level is voltage-based (3S rest-voltage table below), so it reads low while the pack is under load (phone
// charging on pin 1, Qi on, USB-C output); expect +-10-15 %.
#include <hardware/i2c.h>
#include <hardware/gpio.h>
#include <Adafruit_NeoPixel.h>
#include "toh_image.h"

const uint8_t ADDR = 0x42, PIN_SDA = 26, PIN_SCL = 15, PIN_LED = 16, PIN_BTN = 14, PIN_PACK = 27;
#define I2C_HW i2c1   // the block that owns GP26/GP15
const uint8_t CHIP_ADDR = 0x50, PIN_CHIP_SDA = 28, PIN_CHIP_SCL = 29;
#define I2C_CHIP i2c0  // the block that owns GP28/GP29
const uint8_t VER_MAJOR = 1, VER_MINOR = 0;   // not released yet: stays 1.0 until then
const uint8_t REG_LIVE_END = 0x09, REG_BOOT = 0xF0, BOOT_MAGIC = 0xB0;

// Pack divider 1 MOhm / 330 kOhm, ADC reference = the Zero's 3.3 V. CAL corrects resistor and reference tolerance:
// measure the pack with a multimeter, compare with "pack" on USB serial, set CAL = multimeter / serial value.
const float DIVIDER = (1000.0f + 330.0f) / 330.0f, VREF = 3.3f, CAL = 0.9745f;   // 12.27 V multimeter / 12.591 V read (2026-12-15)

// Rest voltage per cell -> % (generic Li-ion NMC curve; the Molicel M35A is NMC). Pack = 3 groups in series.
const float CELL_V[] = {3.27f, 3.61f, 3.69f, 3.71f, 3.73f, 3.75f, 3.77f, 3.79f, 3.80f, 3.82f, 3.84f,
                        3.85f, 3.87f, 3.91f, 3.95f, 3.98f, 4.02f, 4.08f, 4.11f, 4.15f, 4.20f};
const int CELL_N = sizeof CELL_V / sizeof CELL_V[0];   // steps of 5 %, 0 % ... 100 %

// The Zero's LED takes red, green, blue in this order (NEO_GRB showed red as green, as on the TOH DevKit's Zero)
Adafruit_NeoPixel led(1, PIN_LED, NEO_RGB + NEO_KHZ800);
const uint8_t LED_BRIGHTNESS = 40;

volatile uint8_t regs[256];
volatile uint32_t live = 0;      // mV | % << 16 | flags << 24, written by core 0 in one go, unpacked by core 1
volatile bool bootReq = false;

static void __not_in_flash_func(snapshotLive)() {
  uint32_t v = live;
  regs[0x06] = v & 0xFF; regs[0x07] = (v >> 8) & 0xFF; regs[0x08] = (v >> 16) & 0xFF; regs[0x09] = (v >> 24) & 0xFF;
}

// 0x50: the memory-chip image (block 0 only; the data address wraps at 256 like a real chip). As the TOH DevKit's.
static uint8_t chipImage[256];   // RAM copy (.bss): the poll loop must not wait on flash
static void __not_in_flash_func(chipPoll)(i2c_hw_t *c, uint8_t &cptr) {
  uint32_t raw = c->raw_intr_stat;
  if (raw & I2C_IC_RAW_INTR_STAT_TX_ABRT_BITS) (void)c->clr_tx_abrt;
  if (raw & I2C_IC_RAW_INTR_STAT_RD_REQ_BITS) {
    c->data_cmd = chipImage[cptr++];
    (void)c->clr_rd_req;
  }
  while (c->status & I2C_IC_STATUS_RFNE_BITS) {
    uint32_t dc = c->data_cmd;
    if (dc & I2C_IC_DATA_CMD_FIRST_DATA_BYTE_BITS) cptr = dc & 0xFF;   // data address; further bytes ignored
  }
  if (raw & I2C_IC_RAW_INTR_STAT_STOP_DET_BITS) (void)c->clr_stop_det;
  if (raw & I2C_IC_RAW_INTR_STAT_START_DET_BITS) (void)c->clr_start_det;
  if (raw & I2C_IC_RAW_INTR_STAT_RESTART_DET_BITS) (void)c->clr_restart_det;
}

// Core 1: poll both I2C blocks forever, from RAM so a flash cache miss can't delay an answer.
static void __not_in_flash_func(i2cTargetLoop)() {
  i2c_hw_t *h = I2C_HW->hw, *c = I2C_CHIP->hw;
  uint8_t ptr = 0, cptr = 0;
  for (;;) {
    chipPoll(c, cptr);
    uint32_t raw = h->raw_intr_stat;
    if (raw & I2C_IC_RAW_INTR_STAT_TX_ABRT_BITS) (void)h->clr_tx_abrt;   // before answering (DevKit v0.4 lock-up fix)
    if (raw & I2C_IC_RAW_INTR_STAT_RD_REQ_BITS) {
      h->data_cmd = regs[ptr++];
      (void)h->clr_rd_req;
    }
    while (h->status & I2C_IC_STATUS_RFNE_BITS) {
      uint32_t dc = h->data_cmd;
      uint8_t v = dc & 0xFF;
      if (dc & I2C_IC_DATA_CMD_FIRST_DATA_BYTE_BITS) {   // first byte after the address = register pointer
        ptr = v;
        if (ptr <= REG_LIVE_END) snapshotLive();
      } else {
        if (ptr == REG_BOOT && v == BOOT_MAGIC) bootReq = true;
        ptr++;                                            // everything else is read-only
      }
    }
    if (raw & I2C_IC_RAW_INTR_STAT_STOP_DET_BITS) (void)h->clr_stop_det;
    if (raw & I2C_IC_RAW_INTR_STAT_START_DET_BITS) (void)h->clr_start_det;
    if (raw & I2C_IC_RAW_INTR_STAT_RESTART_DET_BITS) (void)h->clr_restart_det;
  }
}

static float readPack() {
  uint32_t sum = 0;
  for (int i = 0; i < 64; i++) sum += analogRead(PIN_PACK);   // averaging also smooths the RP2040 ADC's code spikes
  return sum / 64.0f / 4095.0f * VREF * DIVIDER * CAL;
}

static int percentOf(float pack) {
  float c = pack / 3.0f;
  if (c <= CELL_V[0]) return 0;
  if (c >= CELL_V[CELL_N - 1]) return 100;
  for (int i = 1; i < CELL_N; i++)
    if (c < CELL_V[i]) return (int)((i - 1 + (c - CELL_V[i - 1]) / (CELL_V[i] - CELL_V[i - 1])) * 5.0f + 0.5f);
  return 100;
}

static void setLed(uint8_t r, uint8_t g, uint8_t b) {
  static uint32_t shown = 0xFFFFFFFF;
  uint32_t c = led.Color(r, g, b);
  if (c == shown) return;
  shown = c;
  led.setPixelColor(0, c);
  led.show();
}

// purple > 75 %, green 50-75, orange 25-50, red < 25, red blinking < 10
static void showLevel(int pct, uint32_t now) {
  if (pct > 75) setLed(160, 0, 255);
  else if (pct >= 50) setLed(0, 255, 0);
  else if (pct >= 25) setLed(255, 90, 0);
  else if (pct >= 10 || (now / 250) % 2 == 0) setLed(255, 0, 0);
  else setLed(0, 0, 0);
}

void setup() {
  Serial.begin(115200);
  regs[0] = 'C'; regs[1] = 'H'; regs[2] = 'N'; regs[3] = 'K';
  regs[4] = VER_MAJOR; regs[5] = VER_MINOR;
  pinMode(PIN_BTN, INPUT);   // the 20 kOhm divider resistor pulls it low while the button is released
  analogReadResolution(12);
  led.begin();
  led.setBrightness(LED_BRIGHTNESS);
  setLed(0, 0, 0);
}

void setup1() {
  i2c_init(I2C_HW, 1000000);   // DevKit settings: short spike filter and SDA hold time, so the answer goes out early
  i2c_set_slave_mode(I2C_HW, true, ADDR);
  gpio_set_function(PIN_SDA, GPIO_FUNC_I2C);
  gpio_set_function(PIN_SCL, GPIO_FUNC_I2C);
  gpio_pull_up(PIN_SDA);       // weak internal pull-ups keep the lines defined while the phone's are off
  gpio_pull_up(PIN_SCL);
  memcpy(chipImage, TOH_IMAGE, sizeof chipImage);
  i2c_init(I2C_CHIP, 1000000);
  i2c_set_slave_mode(I2C_CHIP, true, CHIP_ADDR);
  gpio_set_function(PIN_CHIP_SDA, GPIO_FUNC_I2C);
  gpio_set_function(PIN_CHIP_SCL, GPIO_FUNC_I2C);
  i2cTargetLoop();             // never returns
}

void loop1() {}

void loop() {
  static float pack = 0, last = 0;
  static bool settled = false;
  static uint32_t nextMeas = 0, nextPrint = 0;
  uint32_t now = millis();
  bool btn = digitalRead(PIN_BTN);
  if ((int32_t)(now - nextMeas) >= 0) {
    float v = readPack();
    if (!settled) {
      // GP27 starts near 0 V at every power-on (the unpowered RP2040 pulls it down) and charges for ~0.1 s: until two
      // readings 10 ms apart agree (or 300 ms have passed) there is no valid value (register 0 mV, LED dark)
      nextMeas = now + 10;
      if ((last != 0 && fabsf(v - last) < 0.03f) || now > 300) { settled = true; pack = v; }
      last = v;
    } else {
      nextMeas = now + 100;
      // smoothed, but a reading far from the smoothed value (load step) is taken directly
      pack = (fabsf(v - pack) > 0.3f) ? v : pack + (v - pack) * 0.2f;
    }
  }
  int pct = percentOf(pack);
  live = (uint32_t)(pack * 1000.0f + 0.5f) | (uint32_t)pct << 16 | (uint32_t)(btn ? 1 : 0) << 24;
  if (btn && settled) showLevel(pct, now);
  else setLed(0, 0, 0);
  if (Serial && (int32_t)(now - nextPrint) >= 0) {   // only when a PC has the USB serial port open
    nextPrint = now + 500;
    Serial.printf("pack %.3f V (%.3f V/cell)  %d %%  button %d\n", pack, pack / 3.0f, pct, btn ? 1 : 0);
  }
  if (bootReq) { delay(20); rp2040.rebootToBootloader(); }
}
