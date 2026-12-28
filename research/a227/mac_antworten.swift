// A227: Was Apples Bilderkennung zu jedem Bild eines Ordners antwortet, mit denselben Anfragen wie die App
// (App/Albumist/Platform/VisionAnalyzer.swift und VisionAnalyzer+SecondLook.swift). Der Simulator kann das nicht, der Mac schon.
//
// Aufruf: mac_antworten <Ordner mit N.jpg> <Ausgabe.jsonl> <gleichzeitig>
// Je Bild eine Zeile: Nummer, Größe, Labels (Name, Wert, sicher), Ästhetik, „utility“; nur bei dokumentähnlichen Bildern auch, was die
// App dann liest: Text, Codes und ob auf der Vorschau gar nichts steht. Auf dem Bildschirm stehen nur Zahlen.
import CoreGraphics
import Foundation
import ImageIO
import Vision

struct Zeile: Codable, Sendable {
    var n: Int
    var w = 0, h = 0
    var l: [Label] = []
    var s: Double?
    var u: Bool?
    var t: String?
    var b: [String]?
    var q: Bool?
    var o: String?   // `TextAnalysis.OpenCode`: ein Code, den niemand lesen kann (unread), oder die Suche nach Codes ging nicht (checkFailed)
    var e: [String] = []
}

struct Label: Codable, Sendable {
    let i: String
    let c: Double
    let p: Bool
}

func lade(_ pfad: String, _ kante: Int) -> CGImage? {
    guard let quelle = CGImageSourceCreateWithURL(URL(fileURLWithPath: pfad) as CFURL, nil) else { return nil }
    return CGImageSourceCreateThumbnailAtIndex(quelle, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceShouldCacheImmediately: true,
        kCGImageSourceThumbnailMaxPixelSize: kante] as CFDictionary)
}

/// `VisionAnalyzer.textRequest`
func textAnfrage() -> RecognizeTextRequest {
    var anfrage = RecognizeTextRequest()
    anfrage.recognitionLevel = .accurate
    anfrage.usesLanguageCorrection = true
    anfrage.recognitionLanguages = [Locale.Language(identifier: "de-DE"), Locale.Language(identifier: "en-US")]
    return anfrage
}

/// `ContentAnalysis.isDocumentLike`: nur dann liest die App den Text.
func wieDokument(_ z: Zeile) -> Bool {
    z.u == true || z.l.contains { ["document", "receipt", "printed_page", "envelope", "ticket"].contains($0.i) && $0.c >= 0.5 }
}

func rechne(_ n: Int, _ ordner: String) async -> Zeile {
    var z = Zeile(n: n)
    let pfad = "\(ordner)/\(n).jpg"
    guard let bild = lade(pfad, 512) else { z.e.append("nicht lesbar"); return z }
    (z.w, z.h) = (bild.width, bild.height)
    do {
        z.l = try await ClassifyImageRequest().perform(on: bild, orientation: .up).compactMap {
            let sicher = $0.hasMinimumRecall(0.01, forPrecision: 0.9)
            guard $0.confidence >= 0.1 || sicher else { return nil }
            return Label(i: $0.identifier, c: Double($0.confidence), p: sicher)
        }
    } catch { z.e.append("labels") }
    do {
        let a = try await CalculateImageAestheticsScoresRequest().perform(on: bild, orientation: .up)
        (z.s, z.u) = (Double(a.overallScore), a.isUtility)
    } catch { z.e.append("aesthetik") }
    guard wieDokument(z) else { return z }
    do {
        let gross = lade(pfad, 2_400) ?? bild
        z.t = try await textAnfrage().perform(on: gross, orientation: .up).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
        let codes = (try? await DetectBarcodesRequest().perform(on: gross, orientation: .up))?.map(\.payloadString)
        z.b = (codes ?? []).compactMap(\.self)
        if let codes { z.o = codes.contains(nil) ? "unread" : nil } else { z.o = "checkFailed" }
        let leer = try await textAnfrage().perform(on: bild, orientation: .up).isEmpty
        z.q = leer ? (try await DetectBarcodesRequest().perform(on: bild, orientation: .up)).isEmpty : false
    } catch { z.e.append("text") }
    return z
}

@main struct MacAntworten {
    static func main() async throws {
        let a = CommandLine.arguments
        guard a.count == 4, let gleichzeitig = Int(a[3]) else { print("Aufruf: mac_antworten Ordner Ausgabe gleichzeitig"); exit(2) }
        let ordner = a[1]
        let nummern = try FileManager.default.contentsOfDirectory(atPath: ordner).filter { $0.hasSuffix(".jpg") }
            .compactMap { Int($0.dropLast(4)) }.sorted()
        let start = Date()
        var fertig: [Zeile] = []
        await withTaskGroup(of: Zeile.self) { gruppe in
            var naechste = nummern.makeIterator()
            func nach() { if let n = naechste.next() { gruppe.addTask { await rechne(n, ordner) } } }
            for _ in 0..<gleichzeitig { nach() }
            for await z in gruppe {
                fertig.append(z); nach()
                if fertig.count.isMultiple(of: 1_000) { print("A227 \(fertig.count) in \(Int(Date().timeIntervalSince(start))) s") }
            }
        }
        let ein = JSONEncoder()
        ein.outputFormatting = [.sortedKeys]
        var aus = Data()
        for z in fertig.sorted(by: { $0.n < $1.n }) { aus.append(try ein.encode(z)); aus.append(10) }
        try aus.write(to: URL(fileURLWithPath: a[2]))
        let fehler = Dictionary(grouping: fertig.flatMap(\.e), by: { $0 }).mapValues(\.count)
        print("A227 bilder=\(nummern.count) sekunden=\(Int(Date().timeIntervalSince(start))) gelesen=\(fertig.filter { $0.t != nil }.count)",
              "fehler=\(fehler) macos=\(ProcessInfo.processInfo.operatingSystemVersionString)")
        exit(fertig.isEmpty || fertig.filter { !$0.e.isEmpty }.count * 20 > fertig.count ? 1 : 0)
    }
}
