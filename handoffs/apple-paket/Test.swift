#if os(Linux)
import Foundation
import Glibc

private let fm = FileManager.default
private let places = ["florenz","san-gimignano","siena","zermatt","kotor"]
private let normal = Conditions(available: 3_000_000_000)
private func expect(_ b: Bool, _ why: String = #function, line: Int = #line) {
    if !b { fatalError("\(why) line \(line)") }
}
private func files(_ url: URL) throws -> Set<String> { Set(try fm.contentsOfDirectory(atPath: url.path)) }

private actor Fake: PackSource {
    let source: URL
    var calls: [String] = []
    var holding: String?
    var failRelease = false
    var hook: (@Sendable () async throws -> Void)?
    var stopAt: Int?
    init(_ url: URL) { source = url }
    func configure(fail: Bool = false, stop: Int? = nil, hook: (@Sendable () async throws -> Void)? = nil) {
        failRelease = fail
        stopAt = stop
        self.hook = hook
    }
    func open(_ id: String) async throws -> FileHandle {
        expect(holding == nil)
        holding = id
        calls.append("+"+id)
        let f = try FileHandle(forReadingFrom: source.appendingPathComponent("Apple/\(id)/\(id).bin"))
        if let stopAt {
            let bytes = try f.seekToEnd()
            try f.seek(toOffset: 0)
            let read = try f.read(upToCount: Int(bytes)*stopAt/100)
            expect(read?.count == Int(bytes)*stopAt/100)
            try f.close()
            throw PackError.interrupted
        }
        let action = hook
        hook = nil
        try await action?()
        return f
    }
    func release(_ id: String) throws {
        calls.append("-"+id)
        if failRelease { throw PackError.interrupted }
        expect(holding == nil || holding == id)
        holding = nil
    }
}

private func fails(_ w: WorldPacks, _ expected: PackError) async {
    do { _ = try await w.sync(); fatalError("unexpected success \(expected)") }
    catch { expect(error as? PackError == expected, "\(error) vs \(expected)") }
}

private final class Switch: @unchecked Sendable {
    private let lock = NSLock()
    private var value = normal
    private var ticks = 0
    func set(_ state: Conditions) { lock.withLock { value = state } }
    func get() -> Conditions { lock.withLock { value } }
    func tick(_ mode: String) throws {
        try lock.withLock {
            ticks += 1
            if ticks != 2 { return }
            if mode == "crash" { _exit(77) }
            if mode == "lock" { value.unlocked = false }
            if mode == "abort" { throw PackError.interrupted }
        }
    }
}

@main enum Tests {
    static func main() async throws {
        let args = CommandLine.arguments
        let src = URL(fileURLWithPath: args[1], isDirectory: true)
        let root = URL(fileURLWithPath: args[2], isDirectory: true)
        let mode = args[3]
        let fake = Fake(src), sw = Switch()
        func make(_ fault: String = "") throws -> WorldPacks {
            try WorldPacks(root: root, bundle: src.appendingPathComponent("Bundle"), source: fake,
                           state: { sw.get() }, checkpoint: { try sw.tick(fault) })
        }
        let store = try make(mode)
        await store.replace([places])
        if mode == "crash" { _ = try await store.sync(); fatalError() }
        if mode == "restart" {
            expect(try files(root) == ["_pending","_stage"])
            expect((try? await store.film("florenz")) == nil)
            _ = try await store.sync()
            expect(await fake.calls.first == "-gruppe-a")
            expect(try files(root) == Set(places))
            print("PASS killed process / restart + cleanup")
            return
        }
        if mode == "large" {
            let start = ContinuousClock.now
            let report = try await store.sync()
            expect(report.ready == places && report.missing.isEmpty)
            expect(try files(root) == Set(places))
            let took = start.duration(to: .now)
            sw.set(Conditions(online: false))
            let t = ContinuousClock.now
            let dir = try await store.film(places[0])
            expect(try String(contentsOf: dir.appendingPathComponent("welt/index.html"), encoding: .utf8).contains("florenz"))
            print("PASS five, sync \(took), offline HTML \(t.duration(to: .now))")
            _ = try await store.sync()
            expect(await fake.calls == ["+gruppe-a","-gruppe-a"])
            return
        }
        if mode == "lock" || mode == "abort" {
            await fails(store, mode == "lock" ? .paused : .interrupted)
            expect(try files(root).isEmpty)
            sw.set(normal)
            _ = try await store.sync()
            print("PASS \(mode) halfway / recovery")
            return
        }
        if ["version","short","damaged","wrongpiece"].contains(mode) {
            await fails(store, mode == "version" ? .version : .invalid)
            expect(try files(root).isEmpty)
            expect(await fake.calls == ["+gruppe-a","-gruppe-a"])
            print("PASS \(mode)")
            return
        }
        await store.replace([])
        expect(try await store.sync().ready.isEmpty)
        await store.replace([["unknown"]])
        expect(try await store.sync().unknown == ["unknown"])
        await store.replace([[places[0]]])
        sw.set(Conditions(online: false))
        await fails(store, .paused)
        sw.set(Conditions(powerSaving: true))
        await fails(store, .paused)
        sw.set(Conditions(available: 5))
        await fails(store, .space)
        expect(await fake.calls.isEmpty)
        sw.set(normal)
        await fake.configure(stop: 60)
        await fails(store, .interrupted)
        expect(try files(root).isEmpty)
        await fake.configure(hook: {
            await fails(store, .busy)
            await store.replace([["siena","zermatt"],["san-gimignano","siena"]])
        })
        let report = try await store.sync()
        expect(report.ready == ["siena","zermatt","san-gimignano"])
        expect(try files(root) == Set(report.ready))
        expect(await fake.calls == ["+gruppe-a","-gruppe-a","+gruppe-a","-gruppe-a","+gruppe-b","-gruppe-b"])
        sw.set(Conditions(online: false))
        _ = try await store.film("siena")
        _ = try await store.sync()
        expect(await fake.calls.count == 6)
        await store.replace(Array(repeating: ["siena"], count: 300))
        expect(try await store.sync().ready == ["siena"])
        expect(try files(root) == ["siena"])
        let file = root.appendingPathComponent("siena/welt/index.html")
        let bytes = try Data(contentsOf: file)
        try Data(repeating: 88, count: bytes.count).write(to: file)
        expect((try? await store.film("siena")) == nil)
        await fails(store, .paused)
        expect(try files(root).isEmpty)
        sw.set(normal)
        await fake.configure(fail: true)
        await fails(store, .interrupted)
        expect(try files(root) == ["siena","_pending"])
        let retry = try make()
        await retry.replace([["kotor","siena"]])
        await fake.configure()
        _ = try await retry.sync()
        expect(await fake.calls.suffix(3) == ["-gruppe-a","+gruppe-b","-gruppe-b"])
        try fm.removeItem(at: file)
        _ = try await retry.sync()
        expect(try Data(contentsOf: file) == bytes)
        await retry.replace([])
        _ = try await retry.sync()
        expect(try files(root).isEmpty)
        print("PASS 0/1/300 trips, unknown, offline before/during/after, 60%, power, space, concurrent change, dedup, repeat, deletion, damaged cache, pending release")
    }
}
#endif
