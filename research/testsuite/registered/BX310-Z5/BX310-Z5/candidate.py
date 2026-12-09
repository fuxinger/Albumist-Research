import sys,pathlib
src=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);s=src.read_text()
a='''            let family = proposal.kind.familyKey
            var counts = siblingCounts[family, default: [:]]'''
b='''            let family = proposal.kind.familyKey
            var ownSiblings = siblingOf[family] ?? [:]
            for a in proposal.assetIDs { ownSiblings[a] = proposal.id }
            let cacheKey = proposal.id.rawValue
            var counts = siblingCounts[cacheKey, default: [:]]'''
assert s.count(a)==1;s=s.replace(a,b);assert s.count('siblings: siblingOf[family] ?? [:],')==1;s=s.replace('siblings: siblingOf[family] ?? [:],','siblings: ownSiblings,');assert s.count('siblingCounts[family] = counts')==1;s=s.replace('siblingCounts[family] = counts','siblingCounts[cacheKey] = counts');out.write_text(s)
