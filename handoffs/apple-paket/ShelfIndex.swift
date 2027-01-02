import Foundation

// Only this seam depends on Albumist. Build alongside OwnWorldShelf & OwnWorldArchive.
// The test substitute cannot be selected in a shipping build.
enum ShelfIndex {
    static func index(_ folder: URL) -> URL {
        folder.appendingPathComponent("welt/verzeichnis.json")
    }

    private static func encoded(_ dir: URL, _ rows: [Piece]) throws -> Data {
        let sizes = Dictionary(uniqueKeysWithValues: rows.map { ($0.name, $0.size) })
        let json = JSONEncoder()
        json.outputFormatting = [.sortedKeys]
        let bytes = try Data(contentsOf: dir.appendingPathComponent("welt/paket.json"))
        #if ALBUMIST_OWNER
        guard sizes.keys.allSatisfy(OwnWorldArchive.isSafe),
              rows.count <= OwnWorldArchive.mostFiles,
              sizes.values.reduce(0, +) <= OwnWorldArchive.mostBytes else { throw PackError.invalid }
        let decoder = JSONDecoder()
        let label = try decoder.decode(OwnWorldPackage.Label.self, from: bytes)
        let photos = (label.fotos ?? []).filter { $0.stop >= 0 && sizes[$0.file] != nil }
        var trip = (try? decoder.decode(OwnWorldPackage.TripLabel.self, from: bytes))?.reise
        if trip?.isRight == false { trip = nil }
        var above = (try? decoder.decode(OwnWorldPackage.AboveLabel.self, from: bytes))?.oben
        if let top = above, sizes[top.file] == nil || !top.isRight ||
            !top.shows((trip ?? .sample).stops.map(\.coordinate)) { above = nil }
        return try json.encode(OwnWorldPackage(number: label.nummer, place: label.ort,
            sources: label.quellen ?? [], photos: photos, trip: trip, above: above, files: sizes))
        #elseif os(Linux)
        _ = try JSONSerialization.jsonObject(with: bytes)
        return try json.encode(["files": sizes])
        #else
        #error("Compile with the existing Albumist owner models.")
        #endif
    }

    static func create(_ dir: URL, _ rows: [Piece]) throws {
        try encoded(dir, rows).write(to: index(dir))
    }

    static func check(_ dir: URL, _ rows: [Piece]) throws {
        let expected = try encoded(dir, rows)
        let attr = try FileManager.default.attributesOfItem(atPath: index(dir).path)
        guard (attr[.size] as? NSNumber)?.intValue == expected.count,
              try Data(contentsOf: index(dir)) == expected else { throw PackError.invalid }
        #if ALBUMIST_OWNER
        let shelf = OwnWorldShelf(folder: dir)
        guard let package = shelf.package(), let start = URL(string: OwnWorldFiles.start),
              shelf.files(of: package).answer(to: start) != nil else { throw PackError.invalid }
        #endif
    }
}
