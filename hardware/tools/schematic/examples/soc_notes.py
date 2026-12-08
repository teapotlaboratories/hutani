FRAMES = ''
# ---- A
FRAMES += frame(14, 14, 170, 130, 'Clocks, Reset, USB, ADC')
n, h = fnotes(16.5, 102, [
    ('Settings', ['Y501 24 MHz with R502 1M across and R501 22R; Y502 32.768 kHz; C501-C504 18 pF C0G loads. nPOR: R503 1k to VCC_3V3, C505 10 nF.',
                  'Charger I2C4_M2 sits on VCCIO7, 1.8 V only: R504/R505 10k to VCC_1V8 (BQ25798 VIH 1.3 V, TI p.16-17). Device tree: &i2c4 { pinctrl-0 = <&i2c4m2_xfer>; } (T69).',
                  'USB_VBUSDET: R506 10k / R507 15k gives 3.0 V from 5 V VBUS. SARADC_IN1 = USB CC sense (H-15).',
                  'Recovery: SARADC_IN0 has 10k to VCC_1V8 + 1 nF; short TP501 to GND at power-up for Rockusb.']),
    ('Decision', ['RV1106G3 soldered on the board, not the Core1106 module; RK3566 + DRAM rejected on cost (owner 2026-11-20, T24, H-1). USB is device only: the laptop sees a network interface (N-5).'])],
    int(94 / CW))
FRAMES += n
# ---- B
FRAMES += frame(174, 14, 285, 126, 'SDMMC0, SPI1, SDIO')
n, h = fnotes(176.5, 98, [
    ('Settings', ['22R series on each clock: R511 SD_CLK, R512 C5_SPI_CLK, R513 SDIO_CLK (HDG Tables 2-7, 2-8). SD 2.0 at 3.3 V (VCCIO4 fixed); SDIO 2.0 up to 50 MHz (H-14). HALOW_PWR_EN pulled down: HaLow off at boot.']),
    ('Decision', ['HaLow on SDIO_M0 (GPIO2_A, VCCIO5): SPI0 has only an M0 option, on the SDIO_M1 pins (HDG 2.3.2). SPI1_M0 uses the eMMC D4-D7 pins, free with no on-board flash (H-10, H-11). FSPI/eMMC pins 39, 41, 42, 44, 47, 48 stay open: the boot ROM probes them.'])],
    int(104 / CW))
FRAMES += n
# ---- D
FRAMES += frame(14, 134, 170, 197, 'GPIO1 Bank')
n, h = fnotes(16.5, 179.5, [
    ('Function', ['VCCIO1/VCCIO6 at 3.3 V. GPS on UART3_M1 (NMEA) with 1PPS on GPIO1_C4 (N-8, N-9); ESP32-C5 on UART5_M1 with EN, BOOT and handshake lines; I2C0, I2C2, SPI0 and two GPIOs to FPC A (H-17).'])], int(70 / CW))
FRAMES += n
n, h = fnotes(95, 179.5, [
    ('Firmware', ['C5 download mode: hold C5_BOOT low, pulse C5_EN low (both open drain, 10k pull-ups), then esptool on UART5 (N-7). Debug console: UART2_M1, pins 79/80, J501.'])], int(70 / CW))
FRAMES += n
# ---- E: interface map + IO banks
FRAMES += frame(174, 130, 285, 163, 'Interface Map')
cx0, cx1, cy0, cy1 = 199, 227, 133, 153
FRAMES += gfx.box(cx0, cy0, cx1, cy1, ['RV1106G3', 'Linux', 'USB 2.0 device', 'UART2 debug'], size=1.0)
L = [(['microSD', 'SDMMC0'], 133), (['HaLow', 'SDIO_M0'], 140), (['FPC A', 'I2C0/2, SPI0'], 147)]
Rr = [(['ESP32-C5', 'SPI1, UART5'], 133), (['GPS', 'UART3, 1PPS'], 140), (['Charger', 'I2C4 1.8 V'], 147)]
for lab, y in L:
    FRAMES += gfx.box(176.5, y, 195, y + 6, lab, size=1.0) + gfx.arrow(195, y + 3, cx0, y + 3, 0.15, head=0.8, both=True)
for lab, y in Rr:
    FRAMES += gfx.box(231, y, 249.5, y + 6, lab, size=1.0) + gfx.arrow(cx1, y + 3, 231, y + 3, 0.15, head=0.8, both=True)
t, th = gfx.grid_table(252.5, 133, [21, 9], [['IO bank', 'Volt'], ['VCCIO1, 3-6, PMU', '3.3 V'], ['VCCIO7', '1.8 V']], row_h=3.4, size=1.0, vc=True)
FRAMES += t
n, h = fnotes(176.5, 156.6, [(None, ['One controller per interface (H-11); IO bank voltages from the pin map.', 'Firmware: drive an unpowered radio\'s pins low or make them inputs (no back-powering).'])], 200, size=1.0, pitch=1.7)
FRAMES += n
