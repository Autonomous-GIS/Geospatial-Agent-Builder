# Area conversion / selected classes derived from above counts
counts={11:220346,12:14883,21:482302,22:481399,23:479464,24:151627,31:87423,41:105769,42:3246886,43:412276,52:253915,71:114224,81:162124,82:3868,90:102370,95:39183}
tot=sum(counts.values()); sq=2589988.110336
for k,v in counts.items(): print(k,v,v*.0009,v*900/sq,100*v/tot)
print('total',tot,tot*.0009,tot*900/sq)
print('water11',counts[11]*900/sq,'excluding',tot*900/sq-counts[11]*900/sq)
print('census km2',2115.566*sq/1e6,'diff',tot*900/sq-2115.566,'pct', (tot*900/sq/2115.566-1)*100)
