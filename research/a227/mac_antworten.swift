// A227: Was Apples Bilderkennung zu jedem Bild eines Ordners antwortet, mit denselben Anfragen wie die App
// (App/Albumist/Platform/VisionAnalyzer.swift und VisionAnalyzer+SecondLook.swift). Der Simulator kann das nicht, der Mac schon.
//
// mac_antworten bilder    <Ordner mit N.jpg> <Datei.jsonl> <gleichzeitig>            Labels (Name, Wert, sicher), Ästhetik, „utility“
// mac_antworten text      <Ordner> <Datei.jsonl> <gleichzeitig> <Lesart> <Sekunden>  dazu, was die App bei dokumentähnlichen Bildern liest:
//                         Text, Codes und ob auf der Vorschau gar nichts steht; nach den Sekunden bleibt der Rest offen („text-zeit“)
// mac_antworten textprobe <Ordner mit FREIEN Bildern> <Datei für die Lesart>         welche Lesart auf diesem Mac überhaupt antwortet
//
// Auf GitHubs Macs (virtuelle Maschinen) scheiterte die Anfrage der App nach Text an jedem Bild (28.12.2026). Darum die Lesarten.
// Auf dem Bildschirm stehen nur Zahlen, Fehlertexte nur aus der Probe mit freien Bildern.
import CoreGraphics
import CoreML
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

/// Wie die App (`wieApp`), dieselbe Erkennung auf einem festen Rechenwerk, oder Apples schnelle Erkennung.
enum Lesart: Int, CaseIterable, Sendable {
    case wieApp, prozessor, grafik, schnell
}

func lade(_ pfad: String, _ kante: Int) -> CGImage? {
    guard let quelle = CGImageSourceCreateWithURL(URL(fileURLWithPath: pfad) as CFURL, nil) else { return nil }
    return CGImageSourceCreateThumbnailAtIndex(quelle, 0, [kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceShouldCacheImmediately: true,
        kCGImageSourceThumbnailMaxPixelSize: kante] as CFDictionary)
}

/// `VisionAnalyzer.textRequest`
func textAnfrage(_ art: Lesart) -> RecognizeTextRequest {
    var anfrage = RecognizeTextRequest()
    anfrage.recognitionLevel = art == .schnell ? .fast : .accurate
    anfrage.usesLanguageCorrection = true
    anfrage.recognitionLanguages = [Locale.Language(identifier: "de-DE"), Locale.Language(identifier: "en-US")]
    guard art == .prozessor || art == .grafik else { return anfrage }
    for (stufe, geraete) in anfrage.supportedComputeStageDevices {
        let passend = geraete.first { geraet in
            switch geraet {
            case .cpu: art == .prozessor
            case .gpu: art == .grafik
            default: false
            }
        }
        if let passend { anfrage.setComputeDevice(passend, for: stufe) }
    }
    return anfrage
}

/// `ContentAnalysis.isDocumentLike`: nur dann liest die App den Text.
func wieDokument(_ z: Zeile) -> Bool {
    z.u == true || z.l.contains { ["document", "receipt", "printed_page", "envelope", "ticket"].contains($0.i) && $0.c >= 0.5 }
}

func erkenne(_ n: Int, _ ordner: String) async -> Zeile {
    var z = Zeile(n: n)
    guard let bild = lade("\(ordner)/\(n).jpg", 512) else { z.e.append("nicht lesbar"); return z }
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
    return z
}

func lies(_ bild: CGImage, _ art: Lesart) async throws -> [String] {
    try await textAnfrage(art).perform(on: bild, orientation: .up).compactMap { $0.topCandidates(1).first?.string }
}

func ergaenze(_ alt: Zeile, _ ordner: String, _ art: Lesart) async -> Zeile {
    var z = alt
    let pfad = "\(ordner)/\(z.n).jpg"
    guard let vorschau = lade(pfad, 512) else { return z }
    let gross = lade(pfad, 2_400) ?? vorschau
    let codes = (try? await DetectBarcodesRequest().perform(on: gross, orientation: .up))?.map(\.payloadString)
    z.b = (codes ?? []).compactMap(\.self)
    if let codes { z.o = codes.contains(nil) ? "unread" : nil } else { z.o = "checkFailed" }
    do {
        let zeilen = try await lies(gross, art)
        z.t = zeilen.joined(separator: "\n")
        // Ist das Bild nicht größer als die Vorschau, ist die zweite Frage der App dieselbe.
        if gross.width == vorschau.width, gross.height == vorschau.height {
            z.q = zeilen.isEmpty && codes?.isEmpty == true
        } else {
            let leer = try await lies(vorschau, art).isEmpty
            z.q = leer ? (try await DetectBarcodesRequest().perform(on: vorschau, orientation: .up)).isEmpty : false
        }
    } catch { z.e.append("text") }
    return z
}

/// Alles Offene, höchstens `gleichzeitig` auf einmal; nach `bis` beginnt nichts Neues mehr.
func jedes<E: Sendable>(_ liste: [E], _ gleichzeitig: Int, bis: Date = .distantFuture, _ tu: @escaping @Sendable (E) async -> Zeile) async -> [Zeile] {
    let start = Date()
    var fertig: [Zeile] = []
    await withTaskGroup(of: Zeile.self) { gruppe in
        var naechste = liste.makeIterator()
        func nach() { if Date() < bis, let n = naechste.next() { gruppe.addTask { await tu(n) } } }
        for _ in 0..<gleichzeitig { nach() }
        for await z in gruppe {
            fertig.append(z)
            nach()
            if fertig.count.isMultiple(of: 1_000) { print("A227 \(fertig.count) in \(Int(Date().timeIntervalSince(start))) s") }
        }
    }
    return fertig
}

func nummern(_ ordner: String) throws -> [Int] {
    try FileManager.default.contentsOfDirectory(atPath: ordner).filter { $0.hasSuffix(".jpg") }.compactMap { Int($0.dropLast(4)) }.sorted()
}

func schreibe(_ zeilen: [Zeile], _ datei: String) throws {
    let ein = JSONEncoder()
    ein.outputFormatting = [.sortedKeys]
    var aus = Data()
    for z in zeilen.sorted(by: { $0.n < $1.n }) { aus.append(try ein.encode(z)); aus.append(10) }
    try aus.write(to: URL(fileURLWithPath: datei))
}

func bericht(_ was: String, _ zeilen: [Zeile], _ start: Date) {
    let fehler = Dictionary(grouping: zeilen.flatMap(\.e), by: { $0 }).mapValues(\.count)
    print("A227 \(was)=\(zeilen.count) sekunden=\(Int(Date().timeIntervalSince(start))) gelesen=\(zeilen.filter { $0.t != nil }.count)",
          "fehler=\(fehler) macos=\(ProcessInfo.processInfo.operatingSystemVersionString)")
}

/// Jede Lesart an 24 freien Bildern: wie viele antworten, wie viele Wörter, wie lange. Die erste, die fast immer antwortet und etwas liest, gilt.
func textprobe(_ ordner: String) async throws -> Lesart? {
    let alle = try nummern(ordner), probe = stride(from: 0, to: alle.count, by: max(1, alle.count / 24)).map { alle[$0] }
    var gewaehlt: Lesart?
    for art in Lesart.allCases {
        var gut = 0, worte = 0, grund = ""
        let start = Date()
        for n in probe {
            guard let bild = lade("\(ordner)/\(n).jpg", 2_400) else { continue }
            do {
                worte += try await lies(bild, art).joined(separator: " ").split(separator: " ").count
                gut += 1
            } catch {
                grund = String("\(error)".prefix(300))
                if gut == 0, n == probe[min(3, probe.count - 1)] { break }   // antwortet gar nicht
            }
        }
        print("A227 lesart=\(art) antworten=\(gut)/\(probe.count) worte=\(worte) sekunden=\(Int(Date().timeIntervalSince(start))) fehler=\(grund)")
        if gewaehlt == nil, gut * 10 >= probe.count * 9, worte > 0 { gewaehlt = art }
    }
    return gewaehlt
}

@main struct MacAntworten {
    static func main() async throws {
        let a = Array(CommandLine.arguments.dropFirst()), start = Date()
        switch (a.first, a.count) {
        case ("bilder", 4):
            let ordner = a[1], zeilen = await jedes(try nummern(ordner), Int(a[3]) ?? 3) { await erkenne($0, ordner) }
            try schreibe(zeilen, a[2])
            bericht("bilder", zeilen, start)
            exit(zeilen.isEmpty || zeilen.count { !$0.e.isEmpty } * 20 > zeilen.count ? 1 : 0)
        case ("text", 6):
            let ordner = a[1], art = Lesart(rawValue: Int(a[4]) ?? 0) ?? .wieApp, lesen = JSONDecoder()
            let alt = try String(contentsOfFile: a[2], encoding: .utf8).split(separator: "\n").map { try lesen.decode(Zeile.self, from: Data($0.utf8)) }
            let offen = alt.filter(wieDokument), bis = start.addingTimeInterval(Double(a[5]) ?? 600)
            let neu = await jedes(offen, Int(a[3]) ?? 2, bis: bis) { await ergaenze($0, ordner, art) }
            let je = Dictionary(uniqueKeysWithValues: neu.map { ($0.n, $0) }), ids = Set(offen.map(\.n))
            try schreibe(alt.map { z in
                if let fertig = je[z.n] { return fertig }
                guard ids.contains(z.n) else { return z }
                var ohne = z
                ohne.e.append("text-zeit")
                return ohne
            }, a[2])
            bericht("dokumente \(neu.count) von \(offen.count), lesart=\(art), davon", neu, start)
        case ("textprobe", 3):
            let art = try await textprobe(a[1])
            print("A227 gewählt=\(art.map { "\($0)" } ?? "keine")")
            try "\(art?.rawValue ?? -1)".write(toFile: a[2], atomically: true, encoding: .utf8)
        default:
            print("Aufruf: siehe Kopf der Datei")
            exit(2)
        }
    }
}
