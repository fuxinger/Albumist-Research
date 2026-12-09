import Foundation
struct Input: Codable { let id:Int; let proposals:[[String]]; let albums:[[String]]; let order:[Int]; let names:[String]; let albumNames:[String]; let restricted:[Int]; let rejected:[[Int]]; let assignment:Int?; let reserved:Bool }
struct Candidate: Codable { let album:String; let relation:String; let shared:Int; let purity:Double; let coverage:Double; let editable:Bool }
struct Result: Codable { let proposal:String; let status:String; let best:String?; let candidates:[Candidate] }
struct Output: Codable { let id:Int; let results:[Result]; let reads:Int; let photoReads:Int; let runs:Int; let ns:UInt64 }
@main struct Runner {
 static func main() throws {
  let rows = try JSONDecoder().decode([Input].self,from:FileHandle.standardInput.readDataToEndOfFile())
  let out=rows.map { r -> Output in
   let p=r.proposals.enumerated().map{i,a in AlbumProposal(id:AlbumistID("p\(i)"),kind:.customPeriod,title:r.names[i],assetIDs:Set(a.map{AssetID($0)}))}
   let a=r.albums.enumerated().map{i,a in CollectionSnapshot(id:CollectionID("a\(i)"),title:r.albumNames[i],kind:r.restricted.contains(i) ? .restrictedAlbum : .userAlbum,assetIDs:Set(a.map{AssetID($0)}))}
   let ov=OverrideSet(r.rejected.map{UserOverride(scope:.albumForSource(CollectionID("a\($0[1])"),AlbumistID("p\($0[0])")),decision:.notMatchingAlbum)})
   let inv=CollectionInventory(a); var stats=AlbumMatcher.Stats(); let start=DispatchTime.now().uptimeNanoseconds; let res=AlbumMatcher().match(r.order.map{p[$0]},against:inv,overrides:ov,assignments:r.assignment.map { [AlbumistID("p\($0)"):CollectionID("a0")] } ?? [:],reserved:r.reserved ? [CollectionID("a0")] : [],trips:[],stats:&stats); let elapsed=DispatchTime.now().uptimeNanoseconds-start
   return Output(id:r.id,results:res.values.sorted{$0.proposalID.rawValue<$1.proposalID.rawValue}.map{x in Result(proposal:x.proposalID.rawValue,status:x.status.rawValue,best:x.best?.albumID.rawValue,candidates:([x.best].compactMap{$0}+x.alternatives).map{Candidate(album:$0.albumID.rawValue,relation:$0.relation.rawValue,shared:$0.metrics.intersection,purity:$0.metrics.purity,coverage:$0.metrics.coverage,editable:$0.isEditable)}.sorted{$0.album<$1.album})},reads:stats.membershipReads,photoReads:stats.albumPhotoReads,runs:stats.proposalRuns,ns:elapsed)
  };FileHandle.standardOutput.write(try JSONEncoder().encode(out))
 }
}
