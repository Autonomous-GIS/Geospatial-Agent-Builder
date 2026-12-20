# concise check nearest service region and distances
print('nearest state counts',h.iloc[gidx].state.value_counts().to_dict(),'nearest counties',h.iloc[gidx].county.value_counts().head(12).to_dict())
print('point max distance nearest hospital',gdist.max(),'projected range',pd_km.min(),pd_km.max())
print('median signed meters',np.median(signed)*1000,'mean abs m',absdiff.mean()*1000,'max GEOID',t.GEOID.iloc[np.argmax(absdiff)],'min GEOID',t.GEOID.iloc[np.argmin(absdiff)])