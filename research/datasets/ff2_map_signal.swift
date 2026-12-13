import Foundation

// Isolated map-specific source fragments, not the App target or Apple Vision.
// VisionAnalyzer.swift:341-343; AnalysisPipeline.swift:1955-1956, 2052-2054;
// ContentClassifiers.swift:35,42,48-51,54-64,69-71.
struct LabelScore { let identifier: String; let confidence: Double; let isPrecise: Bool? }
enum Reliability: Int, Comparable { case plausible, likely; static func < (a: Self, b: Self) -> Bool { a.rawValue < b.rawValue } }
func retained(_ confidence: Float, _ precise: Bool) -> [LabelScore] {
    guard confidence >= 0.1 || precise else { return [] }
    return [LabelScore(identifier: "map", confidence: Double(confidence), isPrecise: precise)]
}
func contains(_ keyword: String, lower: String, tokens: Set<String>) -> Bool {
    if keyword.count <= 4, keyword.allSatisfy(\.isLetter) { return tokens.contains(keyword) }
    return lower.contains(keyword)
}
func classifyMap(text: String, imageLabels: Set<String>) -> Reliability? {
    let lower = text.lowercased()
    let tokens = Set(lower.components(separatedBy: CharacterSet.letters.inverted).filter { !$0.isEmpty })
    let words = ["route", "km", "min", "abbiegen", "turn", "navigation", "ankunft", "eta", "fahrt starten", "directions"]
    let hits = words.filter { contains($0, lower: lower, tokens: tokens) }
    let needed = 3
    var result: Reliability? = hits.count >= needed ? (hits.count >= needed + 2 ? .likely : .plausible) : nil
    if imageLabels.contains("map") {
        result = max(result ?? .plausible, .likely)
    }
    return result
}
func baseline(_ labels: [LabelScore], _ text: String) -> Reliability? {
    classifyMap(text: text, imageLabels: Set(labels.map(\.identifier)))
}
// Candidate only: use existing taxonomy's >= 0.8 likely band for this unconditional boost.
// Do not change global label retention or calibrate Apple from fixtures.
func candidate(_ labels: [LabelScore], _ text: String) -> Reliability? {
    classifyMap(text: text, imageLabels: Set(labels.filter { $0.confidence.isFinite && $0.confidence >= 0.8 && $0.confidence <= 1 }.map(\.identifier)))
}
let neutral = "Produktdetails\nAdmin\nDetails ansehen"
let cases: [(String, [LabelScore], String, Reliability?)] = [
    ("no label", [], neutral, nil),
    ("weak retained map", retained(0.1, false), neutral, nil),
    ("weak precise retained map", retained(0.05, true), neutral, nil),
    ("moderate map", retained(0.55, false), neutral, nil),
    ("strong map", retained(0.8, false), neutral, .likely),
    ("text-only map", [], "Route 3 km, 10 min", .plausible),
    ("text plus weak map", retained(0.1, false), "Route 3 km, 10 min", .plausible),
    ("text plus strong map", retained(0.8, false), "Route 3 km, 10 min", .likely),
]
var a = 0, b = 0
for (name, labels, text, expected) in cases {
    let actualA = baseline(labels, text), actualB = candidate(labels, text)
    let passA = actualA == expected, passB = actualB == expected
    if passA { a += 1 }; if passB { b += 1 }
    print("\(name): expected=\(String(describing: expected)) A=\(String(describing: actualA)) \(passA ? "PASS" : "FAIL") B=\(String(describing: actualB)) \(passB ? "PASS" : "FAIL")")
}
print("A \(a)/\(cases.count), B \(b)/\(cases.count)")
precondition(a == 4 && b == 8)
