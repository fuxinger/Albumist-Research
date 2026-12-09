import pathlib,sys
s=pathlib.Path(sys.argv[1]).read_text()
needle='''                union.formUnion(item.selectedAssets)
                let ref: AlbumRef'''
replace='''                union.formUnion(item.selectedAssets)
                // Research-only policy counterfactual: strict current exclusions on the entire union.
                union = union.filter { !item.excluded.contains($0) && overrides.mayAdd($0, toSource: sourceID) && !overrides.isIgnored($0) && !overrides.isExcluded($0) }
                if let target {
                    guard requireEditable(target) else { continue }
                    union = union.filter { overrides.mayAdd($0, toAlbum: target) }
                } else if overrides.mustNotRecreate(sourceID) {
                    notes.append(.skippedDeletedByUser(sourceID)); continue
                }
                let ref: AlbumRef'''
assert s.count(needle)==1;s=s.replace(needle,replace);pathlib.Path(sys.argv[2]).write_text(s)
