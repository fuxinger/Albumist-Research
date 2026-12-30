// A274: Apple's feature print (revision 2, as the app's film uses it, `PhotoPrint`) of every picture of a folder: of the whole picture and of five
// parts of it. The simulator gives every picture the same print, a Mac does not. The log has numbers only.
//
// mac_abdruck <folder with N.jpg> <out.bin> <at once> [<words.jsonl> <minutes>]
// words.jsonl: what the app keeps of Apple's classification, one line per picture; after <minutes> no new picture is begun
// out.bin: per picture Int32 number, then `parts` rows of 768 Float16, each of length 1 (all zero: Vision gave none)
import CoreGraphics
import Foundation
import ImageIO
import Vision

let length = 768
/// The whole picture, its four corners and its middle, each part 60 % of the width and height.
let parts = [CGRect(x: 0, y: 0, width: 1, height: 1), CGRect(x: 0, y: 0, width: 0.6, height: 0.6), CGRect(x: 0.4, y: 0, width: 0.6, height: 0.6),
             CGRect(x: 0, y: 0.4, width: 0.6, height: 0.6), CGRect(x: 0.4, y: 0.4, width: 0.6, height: 0.6), CGRect(x: 0.2, y: 0.2, width: 0.6, height: 0.6)]

func load(_ path: String, _ edge: Int) -> CGImage? {
    guard let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil) else { return nil }
    return CGImageSourceCreateThumbnailAtIndex(source, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceShouldCacheImmediately: true,
        kCGImageSourceThumbnailMaxPixelSize: edge] as CFDictionary)
}

func row(_ data: Data) -> [Float]? {
    guard data.count == length * MemoryLayout<Float>.size else { return nil }
    let numbers = data.withUnsafeBytes { bytes in (0..<length).map { bytes.loadUnaligned(fromByteOffset: $0 * 4, as: Float.self) } }
    let size = numbers.reduce(0) { $0 + $1 * $1 }.squareRoot()
    return size.isFinite && size > 0 ? numbers.map { $0 / size } : nil
}

/// IEEE half precision, written by hand so that Linux tests the same code.
func half(_ f: Float) -> UInt16 {
    let b = f.bitPattern, sign = UInt16((b >> 16) & 0x8000), e = Int((b >> 23) & 0xff) - 112
    if e <= 0 {
        guard e > -11 else { return sign }
        let m = (b & 0x7f_ffff) | 0x80_0000, shift = UInt32(14 - e)
        return sign | UInt16((m + (1 << (shift - 1))) >> shift)
    }
    return sign | UInt16(min(0x7bff, ((UInt32(e) << 23 | (b & 0x7f_ffff)) + 0x1000) >> 13))
}

/// The labels the app keeps (`VisionAnalyzer`): from 0.1 on, or precise.
func words(_ n: Int, _ picture: CGImage) async -> String {
    guard let seen = try? await ClassifyImageRequest().perform(on: picture, orientation: .up) else { return "{\"n\":\(n)}\n" }
    let kept = seen.compactMap { label -> String? in
        let precise = label.hasMinimumRecall(0.01, forPrecision: 0.9)
        return label.confidence >= 0.1 || precise ? "[\"\(label.identifier)\",\(Int((label.confidence * 1000).rounded())),\(precise ? 1 : 0)]" : nil
    }
    return "{\"n\":\(n),\"l\":[\(kept.joined(separator: ","))]}\n"
}

func prints(_ n: Int, _ folder: String, _ wantsWords: Bool) async -> (Data, Int, String) {
    var out = Data(), failed = 0
    withUnsafeBytes(of: Int32(n).littleEndian) { out.append(contentsOf: $0) }
    let picture = load("\(folder)/\(n).jpg", 512)
    let request = GenerateImageFeaturePrintRequest(.revision2)
    for part in parts {
        var numbers: [Float]?
        if let picture {
            let box = CGRect(x: part.minX * Double(picture.width), y: part.minY * Double(picture.height),
                             width: part.width * Double(picture.width), height: part.height * Double(picture.height)).integral
            if let cut = part.width == 1 ? picture : picture.cropping(to: box), let made = try? await request.perform(on: cut, orientation: .up) {
                numbers = row(made.data)
            }
        }
        if numbers == nil { failed += 1 }
        for f in numbers ?? Array(repeating: 0, count: length) { withUnsafeBytes(of: half(f).littleEndian) { out.append(contentsOf: $0) } }
    }
    var said = ""
    if wantsWords, let picture { said = await words(n, picture) }
    return (out, failed, said)
}

@main struct MacAbdruck {
    static func main() async throws {
        let a = Array(CommandLine.arguments.dropFirst()), start = Date()
        guard a.count == 3 || a.count == 5, let atOnce = Int(a[2]) else { print("see the head of the file"); exit(2) }
        let numbers = try FileManager.default.contentsOfDirectory(atPath: a[0]).filter { $0.hasSuffix(".jpg") }.compactMap { Int($0.dropLast(4)) }.sorted()
        _ = FileManager.default.createFile(atPath: a[1], contents: nil)
        let file = try FileHandle(forWritingTo: URL(fileURLWithPath: a[1]))
        let limit = a.count == 5 ? Double(a[4]).map { $0 * 60 } ?? 0 : .infinity
        if a.count == 5 { _ = FileManager.default.createFile(atPath: a[3], contents: nil) }
        let list = a.count == 5 ? try FileHandle(forWritingTo: URL(fileURLWithPath: a[3])) : nil
        var done = 0, failed = 0
        try await withThrowingTaskGroup(of: (Data, Int, String).self) { group in
            var next = numbers.makeIterator()
            func add() {
                guard Date().timeIntervalSince(start) < limit, let n = next.next() else { return }
                group.addTask { await prints(n, a[0], a.count == 5) }
            }
            for _ in 0..<atOnce { add() }
            for try await (data, bad, said) in group {
                try file.write(contentsOf: data)
                try list?.write(contentsOf: Data(said.utf8))
                done += 1; failed += bad
                add()
                if done.isMultiple(of: 2_000) { print("A274 \(done) in \(Int(Date().timeIntervalSince(start))) s") }
            }
        }
        try file.close()
        // One picture alone, one after the other: what a print costs without company.
        let single = Date()
        let request = GenerateImageFeaturePrintRequest(.revision2)
        var alone = 0
        for n in numbers.prefix(200) { if let p = load("\(a[0])/\(n).jpg", 512), (try? await request.perform(on: p, orientation: .up)) != nil { alone += 1 } }
        print("A274 pictures=\(done) of=\(numbers.count) parts=\(parts.count) failed=\(failed) seconds=\(Int(Date().timeIntervalSince(start))) one-alone-ms=",
              alone > 0 ? Date().timeIntervalSince(single) * 1000 / Double(alone) : -1, "macos=\(ProcessInfo.processInfo.operatingSystemVersionString)")
        exit(done == 0 || failed * 20 > done * parts.count ? 1 : 0)
    }
}
