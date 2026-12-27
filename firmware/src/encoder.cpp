#include "config.h"
#include "hw.h"

// Quadrature decoding by table, on pin-change interrupts, so no step is
// lost while the main loop is busy.
static volatile int16_t steps = 0;
static volatile uint8_t prevAB = 0;
#ifdef ENC_DEBUG
static volatile uint32_t isrEdges = 0;    // times the interrupt fired
static volatile uint32_t isrInvalid = 0;  // fired, but A/B did not move one step
static volatile int32_t isrTotal = 0;     // net quarter steps since boot
#endif

static void onEdge() {
  static const int8_t table[16] = {0, -1, 1, 0, 1, 0, 0, -1,
                                   -1, 0, 0, 1, 0, 1, -1, 0};
  uint8_t ab = (uint8_t)((digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B));
  steps += table[(prevAB << 2) | ab];
#ifdef ENC_DEBUG
  isrEdges++;
  if (table[(prevAB << 2) | ab] == 0) isrInvalid++;
  isrTotal += table[(prevAB << 2) | ab];
#endif
  prevAB = ab;
}

void encoderBegin() {
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT_PULLUP);
  prevAB = (uint8_t)((digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B));
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A), onEdge, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_B), onEdge, CHANGE);
}

int encoderTakeDetents() {
  noInterrupts();
  int16_t s = steps;
  int16_t whole = (int16_t)(s / ENC_STEPS_PER_DETENT);
  steps = (int16_t)(s - whole * ENC_STEPS_PER_DETENT);
  interrupts();
  return whole * ENC_DIRECTION;
}

#ifdef ENC_DEBUG
// Build with `pio run -e xiao-encdebug -t upload` and open the USB serial
// port (115200). A diagnostic, run from the main loop about 1000 times a
// second. Each pass it reads A (D8), B (D9) and the push (D2) three ways:
//   up   : both pins with pull-ups, as the normal firmware reads them.
//          0 means the pin is connected to ground.
//   link : one pin driven low, the other read with its pull-up. 1 means the
//          encoder is connecting A to B (both contacts closed), which works
//          even if the common pin is not grounded.
//   down : both pins with pull-downs. 1 means something is holding the pin
//          high from outside.
// A line is printed whenever any of these change, and every 2 s.
// The interrupt counters still run but also count this test's own edges.
void encoderDebugService(uint64_t now, int detentsTaken) {
  static bool begun = false;
  static int last = -1;
  static uint64_t lastBeat = 0;
  static uint32_t passes = 0, lows = 0, links = 0;
  (void)detentsTaken;
  if (!begun) {
    begun = true;
    Serial.begin(115200);
  }
  int a = digitalRead(PIN_ENC_A), b = digitalRead(PIN_ENC_B);
  int sw = digitalRead(PIN_KEY_ENC);

  // link test, both directions
  pinMode(PIN_ENC_A, OUTPUT);
  digitalWrite(PIN_ENC_A, LOW);
  delayMicroseconds(40);
  int linkAB = digitalRead(PIN_ENC_B) == LOW;
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, OUTPUT);
  digitalWrite(PIN_ENC_B, LOW);
  delayMicroseconds(40);
  int linkBA = digitalRead(PIN_ENC_A) == LOW;
  // pull-down test
  pinMode(PIN_ENC_A, INPUT_PULLDOWN);
  pinMode(PIN_ENC_B, INPUT_PULLDOWN);
  delayMicroseconds(40);
  int downA = digitalRead(PIN_ENC_A), downB = digitalRead(PIN_ENC_B);
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT_PULLUP);
  delayMicroseconds(40);

  passes++;
  if (!a || !b) lows++;
  if (linkAB || linkBA) links++;
  int state = a | b << 1 | sw << 2 | linkAB << 3 | linkBA << 4 | downA << 5 | downB << 6;
  bool changed = state != last;
  if (!changed && now - lastBeat < 2000000) return;
  lastBeat = now;
  last = state;
  Serial.printf("%s t=%lu up A=%d B=%d SW=%d | link A>B=%d B>A=%d | down A=%d B=%d | passes=%lu lowPasses=%lu linkPasses=%lu\r\n",
                changed ? "EDGE" : "idle", (unsigned long)(now / 1000), a, b, sw, linkAB, linkBA,
                downA, downB, (unsigned long)passes, (unsigned long)lows, (unsigned long)links);
}
#endif
