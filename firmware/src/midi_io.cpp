// MIDI on three transports at once: TRS (UART), USB and Bluetooth LE.
#include <Adafruit_TinyUSB.h>
#include <MIDI.h>
#include <bluefruit.h>

#include "config.h"
#include "hw.h"

static Adafruit_USBD_MIDI usbMidi;
static BLEDis bleDis;
static BLEMidi bleMidi;

MIDI_CREATE_INSTANCE(HardwareSerial, MIDI_SERIAL, midiTrs);
MIDI_CREATE_INSTANCE(Adafruit_USBD_MIDI, usbMidi, midiUsb);
MIDI_CREATE_INSTANCE(BLEMidi, bleMidi, midiBle);

bool midiUsbMounted() { return TinyUSBDevice.mounted(); }
bool midiBleConnected() { return Bluefruit.connected() && bleMidi.notifyEnabled(); }

namespace {

struct FanOut : cc::MidiSink {
  void noteOn(uint8_t ch, uint8_t note, uint8_t vel) override {
    midiTrs.sendNoteOn(note, vel, ch);
    if (midiUsbMounted()) midiUsb.sendNoteOn(note, vel, ch);
    if (midiBleConnected()) midiBle.sendNoteOn(note, vel, ch);
  }
  void noteOff(uint8_t ch, uint8_t note) override {
    midiTrs.sendNoteOff(note, 0, ch);
    if (midiUsbMounted()) midiUsb.sendNoteOff(note, 0, ch);
    if (midiBleConnected()) midiBle.sendNoteOff(note, 0, ch);
  }
  void controlChange(uint8_t ch, uint8_t cc, uint8_t value) override {
    midiTrs.sendControlChange(cc, value, ch);
    if (midiUsbMounted()) midiUsb.sendControlChange(cc, value, ch);
    if (midiBleConnected()) midiBle.sendControlChange(cc, value, ch);
  }
  void realtime(uint8_t status) override {
    midi::MidiType type = (midi::MidiType)status;
    midiTrs.sendRealTime(type);
    if (midiUsbMounted()) midiUsb.sendRealTime(type);
    if (midiBleConnected()) midiBle.sendRealTime(type);
  }
};

FanOut fanOut;

// Incoming clock, start, continue and stop are queued by the library's
// callbacks and handed to the controller in midiPoll().
volatile uint8_t inQueue[32];
volatile uint8_t inHead = 0, inTail = 0;

void push(uint8_t status) {
  uint8_t next = (uint8_t)((inHead + 1) % sizeof(inQueue));
  if (next == inTail) return;
  inQueue[inHead] = status;
  inHead = next;
}
void onClock() { push(0xF8); }
void onStart() { push(0xFA); }
void onContinue() { push(0xFB); }
void onStop() { push(0xFC); }

template <class M>
void setupPort(M& port) {
  port.begin(MIDI_CHANNEL_OMNI);
  port.turnThruOff();
  port.setHandleClock(onClock);
  port.setHandleStart(onStart);
  port.setHandleContinue(onContinue);
  port.setHandleStop(onStop);
}

}  // namespace

cc::MidiSink& midiBegin() {
  TinyUSBDevice.setManufacturerDescriptor(DEVICE_MAKER);
  TinyUSBDevice.setProductDescriptor(DEVICE_NAME);
  setupPort(midiUsb);
  // If USB came up before the MIDI interface was added, reconnect so the
  // computer sees it.
  if (TinyUSBDevice.mounted()) {
    TinyUSBDevice.detach();
    delay(10);
    TinyUSBDevice.attach();
  }

  setupPort(midiTrs);  // sets Serial1 to 31250 baud

  Bluefruit.begin();
  Bluefruit.setName(DEVICE_NAME);
  Bluefruit.setTxPower(0);
  Bluefruit.autoConnLed(false);
  bleDis.setManufacturer(DEVICE_MAKER);
  bleDis.setModel(DEVICE_NAME);
  bleDis.begin();
  setupPort(midiBle);
  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addService(bleMidi);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);  // fast, then slow (units of 0.625 ms)
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);

  return fanOut;
}

void midiPoll(cc::Controller& ctl) {
  while (midiTrs.read()) {}
  while (midiUsb.read()) {}
  if (midiBleConnected()) {
    while (midiBle.read()) {}
  }
  while (inTail != inHead) {
    uint8_t status = inQueue[inTail];
    inTail = (uint8_t)((inTail + 1) % sizeof(inQueue));
    ctl.midiRealtimeIn(status, micros64());
  }
}
