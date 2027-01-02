import Foundation
#if os(Linux)
import COpenSSL
#else
import CryptoKit
#endif

enum PackError: Error, Equatable {
    case invalid, version, space, paused, interrupted, busy
}

private func require(_ yes: Bool) throws {
    if !yes { throw PackError.invalid }
}

struct Piece: Decodable, Sendable {
    let name: String
    let size: Int
    let sha: String
}

struct Area: Decodable, Sendable {
    let id: String
    let offset, size: Int
}

struct Group: Decodable, Sendable {
    let id, sha: String
    let size: Int
    let worlds: [Area]
}

private struct Catalog: Decodable {
    let version: Int
    let common: String
    let packs: [Group]
}

protocol PackSource: Sendable {
    // Ownership of an open, seekable file passes to the caller.
    func open(_ id: String) async throws -> FileHandle
    func release(_ id: String) async throws
}

struct Conditions: Sendable {
    var online = true
    var powerSaving = false
    var unlocked = true
    var available: Int64 = 0
}

struct PackReport: Sendable {
    var ready = [String]()
    var unknown = [String]()
    var missing = [String]()
}

private func valid(_ key: String) -> Bool {
    !key.isEmpty && key.utf8.count <= 63 && key.first?.isLetter == true &&
    key.utf8.allSatisfy { (97...122).contains($0) || (48...57).contains($0) || $0 == 45 }
}

private func checkPolicy(_ state: Conditions, needsNetwork: Bool = false) throws {
    try Task.checkCancellation()
    guard state.unlocked, !state.powerSaving, !needsNetwork || state.online else { throw PackError.paused }
}

// No package-sized Data, even if an individual file is the size of the area.
private func transfer(_ input: FileHandle, _ count: Int, _ expected: String,
                      output: FileHandle? = nil, tick: () throws -> Void = {}) throws {
    #if os(Linux)
    guard let ctx = EVP_MD_CTX_new() else { throw PackError.space }
    defer { EVP_MD_CTX_free(ctx) }
    try require(EVP_DigestInit_ex(ctx, EVP_sha256(), nil) == 1)
    #else
    var ctx = SHA256()
    #endif
    var left = count
    while left > 0 {
        try tick()
        guard let data = try input.read(upToCount: min(left, 262144)), !data.isEmpty else { throw PackError.invalid }
        #if os(Linux)
        try require(data.withUnsafeBytes { EVP_DigestUpdate(ctx, $0.baseAddress, $0.count) } == 1)
        #else
        ctx.update(data: data)
        #endif
        try output?.write(contentsOf: data)
        left -= data.count
    }
    #if os(Linux)
    var hash = [UInt8](repeating: 0, count: 32)
    try require(EVP_DigestFinal_ex(ctx, &hash, nil) == 1)
    #else
    let hash = ctx.finalize()
    #endif
    try require(hash.map { String(format: "%02x", $0) }.joined() == expected)
}

private func verify(_ url: URL, size: Int?, sha: String, tick: () throws -> Void = {}) throws {
    let f = try FileHandle(forReadingFrom: url)
    defer { try? f.close() }
    let bytes = try f.seekToEnd()
    try require(bytes <= 250_000_000 && (size == nil || size == Int(bytes)))
    try f.seek(toOffset: 0)
    try transfer(f, Int(bytes), sha, tick: tick)
}

// One owner per dedicated root. Keep the signed bundle outside that root.
actor WorldPacks {
    private let root, bundle: URL
    private let source: any PackSource
    private let route: [String: Group]
    private let common: String
    private let state: @Sendable () -> Conditions
    private let event: @Sendable (StaticString) -> Void
    private let checkpoint: @Sendable () throws -> Void
    private let fm = FileManager.default
    private var wanted = [String]()
    private var running = false
    private var verified = Set<String>() // valid only within one sync, sole writer
    private var pending: URL { root.appendingPathComponent("_pending") }
    private var stage: URL { root.appendingPathComponent("_stage") }

    init(root: URL, bundle: URL, source: any PackSource, state: @escaping @Sendable () -> Conditions,
         event: @escaping @Sendable (StaticString) -> Void = { _ in },
         checkpoint: @escaping @Sendable () throws -> Void = {}) throws {
        let c = try JSONDecoder().decode(Catalog.self, from: Data(contentsOf: bundle.appendingPathComponent("_catalog.json")))
        guard c.version == 1 else { throw PackError.version }
        var route = [String: Group](), ids = Set<String>()
        try require(c.packs.count <= 200)
        for group in c.packs {
            try require(valid(group.id) && ids.insert(group.id).inserted && (1...26).contains(group.worlds.count))
            var pos = 8
            for w in group.worlds {
                try require(valid(w.id) && route[w.id] == nil && w.offset == pos && (1...250_000_000).contains(w.size))
                route[w.id] = group
                pos += w.size
            }
            try require(group.size == pos)
        }
        self.root = root
        self.bundle = bundle
        self.route = route
        self.common = c.common
        self.source = source
        self.state = state
        self.event = event
        self.checkpoint = checkpoint
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
    }

    // Frontmost trip first. Replacement while open/release awaits is seen before the next write.
    func replace(_ trips: [[String]]) {
        var seen = Set<String>()
        wanted = trips.joined().filter { seen.insert($0).inserted }
    }

    private func list(_ id: String) throws -> [Piece] {
        let rows = try JSONDecoder().decode([Piece].self, from: Data(contentsOf: bundle.appendingPathComponent(id+".json")))
        try require((1...2000).contains(rows.count))
        var names = Set<String>()
        for f in rows {
            try require((0...250_000_000).contains(f.size) && names.insert(f.name.lowercased()).inserted &&
                        !f.name.contains("\\") && !f.name.contains("\0") &&
                        f.name.split(separator: "/", omittingEmptySubsequences: false).allSatisfy {
                            !$0.isEmpty && !$0.hasPrefix(".")
                        } && f.name.lowercased() != "verzeichnis.json")
        }
        try require(rows.contains { $0.name == "index.html" && $0.size > 0 } &&
                    rows.contains { $0.name == "paket.json" && $0.size <= 262144 })
        return rows
    }

    private func checked(_ dir: URL, _ rows: [Piece], tick: () throws -> Void = {}) throws {
        let world = dir.appendingPathComponent("welt")
        for f in rows {
            let item = world.appendingPathComponent(f.name)
            let attr = try fm.attributesOfItem(atPath: item.path)
            try require(attr[.type] as? FileAttributeType == .typeRegular)
            try verify(item, size: f.size, sha: f.sha, tick: tick)
        }
        try ShelfIndex.check(dir, rows)
    }

    var sharedFile: URL { bundle.appendingPathComponent("common.bin") }

    // No calls to the loader here, even with a pending release or in Low Power Mode.
    func film(_ id: String) throws -> URL {
        try require(wanted.contains(id) && route[id] != nil)
        try verify(sharedFile, size: nil, sha: common)
        let dir = root.appendingPathComponent(id)
        try checked(dir, list(id))
        event("FilmVerified")
        return dir
    }

    private func inventory() throws -> PackReport {
        guard state().unlocked else { throw PackError.paused }
        let keep = Set(wanted.filter { route[$0] != nil })
        for item in try fm.contentsOfDirectory(at: root, includingPropertiesForKeys: nil) {
            let key = item.lastPathComponent
            if key != "_pending" && !keep.contains(key) {
                verified.remove(key)
                try fm.removeItem(at: item)
            }
        }
        var result = PackReport()
        for id in wanted {
            guard route[id] != nil else { result.unknown.append(id); continue }
            let dir = root.appendingPathComponent(id)
            if verified.contains(id) && fm.fileExists(atPath: dir.path) {
                result.ready.append(id)
                continue
            }
            let rows = try list(id)
            if fm.fileExists(atPath: dir.path) {
                do {
                    try checked(dir, rows)
                    verified.insert(id)
                    result.ready.append(id)
                    continue
                } catch {
                    // A locked volume or transient read failure must not erase a valid landscape.
                    let e = error as NSError
                    guard state().unlocked, error is PackError || error is DecodingError ||
                        (e.domain == NSCocoaErrorDomain && [NSFileReadNoSuchFileError, NSFileNoSuchFileError].contains(e.code)) else { throw error }
                    try fm.removeItem(at: dir)
                }
            }
            result.missing.append(id)
        }
        return result
    }

    private func extract(_ g: Group, _ input: FileHandle, _ ids: [String]) throws {
        event("ExtractionBegin")
        defer { try? input.close(); event("ExtractionEnd") }
        func tick() throws { try checkPolicy(state()) }
        let length = try input.seekToEnd()
        try require(length == g.size)
        try input.seek(toOffset: 0)
        guard try input.read(upToCount: 8) == Data("OWPACK01".utf8) else { throw PackError.version }
        try input.seek(toOffset: 0)
        try transfer(input, g.size, g.sha, tick: tick)
        for id in ids {
            guard let w = g.worlds.first(where: { $0.id == id }) else { continue }
            let rows = try list(id)
            try require(rows.reduce(0) { $0 + $1.size } == w.size)
            guard state().available >= Int64(w.size) + 32_000_000 else { throw PackError.space }
            try input.seek(toOffset: UInt64(w.offset))
            let world = stage.appendingPathComponent("welt")
            defer { try? fm.removeItem(at: stage) }
            for f in rows {
                try tick()
                let url = world.appendingPathComponent(f.name)
                try fm.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
                guard fm.createFile(atPath: url.path, contents: nil) else { throw PackError.space }
                let out = try FileHandle(forWritingTo: url)
                defer { try? out.close() }
                try transfer(input, f.size, f.sha, output: out) {
                    try tick()
                    try checkpoint()
                }
                try out.synchronize()
                try out.close()
            }
            try ShelfIndex.create(stage, rows)
            try checked(stage, rows, tick: tick)
            try tick()
            try fm.moveItem(at: stage, to: root.appendingPathComponent(id))
            verified.insert(id)
            event("AreaCommitted")
        }
    }

    private func release() async throws {
        if fm.fileExists(atPath: pending.path) {
            let key = try String(contentsOf: pending, encoding: .utf8)
            try require(valid(key))
            try await source.release(key)
            try fm.removeItem(at: pending)
        }
    }

    func sync() async throws -> PackReport {
        guard !running else { throw PackError.busy }
        running = true
        defer { running = false; verified.removeAll() }
        _ = try inventory()
        try await release()
        try verify(sharedFile, size: nil, sha: common)
        while true {
            let report = try inventory()
            guard let first = report.missing.first, let g = route[first] else { return report }
            try checkPolicy(state(), needsNetwork: true)
            let need = g.worlds.filter { report.missing.contains($0.id) }.reduce(0) { $0 + $1.size }
            guard state().available >= Int64(g.size + need + 32_000_000) else { throw PackError.space }
            try Data(g.id.utf8).write(to: pending, options: .atomic)
            do {
                let input = try await source.open(g.id)
                let ids: [String]
                do { ids = try inventory().missing }
                catch { try? input.close(); throw error }
                try extract(g, input, ids)
            } catch {
                try await release()
                throw error
            }
            try await release()
        }
    }
}
