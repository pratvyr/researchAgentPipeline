"""The supplied corpus the mock search backend runs over.

These are short notes I wrote myself (summaries of things from my
embedded coursework), not scraped text. Each document carries a
rough `authority` score - textbook/lab-note style sources rank above
forum-style ones when relevance is similar. Swap this list for your
own documents and the rest of the pipeline doesn't care.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    text: str
    source: str = "notes"
    authority: float = 0.5      # 0..1, my own rough judgement
    year: int = 2026

    def __post_init__(self):
        if not self.doc_id or not self.title or not self.text.strip():
            raise ValueError("document needs id, title and non-empty text")
        if not 0.0 <= self.authority <= 1.0:
            raise ValueError("authority must be in [0, 1]")


CORPUS = [
    Document(
        "esp32-adc", "ESP32 ADC basics and pitfalls",
        "The ESP32 ADC is a 12-bit successive approximation converter "
        "with two units, ADC1 and ADC2. ADC2 cannot be used while Wi-Fi "
        "is active, which surprises a lot of people. The raw readings "
        "are noticeably non-linear near the rails, so for anything "
        "quantitative you should calibrate against known voltages or "
        "use an external ADC like the ADS1115 over I2C. Averaging "
        "multiple samples and discarding the first reading after a "
        "channel switch reduces noise considerably.",
        source="lab-notes", authority=0.8),
    Document(
        "i2c-bus", "How I2C works",
        "I2C is a two-wire bus using SDA for data and SCL for clock, "
        "both open-drain with pull-up resistors. The controller "
        "generates the clock and addresses one peripheral at a time "
        "with a 7-bit address. Standard mode runs at 100 kHz and fast "
        "mode at 400 kHz. Long wires and large pull-ups slow the rise "
        "time, which is the usual reason a bus works on the bench and "
        "fails inside an enclosure. Every byte is followed by an ACK "
        "bit from the receiver.",
        source="textbook-summary", authority=0.9),
    Document(
        "fft-intro", "FFT intuition for embedded audio",
        "The Fast Fourier Transform computes the discrete Fourier "
        "transform in O(n log n) instead of O(n squared) by recursively "
        "splitting even and odd samples, the Cooley-Tukey trick. "
        "Frequency resolution is sample rate divided by FFT size, so "
        "a 1024 point FFT at 8 kHz resolves about 7.8 Hz per bin. "
        "Applying a Hann window before the FFT reduces spectral "
        "leakage from tones that fall between bins, at the cost of a "
        "wider main lobe. On a microcontroller a 512 point float FFT "
        "is easily fast enough for a spectrum display.",
        source="textbook-summary", authority=0.9),
    Document(
        "oled-ssd1306", "Driving an SSD1306 OLED over I2C",
        "The SSD1306 is a 128 by 64 monochrome OLED controller that "
        "usually sits at I2C address 0x3C. A full framebuffer is "
        "1024 bytes, which is fine on an ESP32 but tight on an "
        "ATmega328P with 2 KB of RAM. Updating only changed pages "
        "instead of the whole screen keeps the frame rate up. The "
        "display needs no backlight, so contrast is set in software "
        "and burn-in is possible with static images.",
        source="lab-notes", authority=0.75),
    Document(
        "mqtt-iot", "MQTT for IoT telemetry",
        "MQTT is a publish-subscribe protocol designed for unreliable "
        "networks and small devices. Clients publish messages to "
        "topics on a broker and subscribe to topics they care about. "
        "Quality of service levels trade delivery guarantees against "
        "overhead: QoS 0 is fire and forget, QoS 1 retries until "
        "acknowledged. Retained messages let a new subscriber get the "
        "last known value immediately. For sensor telemetry QoS 0 or "
        "1 with a sensible keep-alive is typical.",
        source="blog-summary", authority=0.6),
    Document(
        "power-budget", "Power budgeting for battery IoT nodes",
        "Battery life is dominated by sleep current and wake time, not "
        "peak current. An ESP32 in deep sleep draws microamps but "
        "waking, connecting to Wi-Fi and publishing can take seconds "
        "at hundreds of milliamps. Duty cycling the radio, batching "
        "readings and using a low-dropout regulator with low quiescent "
        "current matter more than shaving active-mode milliamps. "
        "Measure with a shunt resistor and an oscilloscope rather "
        "than trusting datasheet typicals.",
        source="lab-notes", authority=0.8),
    Document(
        "sensor-cal", "Calibrating cheap sensors",
        "Cheap sensors drift with temperature and age, so a one-time "
        "factory calibration is rarely enough. A two-point calibration "
        "against known references fixes offset and gain error, which "
        "covers most of what goes wrong in student projects. Log raw "
        "values alongside calibrated ones so you can recalibrate old "
        "data later. For gas sensors, burn-in time and humidity "
        "compensation matter as much as the calibration curve.",
        source="blog-summary", authority=0.55),
    Document(
        "rtos-tasks", "FreeRTOS tasks on ESP32",
        "The ESP32 Arduino core runs on FreeRTOS, so loop runs as one "
        "task and you can create others pinned to either core. Queues "
        "are the safe way to pass data between tasks; shared globals "
        "without a mutex cause rare, horrible bugs. A common pattern "
        "is a sampling task on core 0 feeding a display or network "
        "task on core 1 through a queue. Watch stack sizes, because "
        "a task that overflows its stack crashes in confusing ways.",
        source="textbook-summary", authority=0.85),
    Document(
        "fft-intro-copy", "FFT intuition for embedded audio (copy)",
        "The Fast Fourier Transform computes the discrete Fourier "
        "transform in O(n log n) instead of O(n squared) by recursively "
        "splitting even and odd samples, the Cooley-Tukey trick. "
        "Frequency resolution is sample rate divided by FFT size, so "
        "a 1024 point FFT at 8 kHz resolves about 7.8 Hz per bin. "
        "Applying a Hann window before the FFT reduces spectral "
        "leakage from tones that fall between bins, at the cost of a "
        "wider main lobe. On a microcontroller a 512 point float FFT "
        "is easily fast enough for a spectrum display.",
        source="forum-post", authority=0.3),
]
