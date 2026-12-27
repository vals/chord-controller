// Settings and the four loop slots, kept in the nRF52840's internal flash
// (LittleFS). Writes block for a while, so they wait until nothing is
// sounding and the transport is stopped.
#include <Adafruit_LittleFS.h>
#include <InternalFileSystem.h>

#include "config.h"
#include "hw.h"

using namespace Adafruit_LittleFS_Namespace;

static const uint32_t SETTINGS_MAGIC = 0x43485244;  // "CHRD"
static const uint16_t SETTINGS_VERSION = 1;
static const uint32_t LOOP_MAGIC = 0x4C4F4F50;      // "LOOP"
static const uint64_t SAVE_DELAY_US = 3000000;

struct FileHeader {
  uint32_t magic;
  uint16_t version;
  uint16_t size;
};

static bool settingsPending = false, loopPending = false;
static uint64_t settingsAt = 0, loopAt = 0;
static uint8_t loopPendingSlot = 0;
static cc::Loop scratch;

static void slotPath(uint8_t slot, char* buf, size_t size) {
  snprintf(buf, size, "/loop%u.bin", (unsigned)slot);
}

static bool writeFile(const char* path, const FileHeader& h, const void* data) {
  InternalFS.remove(path);
  File f(InternalFS);
  if (!f.open(path, FILE_O_WRITE)) return false;
  f.write((const uint8_t*)&h, sizeof(h));
  f.write((const uint8_t*)data, h.size);
  f.close();
  return true;
}

void storageBegin() { InternalFS.begin(); }

bool storageLoadSettings(cc::Settings& s) {
  File f(InternalFS);
  if (!f.open("/settings.bin", FILE_O_READ)) return false;
  FileHeader h;
  cc::Settings loaded;
  bool ok = f.read((uint8_t*)&h, sizeof(h)) == (int)sizeof(h) &&
            h.magic == SETTINGS_MAGIC && h.version == SETTINGS_VERSION &&
            h.size == sizeof(loaded) &&
            f.read((uint8_t*)&loaded, sizeof(loaded)) == (int)sizeof(loaded);
  f.close();
  if (ok) s = loaded;  // the controller range-checks every field
  return ok;
}

static void saveSlot(uint8_t slot, const cc::Loop& loop) {
  char path[16];
  slotPath(slot, path, sizeof(path));
  if (loop.length == 0) {
    InternalFS.remove(path);
    return;
  }
  // Only the used part of the loop is written.
  FileHeader h = {LOOP_MAGIC, 1,
                  (uint16_t)(offsetof(cc::Loop, events) + loop.count * sizeof(cc::LoopEvent))};
  writeFile(path, h, &loop);
}

void storageLoadSlot(cc::Controller& ctl, uint8_t slot) {
  char path[16];
  slotPath(slot, path, sizeof(path));
  scratch.length = 0;
  scratch.count = 0;
  File f(InternalFS);
  if (f.open(path, FILE_O_READ)) {
    FileHeader h;
    bool ok = f.read((uint8_t*)&h, sizeof(h)) == (int)sizeof(h) && h.magic == LOOP_MAGIC &&
              h.version == 1 && h.size <= sizeof(scratch) &&
              f.read((uint8_t*)&scratch, h.size) == (int)h.size &&
              h.size == offsetof(cc::Loop, events) + scratch.count * sizeof(cc::LoopEvent);
    f.close();
    if (!ok) {
      scratch.length = 0;
      scratch.count = 0;
    }
  }
  ctl.loadLoop(scratch);
}

void storageService(cc::Controller& ctl, uint64_t now) {
  if (ctl.takeSettingsDirty()) {
    settingsPending = true;
    settingsAt = now + SAVE_DELAY_US;
  }
  uint8_t from, to;
  bool slotChange = ctl.takeSlotChange(from, to);
  if (ctl.takeLoopDirty()) {
    loopPending = true;
    loopPendingSlot = slotChange ? from : ctl.settings().loopSlot;
    loopAt = now + SAVE_DELAY_US;
  }
  if (slotChange) {
    // The controller has already stopped the transport for this.
    if (loopPending) saveSlot(loopPendingSlot, ctl.loop());
    loopPending = false;
    storageLoadSlot(ctl, to);
    return;
  }
  if (!ctl.idle()) return;
  if (settingsPending && now >= settingsAt) {
    settingsPending = false;
    FileHeader h = {SETTINGS_MAGIC, SETTINGS_VERSION, (uint16_t)sizeof(cc::Settings)};
    writeFile("/settings.bin", h, &ctl.settings());
  } else if (loopPending && now >= loopAt) {
    loopPending = false;
    saveSlot(loopPendingSlot, ctl.loop());
  }
}
