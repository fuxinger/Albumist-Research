import Foundation
struct Photo: Codable { let id:String; let time:Double?; let rank:Int }
struct Trial: Codable { let photos:[Photo]; let cover:String?; let count:Int }
@main struct Probe {
 static func main() throws {
  let args=CommandLine.arguments
  let trials=try JSONDecoder().decode([Trial].self,from:Data(contentsOf:URL(fileURLWithPath:args[1])))
  let outputs=trials.map { t in
   let ids=t.photos.map{AssetID($0.id)}
   let dates=Dictionary(uniqueKeysWithValues:t.photos.compactMap{ p in p.time.map{(AssetID(p.id),Date(timeIntervalSince1970:$0))} })
   let ranks=Dictionary(uniqueKeysWithValues:t.photos.filter{$0.rank != 0}.map{(AssetID($0.id),PreviewRank(rawValue:$0.rank)! )})
   return PreviewPicker.pick(ids,dates:dates,cover:t.cover.map{AssetID($0)},count:t.count,ranks:ranks).map{$0.rawValue}
  }
  try JSONEncoder().encode(outputs).write(to:URL(fileURLWithPath:args[2]))
 }
}
