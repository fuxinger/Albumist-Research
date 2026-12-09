import Foundation
struct Input: Codable { let id: Int; let coords: [[Double]]; let times: [Double] }
struct Output: Codable { let id: Int; let kind: String; let stops: Int }
@main struct Runner {
 static func main() throws {
  let rows = try JSONDecoder().decode([Input].self, from: FileHandle.standardInput.readDataToEndOfFile())
  var cal = Calendar(identifier:.gregorian); cal.timeZone = TimeZone(secondsFromGMT:0)!
  let out = rows.map { r -> Output in
   let x = TripDetector.classify(dates:r.times.map{Date(timeIntervalSince1970:$0)}, coordinates:r.coords.map{GeoCoordinate(latitude:$0[0],longitude:$0[1])},calendar:cal)
   return Output(id:r.id,kind:x.kind.rawValue,stops:x.stops)
  }; FileHandle.standardOutput.write(try JSONEncoder().encode(out))
 }
}
