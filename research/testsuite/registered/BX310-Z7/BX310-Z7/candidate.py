import sys,pathlib
s=pathlib.Path(sys.argv[1]).read_text();old='let otherSiblingItems = counts.reduce(0) { $0 + ($1.key == proposal.id ? 0 : $1.value) }';new='let otherSiblingItems = counts.values.reduce(0, +) - shared';assert s.count(old)==1;s=s.replace(old,new);pathlib.Path(sys.argv[2]).write_text(s)
