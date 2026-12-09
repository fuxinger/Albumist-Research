import Foundation
struct Input: Codable { let id:Int; let albums:[[String]]; let excluded:[Int]; let restricted:[Int]; let j:Double; let c:Double }
struct Group: Codable { let ids:[Int]; let distinct:Int; let memberships:Int }
struct Output: Codable { let id:Int; let groups:[Group] }
@main struct Runner {
 static func main() throws {
  let input = try JSONDecoder().decode([Input].self,from:FileHandle.standardInput.readDataToEndOfFile())
  let rows = input.map { r -> Output in
    let a = r.albums.enumerated().map { i,x in CollectionSnapshot(id:CollectionID("a\(i)"),title:"Album \(i)",kind:r.restricted.contains(i) ? .restrictedAlbum : .userAlbum,assetIDs:Set(x.map{AssetID($0)})) }
    var m=AlbumOverlapAnalyzer();m.minJaccard=r.j;m.minContainment=r.c
    let res=m.suggestions(in:CollectionInventory(a),excluding:Set(r.excluded.map{CollectionID("a\($0)")}))
    return Output(id:r.id,groups:res.map{Group(ids:$0.albumIDs.map{Int($0.rawValue.dropFirst())!}.sorted(),distinct:$0.distinctAssetCount,memberships:$0.totalMemberships)}.sorted{ $0.ids.lexicographicallyPrecedes($1.ids) })
  }
  FileHandle.standardOutput.write(try JSONEncoder().encode(rows))
 }
}
