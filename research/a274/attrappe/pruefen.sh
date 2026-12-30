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
public struct ClassificationObservation: Sendable { public let identifier: String, confidence: Float
  public func hasMinimumRecall(_ r: Float, forPrecision p: Float) -> Bool { confidence > 0.8 } }
public struct ClassifyImageRequest: Sendable { public init() {}
  public func perform(on p: CGImage, orientation: CGImagePropertyOrientation?) async throws -> [ClassificationObservation] {
    [.init(identifier: "sofa", confidence: 0.85), .init(identifier: "sky", confidence: 0.12), .init(identifier: "cat", confidence: 0.05)] } }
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
LD_LIBRARY_PATH=$t:$LD_LIBRARY_PATH $t/p $t/b $t/o2.bin 2 $t/w.jsonl 1; cmp <(python3 -c "import sys;print(sorted(open('$t/o.bin','rb').read()[k*9220:(k+1)*9220] for k in range(3)))") <(python3 -c "import sys;print(sorted(open('$t/o2.bin','rb').read()[k*9220:(k+1)*9220] for k in range(3)))")
python3 -c "
import json; w={z['n']:z['l'] for z in map(json.loads,open('$t/w.jsonl'))}; assert w=={n:[['sofa',850,1],['sky',120,0]] for n in (3,17,20000)},w; print('words ok')"
LD_LIBRARY_PATH=$t:$LD_LIBRARY_PATH $t/p $t/b $t/o3.bin 2 $t/w3.jsonl 0 && exit 1; [ ! -s $t/w3.jsonl ]; echo 'time limit ok'
rm -r $t
