// A139 klein: Apples Bilderkennung (Vision) auf einem Mac über eine Bildliste, mit denselben Anfragen wie die App
// (App/Albumist/Platform/VisionAnalyzer.swift), dazu Apples Bild-Fingerabdruck.
//
// Aufruf: apple_arm <Ordner mit PNG und liste.tsv> <Ausgabeordner> <gleichzeitig> [von] [bis]
// Ausgabe: werte.jsonl (je Bild Ästhetik, „utility“, sichere Labels, Zeit, Fehler), labels.f32 (Bilder × Labels),
// abdruck.f32 (Bilder × Länge), kopf.json (macOS, Labelnamen, Rechenwerke). Zeilen in der Reihenfolge der Liste.
import CoreGraphics
import Foundation
import ImageIO
import Vision
#if canImport(FoundationModels)
import FoundationModels
#endif

struct Ergebnis: Sendable {
    var id: String
    var labels: [Float] = []
    var sicher: [String] = []
    var aesthetik: Float?
    var utility: Bool?
    var abdruck: [Float] = []
    var ms: [Double] = []
    var fehler: [String] = []
}

func lade(_ pfad: String) -> CGImage? {
    guard let quelle = CGImageSourceCreateWithURL(URL(fileURLWithPath: pfad) as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(quelle, 0, [kCGImageSourceShouldCacheImmediately: true] as CFDictionary)
}

func rechne(_ id: String, _ ordner: String, _ platz: [String: Int]) async -> Ergebnis {
    var e = Ergebnis(id: id)
    guard let bild = lade("\(ordner)/\(id).png") else { e.fehler.append("nicht lesbar"); return e }
    let uhr = ContinuousClock()
    func miss<T>(_ name: String, _ arbeit: () async throws -> T) async -> T? {
        let start = uhr.now
        defer { let d = (uhr.now - start).components; e.ms.append(Double(d.seconds) * 1000 + Double(d.attoseconds) / 1e15) }
        do { return try await arbeit() } catch { e.fehler.append("\(name): \(error)"); return nil }
    }
    if let liste = await miss("labels", { try await ClassifyImageRequest().perform(on: bild, orientation: .up) }) {
        e.labels = Array(repeating: 0, count: platz.count)
        for l in liste {
            if let k = platz[l.identifier] { e.labels[k] = l.confidence }
            if l.hasMinimumRecall(0.01, forPrecision: 0.9) { e.sicher.append(l.identifier) }
        }
    }
    if let a = await miss("aesthetik", { try await CalculateImageAestheticsScoresRequest().perform(on: bild, orientation: .up) }) {
        e.aesthetik = a.overallScore
        e.utility = a.isUtility
    }
    if let p = await miss("abdruck", { try await GenerateImageFeaturePrintRequest().perform(on: bild, orientation: .up) }) {
        e.abdruck = p.data.withUnsafeBytes { Array($0.bindMemory(to: Float.self)) }
    }
    return e
}

@main struct AppleArm {
    static func main() async throws {
        let a = CommandLine.arguments
        guard a.count >= 4, let gleichzeitig = Int(a[3]) else { print("Aufruf: apple_arm Bilder Ausgabe gleichzeitig [von] [bis]"); exit(2) }
        let (ordner, ziel) = (a[1], a[2])
        try FileManager.default.createDirectory(atPath: ziel, withIntermediateDirectories: true)
        var ids = try String(contentsOfFile: "\(ordner)/liste.tsv", encoding: .utf8).split(separator: "\n").dropFirst()
            .map { String($0.prefix { $0 != "\t" }) }
        if a.count >= 6, let von = Int(a[4]), let bis = Int(a[5]) { ids = Array(ids[min(von, ids.count)..<min(bis, ids.count)]) }
        let namen = ClassifyImageRequest().supportedIdentifiers.sorted()
        let platz = Dictionary(uniqueKeysWithValues: namen.enumerated().map { ($1, $0) })
        var kopf: [String: Any] = ["macos": ProcessInfo.processInfo.operatingSystemVersionString, "labels": namen,
                                   "kerne": ProcessInfo.processInfo.activeProcessorCount, "gleichzeitig": gleichzeitig,
                                   "revision_labels": "\(ClassifyImageRequest().revision)",
                                   "revision_aesthetik": "\(CalculateImageAestheticsScoresRequest().revision)",
                                   "revision_abdruck": "\(GenerateImageFeaturePrintRequest().revision)"]
        #if canImport(FoundationModels)
        kopf["sprachmodell"] = "\(SystemLanguageModel.default.availability)"
        #else
        kopf["sprachmodell"] = "nicht im SDK"
        #endif
        let start = Date()
        var fertig: [Int: Ergebnis] = [:]
        await withTaskGroup(of: (Int, Ergebnis).self) { gruppe in
            var naechster = 0
            func nach() { if naechster < ids.count { let k = naechster, id = ids[k]; naechster += 1; gruppe.addTask { (k, await rechne(id, ordner, platz)) } } }
            for _ in 0..<gleichzeitig { nach() }
            for await (k, e) in gruppe { fertig[k] = e; nach() }
        }
        let sekunden = Date().timeIntervalSince(start)
        var zeilen = "", labels = Data(), abdruecke = Data()
        let laenge = fertig.values.map(\.abdruck.count).max() ?? 0
        for k in ids.indices.map({ $0 - ids.startIndex }) {
            guard let e = fertig[k] else { continue }
            var z: [String: Any] = ["id": e.id, "sicher": e.sicher.sorted(), "ms": e.ms.map { ($0 * 10).rounded() / 10 }]
            if let s = e.aesthetik { z["aesthetik"] = Double(s) }
            if let u = e.utility { z["utility"] = u }
            if !e.fehler.isEmpty { z["fehler"] = e.fehler }
            zeilen += String(decoding: try JSONSerialization.data(withJSONObject: z, options: [.sortedKeys]), as: UTF8.self) + "\n"
            let l = e.labels.isEmpty ? Array(repeating: Float.nan, count: namen.count) : e.labels
            let p = e.abdruck.count == laenge ? e.abdruck : Array(repeating: Float.nan, count: laenge)
            l.withUnsafeBytes { labels.append(contentsOf: $0) }
            p.withUnsafeBytes { abdruecke.append(contentsOf: $0) }
        }
        kopf["bilder"] = ids.count
        kopf["abdruck_laenge"] = laenge
        kopf["sekunden"] = sekunden
        try zeilen.write(toFile: "\(ziel)/werte.jsonl", atomically: true, encoding: .utf8)
        try labels.write(to: URL(fileURLWithPath: "\(ziel)/labels.f32"))
        try abdruecke.write(to: URL(fileURLWithPath: "\(ziel)/abdruck.f32"))
        try JSONSerialization.data(withJSONObject: kopf, options: [.sortedKeys]).write(to: URL(fileURLWithPath: "\(ziel)/kopf.json"))
        let fehler = fertig.values.filter { !$0.fehler.isEmpty }
        print("A139_APPLE bilder=\(ids.count) sekunden=\(String(format: "%.1f", sekunden)) gleichzeitig=\(gleichzeitig) fehler=\(fehler.count)",
              "macos=\(kopf["macos"]!) labels=\(namen.count) abdruck=\(laenge) sprachmodell=\(kopf["sprachmodell"]!)")
        for f in fehler.prefix(3) { print("A139_FEHLER \(f.id) \(f.fehler.joined(separator: " | ").prefix(300))") }
    }
}
