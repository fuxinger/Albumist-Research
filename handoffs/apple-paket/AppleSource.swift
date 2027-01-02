#if os(iOS) && ALBUMIST_OWNER
import Foundation
import BackgroundAssets
import System
import os

@available(iOS 26.0, *)
struct AppleSource: PackSource {
    func open(_ id: String) async throws -> FileHandle {
        let log = OSSignposter(subsystem: "Albumist", category: "WorldPacks")
        let span = log.beginInterval("OpenPack")
        defer { log.endInterval("OpenPack", span) }
        let manager = AssetPackManager.shared
        let group = try await manager.assetPack(withID: id)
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
        let shelf = OwnWorldShelf(folder: try film(id))
        guard let package = shelf.package() else { throw PackError.invalid }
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
