// Standalone synthetic generator probe. Not the App or its reference export patch.
import Foundation
struct C { let latitude:Double; let longitude:Double; init(_ a:Double,_ b:Double){latitude=a;longitude=b} }
struct Seeded: RandomNumberGenerator {
 var state: UInt64
 mutating func next() -> UInt64 { state &+= 0x9E3779B97F4A7C15; var z=state; z=(z ^ (z >> 30)) &* 0xBF58476D1CE4E5B9; z=(z ^ (z >> 27)) &* 0x94D049BB133111EB; return z ^ (z >> 31) }
}
func dist(_ a:C,_ b:C)->Double{let p=a.latitude * .pi / 180,q=b.latitude * .pi / 180;let dy=q-p,dx=(b.longitude-a.longitude) * .pi / 180;let h=sin(dy/2)*sin(dy/2)+cos(p)*cos(q)*sin(dx/2)*sin(dx/2);return 2*6371008.8*asin(min(1,sqrt(h)))}
func offset(_ c:C,km:Double,bearing:Double)->C {let rad=bearing*Double.pi/180;return C(c.latitude+km/111*cos(rad),c.longitude+km/(111*cos(c.latitude*Double.pi/180))*sin(rad))}
func jitter(_ c:C,seed:Int)->C {let a=Double((seed &* 2_654_435_761)%1000)/1000.0-0.5;let b=Double((seed &* 40_503 &+ 17)%1000)/1000.0-0.5;let dLat=a*60/111_320.0;let dLon=b*60/(111_320.0*cos(c.latitude * .pi / 180));return C(c.latitude+dLat,c.longitude+dLon)}
let homes=[C(48.1371,11.5754),C(53.5511,9.9937),C(48.2082,16.3738),C(47.3769,8.5417),C(52.52,13.405)]
let destinations=[C(41.8986,12.4769),C(43.7696,11.2558),C(40.8518,14.2681),C(45.6389,10.7203),C(-33.8688,151.2093),C(48.8566,2.3522),C(41.3874,2.1686),C(38.7223,-9.1393),C(40.7128,-74.006),C(35.6762,139.6503),C(64.1466,-21.9426),C(37.9838,23.7275)]
let answers=[(homes[0],"de"),(destinations[0],"it"),(C(47.5903,7.5893),"ch"),(destinations[3],"it")]
func loc(_ c:C)->[String:Any]{let i=answers.indices.min{dist(c,answers[$0].0)<dist(c,answers[$1].0)}!;return ["lat":c.latitude,"lon":c.longitude,"city":"s-c\(i+1)","country":"s-l\(answers[i].1)"]}
var cal=Calendar(identifier:.gregorian);cal.timeZone=TimeZone(secondsFromGMT:0)!
let fmt=DateFormatter();fmt.locale=Locale(identifier:"en_US_POSIX");fmt.timeZone=cal.timeZone;fmt.dateFormat="yyyy-MM-dd"
let iso=ISO8601DateFormatter();iso.timeZone=cal.timeZone;iso.formatOptions=[.withInternetDateTime]
let first=fmt.date(from:"2023-06-01")!,last=fmt.date(from:"2026-03-31")!,base=fmt.date(from:"2024-01-05")!
func day(_ d:Date,_ n:Int)->Date{cal.date(byAdding:.day,value:n,to:d)!}
func generate(_ seed:Int)->[String:Any]{
 var rng=Seeded(state:UInt64(seed) &* 0x2545F4914F6CDD1D)
 let home=homes[Int.random(in:0..<homes.count,using:&rng)],farAway=destinations.filter{dist($0,home)>400000}
 let tripCount=Int.random(in:0...6,using:&rng),months=Array(Array(0..<24).shuffled(using:&rng).prefix(tripCount)).sorted()
 var plans:[(start:Date,days:Int,destination:C,perDay:Int)]=[]
 for month in months {
  let start=day(base,month*30+Int.random(in:0..<10,using:&rng));let near=Bool.random(using:&rng)&&Bool.random(using:&rng)
  let destination=near ? offset(home,km:Double.random(in:80...250,using:&rng),bearing:Double.random(in:0..<360,using:&rng)):farAway[Int.random(in:0..<farAway.count,using:&rng)]
  plans.append((start,Int.random(in:2...9,using:&rng),destination,Int.random(in:3...25,using:&rng)))
  if Bool.random(using:&rng),let p=plans.last{let other=farAway.filter{dist($0,p.destination)>400000};if let d=other.randomElement(using:&rng){plans.append((day(p.start,p.days+2),Int.random(in:2...6,using:&rng),d,Int.random(in:5...25,using:&rng)))}}
 }
 let hpd=Int.random(in:1...3,using:&rng),nth=Int.random(in:1...4,using:&rng)
 var assets:[[String:Any]]=[],episodes:[[String:Any]]=[],albums:[[String:Any]]=[],homeIDs:[String]=[],tripLists:[[String]]=[]
 func photo(_ d:Date,_ mins:Int,_ c:C?,_ screen:Bool=false)->String {let id="s-a\(assets.count)";let ts=cal.date(byAdding:.minute,value:mins,to:d)!;let location:Any=c.map{loc(jitter($0,seed:assets.count+1)) as Any} ?? NSNull();assets.append(["id":id,"kind":"photo","subtypes":screen ? ["screenshot"]:[],"captured_at":iso.string(from:ts),"offset_minutes":0,"location":location,"ignored":false,"excluded":false]);return id}
 var d=first;var index=0
 while d<=last{if index%nth==0 && !plans.contains(where:{d >= $0.start && d<=day($0.start,$0.days-1)}) {for j in 0..<hpd {homeIDs.append(photo(d,1080+j*37,home))}};d=day(d,1);index+=1}
 for (i,p) in plans.enumerated(){var ids:[String]=[];for j in 0..<p.days{for k in 0..<p.perDay{ids.append(photo(day(p.start,j),540+k*37,p.destination))}};tripLists.append(ids);episodes.append(["id":"s-e\(i)","start":fmt.string(from:p.start),"end":fmt.string(from:day(p.start,p.days-1)),"destination":loc(p.destination),"members":ids.sorted(),"purpose":"vacation","answer":"none"])}
 for _ in 0..<Int.random(in:0...30,using:&rng){_=photo(day(first,Int.random(in:0..<1000,using:&rng)),0,nil)}
 for _ in 0..<Int.random(in:0...20,using:&rng){_=photo(day(first,Int.random(in:0..<1000,using:&rng)),0,nil,true)}
 for i in 0..<Int.random(in:0...4,using:&rng){let source=tripLists.isEmpty || Bool.random(using:&rng) ? assets.map{$0["id"] as! String}:tripLists[Int.random(in:0..<tripLists.count,using:&rng)];let members=Set(source.shuffled(using:&rng).prefix(Int.random(in:1...max(1,source.count/2),using:&rng)));albums.append(["id":"s-u\(i)","owner":"user","members":members.sorted()])}
 let h=loc(home)
 return ["schema":"a137-library/1","data_class":"synthetic","calendar":"gregorian","provenance":["seed":String(seed),"profile":"random-library"],"settings":["scope_year":NSNull(),"trips":true,"cities":true,"months":false,"home_album":false,"main_areas":["cities","trips"]],"assets":assets,"albums":albums,"truth":["home_assets":homeIDs.sorted(),"home_cities":[h["city"]!],"home_country":h["country"]!,"confirmed_home_assets":[],"episodes":episodes]]
}
for arg in CommandLine.arguments.dropFirst(){let seed=Int(arg)!;let d=generate(seed);let data=try JSONSerialization.data(withJSONObject:d,options:[.sortedKeys,.withoutEscapingSlashes]);FileHandle.standardOutput.write(data);FileHandle.standardOutput.write(Data([10]))}
