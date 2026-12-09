import Foundation
struct Input: Codable { let id: Int; let zone: String; let start: Double; let end: Double }
struct Output: Codable { let id: Int; let kind: String; let candidateDayTrip: Bool; let detectedKinds: [String] }
@main struct Runner {
 static func main() throws {
  let input = try JSONDecoder().decode([Input].self, from: FileHandle.standardInput.readDataToEndOfFile())
  let result = input.map { row -> Output in
   var cal = Calendar(identifier: .gregorian); cal.timeZone = TimeZone(identifier: row.zone)!
   let start = Date(timeIntervalSince1970: row.start), end = Date(timeIntervalSince1970: row.end)
   let p = GeoCoordinate(latitude: 47, longitude: 8)
   let o = TripDetector.classify(dates: [start,end], coordinates: [p,p], calendar: cal)
   let startDay = cal.startOfDay(for: start), localEnd = cal.startOfDay(for: end)
   let endDay = cal.component(.hour, from:end) < 4 ? cal.date(byAdding:.day,value:-1,to:localEnd)! : localEnd
   let dates = [start, start.addingTimeInterval(300), start.addingTimeInterval(600), start.addingTimeInterval(900), end]
   let assets = dates.enumerated().map { i,d in AssetSnapshot(id: AssetID("p\(i)"), creationDate:d, location:p) }
   let home = HomeSettings(mode:.confirmed, confirmed:HomePlace(center:GeoCoordinate(latitude:52.5,longitude:13.4),components:nil))
   let detected = TripDetector(calendar:cal).detect(in:assets,home:home)
   return Output(id:row.id,kind:o.kind.rawValue,candidateDayTrip:max(startDay,endDay) == startDay,detectedKinds:detected.map { $0.kind.rawValue })
  }
  FileHandle.standardOutput.write(try JSONEncoder().encode(result))
 }
}
