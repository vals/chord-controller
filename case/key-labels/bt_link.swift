// Sends one print job to the P-touch Cube over a Bluetooth serial channel it opens itself.
// macOS's /dev/cu.PT-P300BT* port is not used: after it has been closed once it can stop connecting.
// Built and started by print_labels.py. Arguments: log file, minutes to wait, job file (leave out to only read status).
import Foundation
import IOBluetooth

let args = CommandLine.arguments
let logPath = args[1], minutes = Double(args[2])!
let job = args.count > 3 ? try! Data(contentsOf: URL(fileURLWithPath: args[3])) : nil
FileManager.default.createFile(atPath: logPath, contents: nil)
let logFile = FileHandle(forWritingAtPath: logPath)!
func log(_ s: String) { logFile.write((s + "\n").data(using: .utf8)!) }
func spin(_ seconds: Double, until done: () -> Bool = { false }) {
    let end = Date(timeIntervalSinceNow: seconds)
    while !done() && Date() < end { RunLoop.current.run(mode: .default, before: Date(timeIntervalSinceNow: 0.05)) }
}
func hex(_ b: [UInt8]) -> String { b.map { String(format: "%02x", $0) }.joined(separator: " ") }

final class Link: NSObject, IOBluetoothRFCOMMChannelDelegate {
    var rx = [UInt8](), opened: IOReturn?, closed = false, channel: IOBluetoothRFCOMMChannel?
    func rfcommChannelOpenComplete(_ c: IOBluetoothRFCOMMChannel!, status e: IOReturn) { opened = e }
    func rfcommChannelClosed(_ c: IOBluetoothRFCOMMChannel!) { closed = true }
    func rfcommChannelData(_ c: IOBluetoothRFCOMMChannel!, data p: UnsafeMutableRawPointer!, length n: Int) {
        rx += [UInt8](UnsafeRawBufferPointer(start: p, count: n))
    }
    func open(_ dev: IOBluetoothDevice) -> Bool {
        let spp = IOBluetoothSDPUUID(uuid16: 0x1101)
        if dev.getServiceRecord(for: spp) == nil {
            dev.performSDPQuery(nil); spin(6) { dev.getServiceRecord(for: spp) != nil }
        }
        var id: BluetoothRFCOMMChannelID = 1
        _ = dev.getServiceRecord(for: spp)?.getRFCOMMChannelID(&id)
        let r = dev.openRFCOMMChannelAsync(&channel, withChannelID: id, delegate: self)
        if r == kIOReturnSuccess { spin(12) { self.opened != nil } }
        if r != kIOReturnSuccess || opened != kIOReturnSuccess {
            log("no link yet (start \(String(format: "%08x", r)), result \(opened.map { String(format: "%08x", $0) } ?? "none"))")
            return false
        }
        return true
    }
    func send(_ d: Data) -> Bool {
        let mtu = max(Int(channel!.getMTU()), 64); var i = 0
        while i < d.count {
            var part = [UInt8](d[i..<min(i + mtu, d.count)]); let n = part.count
            if closed || channel!.writeSync(&part, length: UInt16(n)) != kIOReturnSuccess { return false }
            i += n
        }
        return true
    }
    func reply(_ seconds: Double) -> [UInt8]? {
        spin(seconds) { self.rx.count >= 32 || self.closed }
        if rx.count < 32 { return nil }
        defer { rx.removeFirst(32) }
        return Array(rx[0..<32])
    }
    func close(_ dev: IOBluetoothDevice) {
        _ = channel?.close(); spin(1) { self.closed }
        dev.closeConnection(); spin(0.5)
    }
}

let start = Data(count: 64) + Data([0x1b, 0x40, 0x1b, 0x69, 0x61, 0x01])
let ask = start + Data([0x1b, 0x69, 0x53])
let end = Date(timeIntervalSinceNow: minutes * 60)
repeat {
    let paired = (IOBluetoothDevice.pairedDevices() ?? []).compactMap { $0 as? IOBluetoothDevice }
    guard let dev = paired.first(where: { ($0.name ?? "").hasPrefix("PT-P300BT") }) else {
        log("not paired (\(paired.count) paired devices visible)"); spin(5); continue
    }
    let link = Link()
    guard link.open(dev), link.send(ask), let st = link.reply(5) else { link.close(dev); spin(3); continue }
    log("status " + hex(st))
    guard let job = job else { link.close(dev); log("done"); exit(0) }
    if st[8] != 0 || st[9] != 0 || st[19] != 0 || st[10] != 12 || st[11] != job[0] {
        link.close(dev); log("stop: printer not ready, or not the 12 mm tape this job was made for"); exit(2)
    }
    // From here on there is no second attempt, so a failure can never print two strips.
    log("sending")
    guard link.send(start + job.dropFirst()) else { link.close(dev); log("stop: link lost while sending"); exit(3) }
    let limit = Date(timeIntervalSinceNow: 90)
    while Date() < limit && !link.closed {
        guard let r = link.reply(5) else { continue }
        log("status " + hex(r))
        if r[8] != 0 || r[9] != 0 || r[18] == 2 { link.close(dev); log("stop: printer error"); exit(4) }
        if r[18] == 1 { _ = link.send(start); link.close(dev); log("printed"); exit(0) }
    }
    link.close(dev); log("stop: the printer never confirmed that it finished"); exit(5)
} while Date() < end
log("stop: no answer in time, nothing was printed"); exit(1)
