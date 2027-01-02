#if os(iOS) && ALBUMIST_OWNER
import Foundation
import BackgroundAssets
import System
import Network
import os

@available(iOS 26.0, *)
extension PackLink {
    static func classify(_ path: NWPath) -> PackLink {
        guard path.status == .satisfied else { return .offline }
        if path.isConstrained { return .constrained }
        if path.usesInterfaceType(.cellular) { return .cellular }
        if path.isExpensive { return .expensive } // Includes system-marked personal hotspots.
        if path.usesInterfaceType(.wiredEthernet) { return .wired }
        if path.usesInterfaceType(.wifi) { return .wifi }
        return .unknown
    }
}

@available(iOS 26.0, *)
struct AppleSource: PackSource {
    let snapshot: @Sendable () -> Conditions
    // Fresh, explicit approval for each pack, including possible network changes.
    let ask: @MainActor @Sendable (Int) async -> Bool

    func authorize(bytes: Int) async throws {
        try checkPolicy(snapshot(), needsNetwork: true)
        guard await ask(bytes) else { throw PackError.paused }
        try checkPolicy(snapshot(), needsNetwork: true)
    }

    func open(_ id: String) async throws -> FileHandle {
        let log = OSSignposter(subsystem: "Albumist", category: "WorldPacks")
        let span = log.beginInterval("OpenPack")
        defer { log.endInterval("OpenPack", span) }
        try checkPolicy(snapshot(), needsNetwork: true)
        let manager = AssetPackManager.shared
        let group = try await manager.assetPack(withID: id)
        try checkPolicy(snapshot(), needsNetwork: true)
        let stream = manager.statusUpdates(forAssetPackWithID: id)
        let monitor = Task {
            for await status in stream {
                if Task.isCancelled { return }
                if case let .downloading(_, progress) = status {
                    let s = snapshot()
                    if !s.link.permitsPack || s.powerSaving || !s.unlocked {
                        progress.cancel()
                        return
                    }
                }
            }
        }
        defer { monitor.cancel() }
        try checkPolicy(snapshot(), needsNetwork: true)
        try await manager.ensureLocalAvailability(of: group)
        let fd = try manager.descriptor(for: FilePath(id + ".bin"), searchingInAssetPackWithID: id)
        return FileHandle(fileDescriptor: fd.rawValue, closeOnDealloc: true)
    }

    func release(_ id: String) async throws {
        try await AssetPackManager.shared.remove(assetPackWithID: id)
        OSSignposter(subsystem: "Albumist", category: "WorldPacks").emitEvent("Released")
    }
}

// Created once per trip library. The film owner retains its normal URL scheme handler.
@available(iOS 26.0, *)
extension WorldPacks {
    func page(_ id: String) throws -> OwnWorldFiles {
        let shelf = OwnWorldShelf(folder: try beginFilm(id))
        guard let package = shelf.package() else { endFilm(id); throw PackError.invalid }
        return shelf.files(of: package)
    }
}


// Resolve the shared object only through this one reserved address.
// All ordinary assets keep the existing scheme handler's whitelist.
extension OwnWorldFiles {
    func packedAnswer(to url: URL, sharedFile: URL) -> Answer? {
        if url.absoluteString == "welt://insel/_common.bin" {
            return Answer(file: sharedFile, type: "application/octet-stream")
        }
        return answer(to: url)
    }
}

enum PackProbe {
    static func mark(_ phase: StaticString) {
        OSSignposter(subsystem: "Albumist", category: "WorldPacks").emitEvent(phase)
    }
}
#endif
