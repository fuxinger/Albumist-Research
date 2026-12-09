import sys,hashlib,json,re
from pathlib import Path
root=Path(sys.argv[1]);pin=json.load(open(sys.argv[2]))['archive_files'];p=root/'Sources/AlbumistCore';rel='Proposals/PreviewPicker.swift';src=(p/rel).read_bytes();h=hashlib.sha256(src).hexdigest();assert h==pin[root.name+'/Sources/AlbumistCore/'+rel];text=src.decode()
def body(name):
 match=re.search(r'^    (?:public )?static func '+name+r'\(',text,re.M);assert match,name
 start=match.start();end=text.index('{',start);depth=0
 for i in range(end,len(text)):
  if text[i]=='{':depth+=1
  elif text[i]=='}':
   depth-=1
   if not depth:return text[start:i+1]
 raise ValueError(name)
# exact function declarations/bodies. Rank classifier not compiled or simulated.
rank_start=text.index('public enum PreviewRank:');rank_end=text.index('    /// From what the analysis stored:',rank_start)
rank=text[rank_start:rank_end]+re.search(r'^    static let shown:.*$',text,re.M).group()+'\n}\n'
frag='import Foundation\n'+rank+'\npublic enum PreviewPicker {\n'+re.search(r'^    public static let momentGap:.*$',text,re.M).group()+'\n'+'\n\n'.join(body(n) for n in ['chronological','pick','spread'])+'\n}\n'
# chronological has `some Collection<AssetID>` and exactly one body; all functions exact slices.
Path('PreviewFragment.swift').write_text(frag);ids=(p/'Domain/Identifiers.swift').read_bytes();ih=hashlib.sha256(ids).hexdigest();assert ih==pin[root.name+'/Sources/AlbumistCore/Domain/Identifiers.swift'];Path('source_hashes.json').write_text(json.dumps({'original_previewpicker':h,'original_identifiers':ih,'extracted_fragment':hashlib.sha256(frag.encode()).hexdigest(),'extraction':'exact chronological/pick/spread declarations and bodies, momentGap constant, rank cases/comparison and shown order; wrapper enum; classifier omitted'},indent=2)+'\n')
