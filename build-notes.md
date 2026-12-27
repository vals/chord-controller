# Build notes: the first board (rev 0.3)

One board has been built, in December 2026. It plays, but two connections on it failed. Read this before you solder or order more boards.

| Fault | State | What to do on your build |
| --- | --- | --- |
| Encoder rotation did nothing | Fixed with two wires | Use plenty of heat and solder on the encoder legs, check them with a meter, add the wires if needed |
| Did not run on battery | **Not working when last measured, 2026-12-19.** No repair is recorded since. Ran fine on USB | Check the BAT+ joint before the display covers it |

## 1. Encoder: turning the knob does nothing

**Symptom.** Pressing the knob worked, turning it did not.

**Cause.** On the built board neither encoder signal leg (A and B) had a connection to the XIAO (D8 and D9). The XIAO joints, the encoder and the firmware were all fine, and the board file does connect them. The likely reason, not proven: the A and B traces leave the encoder pads on the front of the board, under the encoder body, while the legs are soldered from the back. The only link between the two sides is the metal lining of each hole. If that is damaged, solder on the back never reaches the trace. The middle leg and the push switch also connect on the back, so they kept working.

**Fix.** Two thin insulated wires on the back, about 11 cm in a straight line, 13 to 15 cm along the route drawn:

- encoder A (square pad, nearest the rear edge) to XIAO D8
- encoder B (nearest the keys) to XIAO D9

![encoder repair wires](build-notes/encoder-repair-wires.png)

The end points are read from the board file. The route is a suggestion: keep the wires flat, away from the key sockets and the battery, and tape them down. The case has room for them.

**Before you add wires**, meter from each encoder leg to its XIAO pad with USB unplugged and the battery out. A powered board makes the meter's beeps meaningless.

**For a next board revision:** route A and B on the back as well, or add a via beside each pad.

## 2. Battery: worked only on USB

**Measured on 2026-12-19**, at the two J3 pins from the back:

| Test | Reading | Expected |
| --- | --- | --- |
| Battery in, USB out | +3.9 V | 3.7 to 4.2 V |
| Battery out, USB in, switch in either position | -0.01 V | About 4 V from the XIAO's charger, in the ON position. This is from how the charger chip normally behaves, not seen on this board |

So the battery and its polarity were fine, and the path between J3 + and the XIAO's BAT+ pad was broken. Two parts are on that path: the power switch SW16 and the solder-filled BAT+ hole under the display. The hole is the likelier one. It is 0.6 mm wide and has to carry solder down to a pad on the XIAO that you cannot see. This was not confirmed.

![where to measure](build-notes/battery-probe-j3.png)

**The planned next step:** take the top plate off and check for a beep from J3 + to the solder on BAT+, in both switch positions. A beep in one position clears the switch and points to the hole; the repair is then flux, more heat and more solder until it bonds to the XIAO pad. The display may have to come off. The switch legs to probe are in [battery-probe-switch.png](build-notes/battery-probe-switch.png).

**Do not** feed the battery into the XIAO's 5V pin as a shortcut. USB would push 5 V straight into the cell.

**On a new build:** do Check C in the [assembly guide](assembly-guide/assembly-guide.md) after step 5 and before the display goes on.

**For a next board revision:** move the BAT holes out from under the display, or make them larger.

## 3. Smaller findings

- **The display looks dead if it only leans in its holes.** The firmware sets it up once, at start-up, and blanks it after 30 s without a key press. Solder it, then press reset.
- **The controller switches itself off after 10 minutes without a key press.** A key or the reset button wakes it. The code is written to stay on while a computer is connected, but [flash-notes.md](firmware/flash-notes.md) describes the USB device disappearing too.
- **The power-off time (`DEEP_SLEEP_MS`), encoder direction and steps per click** are set in [firmware/include/config.h](firmware/include/config.h).
- **Flashing on an Apple Silicon Mac** needs the newer compiler already pinned in `firmware/platformio.ini`.
