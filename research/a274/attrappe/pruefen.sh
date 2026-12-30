#!/bin/bash
# Compiles mac_abdruck.swift on Linux against small stand-ins for Apple's frameworks and checks what it writes.
set -e; cd "$(dirname "$0")"; t=$(mktemp -d); F="-swift-version 6 -module-cache-path $t/mc -I $t -L $t"
cat > $t/CoreGraphics.swift <<'S'
import Foundation
public final class CGImage: @unchecked Sendable { public let width: Int, height: Int; public init(_ w: Int, _ h: Int) { width = w; height = h }
  public func cropping(to r: CGRect) -> CGImage? { CGImage(Int(r.width), Int(r.height)) } }
public typealias CFURL = NSURL
public typealias CFDictionary = NSDictionary
S
cat > $t/ImageIO.swift <<'S'
import Foundation
import CoreGraphics
public final class CGImageSource {}
public let kCGImageSourceCreateThumbnailFromImageAlways = "a", kCGImageSourceCreateThumbnailWithTransform = "b", kCGImageSourceShouldCacheImmediately = "c", kCGImageSourceThumbnailMaxPixelSize = "d"
public func CGImageSourceCreateWithURL(_ u: CFURL, _ o: CFDictionary?) -> CGImageSource? { CGImageSource() }
public func CGImageSourceCreateThumbnailAtIndex(_ s: CGImageSource, _ i: Int, _ o: CFDictionary?) -> CGImage? { CGImage(500, 300) }
S
cat > $t/Vision.swift <<'S'
import Foundation
import CoreGraphics
public enum CGImagePropertyOrientation: Sendable { case up }
public struct FeaturePrintObservation: Sendable { public let data: Data }
public struct GenerateImageFeaturePrintRequest: Sendable { public enum Revision: Sendable { case revision2 }; public init(_ r: Revision) {}
  public func perform(on p: CGImage, orientation: CGImagePropertyOrientation?) async throws -> FeaturePrintObservation {
    .init(data: (0..<768).map { Float($0 - 384) * Float(p.width) }.withUnsafeBufferPointer { Data(buffer: $0) }) } }
S
for m in CoreGraphics ImageIO Vision; do swiftc $F -emit-module -emit-library -module-name $m $t/$m.swift -o $t/lib$m.so -emit-module-path $t/$m.swiftmodule $(ls $t/lib*.so 2>/dev/null | sed 's/.*lib\(.*\)\.so/-l\1/'); done
swiftc $F -parse-as-library ../mac_abdruck.swift -o $t/p -lCoreGraphics -lImageIO -lVision
mkdir $t/b; touch $t/b/{3,17,20000}.jpg; LD_LIBRARY_PATH=$t:$LD_LIBRARY_PATH $t/p $t/b $t/o.bin 2
python3 - $t/o.bin <<'P'
import sys, struct
d = open(sys.argv[1], 'rb').read(); s = 4 + 6 * 768 * 2; assert len(d) == 3 * s
want = [(i - 384) for i in range(768)]; l = sum(x * x for x in want) ** .5
for k in range(3):
    n, *f = struct.unpack_from('<i4608e', d, k * s); assert n in (3, 17, 20000)
    assert max(abs(f[p * 768 + i] - want[i] / l) for p in range(6) for i in range(768)) < 3e-5
print('ok')
P
rm -r $t
