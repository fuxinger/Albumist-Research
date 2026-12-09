from pathlib import Path
import json,hashlib,sys
root=Path(sys.argv[1]); pin=json.load(open(sys.argv[2]))['archive_files']; files=['Domain/Identifiers.swift','Domain/MediaAsset.swift','Trips/TripIdentity.swift','Trips/TripDetector.swift']; p=root/'Sources/AlbumistCore'; rows={}
for f in files:
 b=(p/f).read_bytes(); h=hashlib.sha256(b).hexdigest(); assert h==pin[root.name+'/Sources/AlbumistCore/'+f]; rows[f]=h
text=(p/files[-1]).read_text(); start=text.index('public enum TripKind:'); end=text.index('/// User corrections'); extracted='import Foundation\n\n'+text[start:end]; Path('TripTypes.swift').write_text(extracted);rows['TripTypes.swift']=hashlib.sha256(extracted.encode()).hexdigest();rows['extraction']='TripDetector.swift from public enum TripKind to before /// User corrections; imports preserved; exact declarations only';Path('source_hashes.json').write_text(json.dumps(rows,indent=2)+'\n')
