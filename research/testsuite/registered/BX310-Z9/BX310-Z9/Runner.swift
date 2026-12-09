import Foundation
struct Input: Codable {let id:Int;let family:String;let proposal:[String];let excluded:[String];let target:String?;let sourceIDs:[String];let albums:[String:[String]];let restricted:[String];let ignored:[String];let blocked:[String];let neverTarget:[String];let neverSource:[String];let rejected:Bool;let deleted:Bool;let mode:String;let caller:Bool?}
struct Output: Codable {let id:Int;let adds:[String];let wishes:[String];let creates:Int;let deletes:Int;let removes:Int;let blocked:Bool;let conflicts:[String];let status:String;let operations:[String]}
@main struct Runner {
 static func main() throws {
 let rows=try JSONDecoder().decode([Input].self,from:FileHandle.standardInput.readDataToEndOfFile())
 let out=rows.map { r -> Output in
 let sourceID=AlbumistID("proposal"); let ids:(String)->AssetID={AssetID($0)};let cs:(String)->CollectionID={CollectionID($0)}
 let inv=CollectionInventory(r.albums.map{key,val in CollectionSnapshot(id:cs(key),title:"Album \(key)",kind:r.restricted.contains(key) ? .restrictedAlbum : .userAlbum,assetIDs:Set(val.map(ids)))})
 var ov:[UserOverride]=[]
 for a in r.ignored { ov.append(.init(scope:.asset(ids(a)),decision:.ignoreAsset)) }
 for a in r.blocked { ov.append(.init(scope:.asset(ids(a)),decision:.excludeFromAnalysis)) }
 for a in r.neverTarget { if let t=r.target { ov.append(.init(scope:.assetInAlbum(ids(a),cs(t)),decision:.neverAdd)) } }
 for a in r.neverSource { ov.append(.init(scope:.assetInSource(ids(a),sourceID),decision:.neverAdd)) }
 if r.rejected {ov.append(.init(scope:.source(sourceID),decision:.rejectProposal))}; if r.deleted {ov.append(.init(scope:.source(sourceID),decision:.doNotRecreateAlbum))}
 let p=AlbumProposal(id:sourceID,kind:r.caller == true ? .rule : .customPeriod,title:r.caller == true ? "Album \(r.target ?? "")" : "Combined memories",assetIDs:Set(r.proposal.map(ids)))
 let decision:ProposalDecision = r.mode == "merge" ? .merge(target:r.target.map(cs),sources:r.sourceIDs.map(cs),title:nil,folderPath:nil) : r.target.map{.extendExisting(cs($0))} ?? .createNew(title:nil,folderPath:nil)
 let item=ConfirmedProposal(proposal:p,decision:decision,excluded:Set(r.excluded.map(ids)))
 let plan=OrganizationPlanner(rootFolderTitle:"",chunkSize:r.caller == true ? 500 : 7).makePlan(id:AlbumistID("plan"),from:[item],inventory:inv,overrides:OverrideSet(ov),now:Date(timeIntervalSince1970:0))
 var adds:[String]=[];var creates=0,deletes=0,removes=0;var ops:[String]=[]
 for s in plan.steps {switch s.operation {case .addAssets(let ref,let a): adds += a.map(\.rawValue);ops.append("add:\(ref)");case .createAlbum: creates+=1;ops.append("createAlbum");case .deleteCollection: deletes+=1;ops.append("delete");case .removeAssets: removes+=1;ops.append("remove");default: ops.append(String(describing:s.operation))}}
 return Output(id:r.id,adds:adds.sorted(),wishes:(plan.wanted ?? []).flatMap{$0.assets.map(\.rawValue)}.sorted(),creates:creates,deletes:deletes,removes:removes,blocked:plan.conflicts.contains{$0.isBlocking},conflicts:plan.conflicts.map{String(describing:$0)}.sorted(),status:plan.status.rawValue,operations:ops)
 };FileHandle.standardOutput.write(try JSONEncoder().encode(out))
 }
}
