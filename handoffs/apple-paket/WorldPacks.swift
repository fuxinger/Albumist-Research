import Foundation
#if os(Linux)
import COpenSSL
import Glibc
#else
import CryptoKit
import Darwin
#endif

enum PackError: Error, Equatable {
    case invalid, version, space, paused, interrupted, busy
}

private func require(_ yes: Bool) throws {
    if !yes { throw PackError.invalid }
}

struct Piece: Codable, Equatable, Sendable {
    let name: String
    let size: Int
    let sha: String
}

private struct Area: Decodable, Sendable {
    let id: String
    let offset, size: Int
}

private struct Group: Decodable, Sendable {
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
    func authorize(bytes: Int) async throws
    // Ownership of an open, seekable file passes to the caller.
    func open(_ id: String) async throws -> FileHandle
    func release(_ id: String) async throws
}

enum PackLink: Sendable {
    case unknown, offline, wifi, wired, cellular, hotspot, expensive, constrained
    var permitsPack: Bool { self == .wifi || self == .wired }
}

enum Audit: Sendable { case selected, full }

struct Conditions: Sendable {
    var link: PackLink = .unknown
    var powerSaving = false
    var unlocked = true
    var available: Int64 = 0
}

struct PackReport: Sendable {
    var selectionKnown = true
    var updates = [String]()
    var ready = [String]()
    var unknown = [String]()
    var missing = [String]()
}

private func valid(_ key: String) -> Bool {
    !key.isEmpty && key.utf8.count <= 63 && key.first?.isLetter == true &&
    key.utf8.allSatisfy { (97...122).contains($0) || (48...57).contains($0) || $0 == 45 }
}

func checkPolicy(_ state: Conditions, needsNetwork: Bool = false) throws {
    try Task.checkCancellation()
    guard state.unlocked, !state.powerSaving, !needsNetwork || state.link.permitsPack else { throw PackError.paused }
}

// No package-sized Data, even if an individual file is the size of the area.
@discardableResult
private func transfer(_ input: FileHandle, _ count: Int, _ expected: String?,
                      output: FileHandle? = nil, tick: () throws -> Void = {}) throws -> String {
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
    let actual = hash.map { String(format: "%02x", $0) }.joined()
    try require(expected == nil || actual == expected)
    return actual
}

private func verify(_ url: URL, size: Int?, sha: String, tick: () throws -> Void = {}) throws {
    let f = try FileHandle(forReadingFrom: url)
    defer { try? f.close() }
    let bytes = try f.seekToEnd()
    try require(bytes <= 250_000_000 && (size == nil || size == Int(bytes)))
    try f.seek(toOffset: 0)
    try transfer(f, Int(bytes), sha, tick: tick)
}

// Compare kernel identity + change times, not just length. Only in-process, never persisted.
private struct Stamp: Equatable, Sendable {
    let device, inode, bytes, seconds, nano: UInt64

    init(_ url: URL) throws {
        var info = stat()
        guard lstat(url.path, &info) == 0 else {
            if errno == ENOENT { throw PackError.invalid }
            throw PackError.interrupted
        }
        try require(info.st_mode & S_IFMT == S_IFREG)
        device = UInt64(truncatingIfNeeded: info.st_dev)
        inode = UInt64(info.st_ino)
        bytes = UInt64(info.st_size)
        #if os(Linux)
        let t = info.st_ctim
        #else
        let t = info.st_ctimespec
        #endif
        seconds = UInt64(truncatingIfNeeded: t.tv_sec)
        nano = UInt64(t.tv_nsec)
    }
}

private struct Receipt: Codable, Sendable {
    let id: String
    let files: [Piece]
}

private func validate(_ rows: [Piece]) throws {
    try require((1...2000).contains(rows.count))
    var names = Set<String>()
    for f in rows {
        try require((0...250_000_000).contains(f.size) && names.insert(f.name.lowercased()).inserted &&
            f.sha.count == 64 && f.sha.allSatisfy(\.isHexDigit) &&
            !f.name.contains("\\") && !f.name.contains("\0") && !f.name.isEmpty &&
            f.name.split(separator: "/", omittingEmptySubsequences: false).allSatisfy {
                !$0.isEmpty && !$0.hasPrefix(".")
            } && !["verzeichnis.json","_common.bin"].contains(f.name.lowercased()))
    }
    try require(rows.reduce(0) { $0 + $1.size } <= 250_000_000 &&
                rows.contains { $0.name == "index.html" && $0.size > 0 } &&
                rows.contains { $0.name == "paket.json" && $0.size <= 262144 })
}

private func shipped(_ bundle: URL, _ id: String) throws -> [Piece] {
    let data = try Data(contentsOf: bundle.appendingPathComponent(id+".json"))
    let rows = try JSONDecoder().decode([Piece].self, from: data)
    try validate(rows)
    return rows
}

private func seal(_ dir: URL, _ receipt: Receipt) throws {
    let path = dir.appendingPathComponent("_edition")
    let data = try JSONEncoder().encode(receipt)
    try data.write(to: path)
    let f = try FileHandle(forReadingFrom: path)
    defer { try? f.close() }
    let digest = try transfer(f, data.count, nil)
    try Data(digest.utf8).write(to: dir.appendingPathComponent("_sha"))
}

private func local(_ dir: URL, _ id: String) throws -> [Piece] {
    let path = dir.appendingPathComponent("_edition")
    let checksum = dir.appendingPathComponent("_sha")
    let count = try Stamp(path).bytes
    try require(count <= 2_000_000 && (try Stamp(checksum)).bytes == 64)
    let digest = try String(contentsOf: checksum, encoding: .utf8)
    try verify(path, size: Int(count), sha: digest)
    let receipt = try JSONDecoder().decode(Receipt.self, from: Data(contentsOf: path))
    try require(receipt.id == id)
    try validate(receipt.files)
    return receipt.files
}

private func stamps(_ dir: URL, _ rows: [Piece]) throws -> [Stamp] {
    var result = try ["_edition","_sha","welt/verzeichnis.json"].map { try Stamp(dir.appendingPathComponent($0)) }
    let world = dir.appendingPathComponent("welt")
    for row in rows { result.append(try Stamp(world.appendingPathComponent(row.name))) }
    return result
}

private func checked(_ dir: URL, _ rows: [Piece], tick: () throws -> Void = {}) throws -> [Stamp] {
    let before = try stamps(dir, rows)
    let world = dir.appendingPathComponent("welt")
    for f in rows { try verify(world.appendingPathComponent(f.name), size: f.size, sha: f.sha, tick: tick) }
    try ShelfIndex.check(dir, rows)
    try require(before == (try stamps(dir, rows)))
    return before
}

private struct Checked: Sendable {
    let stamps: [Stamp]
    let update: Bool
}

@concurrent private func inspect(_ dir: URL, _ id: String, _ current: [Piece]?) async throws -> Checked {
    let rows = try local(dir, id)
    let marks = try checked(dir, rows) { try Task.checkCancellation() }
    return Checked(stamps: marks, update: current != nil && current != rows)
}

@concurrent private func examine(_ g: Group, _ input: FileHandle, _ audit: Audit,
                                  _ state: @Sendable () -> Conditions) async throws {
    try require(try input.seekToEnd() == g.size)
    try input.seek(toOffset: 0)
    guard try input.read(upToCount: 8) == Data("OWPACK01".utf8) else { throw PackError.version }
    if audit == .full {
        try input.seek(toOffset: 0)
        try transfer(input, g.size, g.sha) { try checkPolicy(state()) }
    }
}

@concurrent private func unpack(_ w: Area, _ input: FileHandle, _ rows: [Piece], _ stage: URL,
                                _ state: @Sendable () -> Conditions,
                                _ checkpoint: @Sendable () throws -> Void) async throws -> [Stamp] {
    let fm = FileManager.default
    func tick() throws { try checkPolicy(state()) }
    try require(rows.reduce(0) { $0 + $1.size } == w.size)
    guard state().available >= Int64(w.size) + 32_000_000 else { throw PackError.space }
    try input.seek(toOffset: UInt64(w.offset))
    let world = stage.appendingPathComponent("welt")
    for f in rows {
        try tick()
        let url = world.appendingPathComponent(f.name)
        try fm.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        guard fm.createFile(atPath: url.path, contents: nil) else { throw PackError.space }
        let out = try FileHandle(forWritingTo: url)
        defer { try? out.close() }
        try transfer(input, f.size, f.sha, output: out) { try tick(); try checkpoint() }
        try out.synchronize()
        try out.close()
    }
    try ShelfIndex.create(stage, rows)
    try seal(stage, Receipt(id: w.id, files: rows))
    try require(try local(stage, w.id) == rows)
    return try checked(stage, rows, tick: tick)
}

// Same volume. Never implement replacement as two non-atomic moves.
private func publish(_ stage: URL, _ dir: URL) throws {
    if !FileManager.default.fileExists(atPath: dir.path) {
        try FileManager.default.moveItem(at: stage, to: dir)
        return
    }
    #if os(Linux)
    let rc = renameat2(AT_FDCWD, stage.path, AT_FDCWD, dir.path, 2) // RENAME_EXCHANGE
    #else
    let rc = renamex_np(stage.path, dir.path, UInt32(RENAME_SWAP))
    #endif
    guard rc == 0 else { throw PackError.interrupted }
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
    private var known = false
    private var generation = 0
    private var playing = Set<String>()
    private let audit: Audit
    private var commonStamp: Stamp?
    private var warm = [String: [Stamp]]()
    private var running = false
    private var verified = [String: Bool]() // valid only within one sync, sole writer
    private var pending: URL { root.appendingPathComponent("_pending") }
    private var stage: URL { root.appendingPathComponent("_stage") }

    init(root: URL, bundle: URL, source: any PackSource, audit: Audit = .selected, state: @escaping @Sendable () -> Conditions,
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
        self.audit = audit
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
        known = true
        generation += 1
        var seen = Set<String>()
        wanted = trips.joined().filter { seen.insert($0).inserted }
    }

    var sharedFile: URL { bundle.appendingPathComponent("common.bin") }

    private func verifyCommon() throws {
        let stamp = try Stamp(sharedFile)
        guard commonStamp != stamp else { return }
        try verify(sharedFile, size: nil, sha: common)
        commonStamp = stamp
    }

    private func remember(_ id: String, _ marks: [Stamp]) {
        if warm.count >= 24 { warm.removeAll() }
        warm[id] = marks
    }

    // No calls to the loader here. Existing files are immutable until atomic replacement.
    func film(_ id: String) throws -> URL {
        try require(state().unlocked && wanted.contains(id) && valid(id))
        try verifyCommon()
        let dir = root.appendingPathComponent(id)
        let rows = try local(dir, id)
        if try stamps(dir, rows) != warm[id] { remember(id, try checked(dir, rows)) }
        event("FilmVerified")
        return dir
    }

    // One active viewer per ID. Call endFilm on dismissal including setup failures.
    func beginFilm(_ id: String) throws -> URL {
        guard !playing.contains(id) else { throw PackError.busy }
        let dir = try film(id)
        playing.insert(id)
        return dir
    }

    func endFilm(_ id: String) { playing.remove(id) }

    private func inventory() async throws -> PackReport {
        scan: while true {
            guard state().unlocked else { throw PackError.paused }
            let revision = generation
            let keep = Set(wanted.filter(valid))
            for item in try fm.contentsOfDirectory(at: root, includingPropertiesForKeys: nil) {
                let key = item.lastPathComponent
                if key != "_pending" && !keep.contains(key) {
                    guard !playing.contains(key) else { throw PackError.busy }
                    verified[key] = nil
                    warm[key] = nil
                    try fm.removeItem(at: item)
                }
            }
            var result = PackReport()
            for id in wanted {
                guard valid(id) else { result.unknown.append(id); continue }
                let dir = root.appendingPathComponent(id)
                if fm.fileExists(atPath: dir.path) {
                    if verified[id] == nil {
                        // A broken new bundle cannot invalidate a previously verified installation.
                        let current = route[id] == nil ? nil : try shipped(bundle, id)
                        do {
                            let info = try await inspect(dir, id, current)
                            guard revision == generation else { continue scan }
                            verified[id] = info.update
                            remember(id, info.stamps)
                        } catch {
                            guard revision == generation else { continue scan }
                            let e = error as NSError
                            guard state().unlocked, !playing.contains(id),
                                  (error as? PackError) == .invalid || error is DecodingError ||
                                (e.domain == NSCocoaErrorDomain && [NSFileReadNoSuchFileError, NSFileNoSuchFileError,
                                    NSFileReadInapplicableStringEncodingError].contains(e.code)) else { throw error }
                            warm[id] = nil
                            try fm.removeItem(at: dir)
                        }
                    }
                    if let update = verified[id] {
                        result.ready.append(id)
                        if update { result.updates.append(id) }
                        continue
                    }
                }
                if route[id] == nil { result.unknown.append(id) }
                else { result.missing.append(id) }
            }
            return result
        }
    }

    private func extract(_ g: Group, _ input: FileHandle, _ ids: [String]) async throws {
        event("ExtractionBegin")
        defer { try? input.close(); event("ExtractionEnd") }
        try await examine(g, input, audit, state)
        for id in ids {
            guard wanted.contains(id), let w = g.worlds.first(where: { $0.id == id }) else { continue }
            guard !playing.contains(id) else { throw PackError.busy }
            let rows = try shipped(bundle, id)
            defer { try? fm.removeItem(at: stage) }
            let marks = try await unpack(w, input, rows, stage, state, checkpoint)
            try checkPolicy(state())
            guard wanted.contains(id) else { continue }
            guard !playing.contains(id) else { throw PackError.busy }
            try publish(stage, root.appendingPathComponent(id))
            verified[id] = false
            remember(id, marks)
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
        guard known else { return PackReport(selectionKnown: false) }
        guard !running else { throw PackError.busy }
        running = true
        defer { running = false; verified.removeAll() }
        _ = try await inventory()
        try await release()
        try verifyCommon()
        while true {
            let report = try await inventory()
            let next = report.missing + report.updates.filter { !playing.contains($0) }
            guard let first = next.first, let g = route[first] else { return report }
            if report.missing.isEmpty && (!state().link.permitsPack || state().powerSaving) { return report }
            try checkPolicy(state(), needsNetwork: true)
            let need = g.worlds.filter { next.contains($0.id) }.reduce(0) { $0 + $1.size }
            guard state().available >= Int64(g.size + need + 32_000_000) else { throw PackError.space }
            let beforePrompt = generation
            try await source.authorize(bytes: g.size)
            guard generation == beforePrompt else { continue }
            try checkPolicy(state(), needsNetwork: true)
            guard state().available >= Int64(g.size + need + 32_000_000) else { throw PackError.space }
            try Data(g.id.utf8).write(to: pending, options: .atomic)
            do {
                try checkPolicy(state(), needsNetwork: true)
                let input = try await source.open(g.id)
                let ids: [String]
                do {
                    let current = try await inventory()
                    ids = current.missing + current.updates.filter { !playing.contains($0) }
                } catch { try? input.close(); throw error }
                try await extract(g, input, ids)
            } catch {
                try await release()
                throw error
            }
            try await release()
        }
    }
}
