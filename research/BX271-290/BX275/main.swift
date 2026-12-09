import Foundation
struct Sample: Codable { var lat: Double; var lon: Double; var accuracy: Double? }
struct Output: Codable { var accepted: Bool; var distance: Double? }
@main struct Probe {
 static func main() throws {
  let input = try JSONDecoder().decode([Sample].self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
  let home = GeoCoordinate(latitude: 48, longitude: 11)
  let result = input.enumerated().map { i,s in
   let a = AssetSnapshot(id: AssetID(String(i)), location: GeoCoordinate(latitude:s.lat,longitude:s.lon), locationAccuracy:s.accuracy)
   return Output(accepted:a.usableLocation != nil, distance:a.usableLocation.map { GeoMath.distance($0, home) })
  }
  try JSONEncoder().encode(result).write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
 }
}
