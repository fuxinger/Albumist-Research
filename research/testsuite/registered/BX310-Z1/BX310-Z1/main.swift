import Foundation
struct History: Codable { let id: String; let members: [String] }
struct Trial: Codable { let previous: [History]; let current: [History] }
@main struct Probe {
 static func main() throws {
  let a = CommandLine.arguments
  let cases = try JSONDecoder().decode([Trial].self, from: Data(contentsOf: URL(fileURLWithPath:a[1])))
  let output = cases.map { c in
   let p = c.previous.map { TripIdentity(id: AlbumistID($0.id), members: $0.members.map { AssetID($0) }) }
   let t = c.current.map { h in Trip(id: AlbumistID(h.id), start: Date(timeIntervalSince1970:0), end: Date(timeIntervalSince1970:1), geotaggedAssetIDs: h.members.map { AssetID($0) }, inferredAssetIDs: [], centroid: GeoCoordinate(latitude:0, longitude:0), maxDistanceFromHomeMeters:0, distinctStops:1, kind:.dayTrip) }
   return TripIdentity.carryOver(t, from:p).map { $0.id.rawValue }
  }
  try JSONEncoder().encode(output).write(to: URL(fileURLWithPath:a[2]))
 }
}
