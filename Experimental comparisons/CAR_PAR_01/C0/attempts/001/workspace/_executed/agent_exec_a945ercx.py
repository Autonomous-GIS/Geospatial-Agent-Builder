import os
p=os.environ['AGENT_WORKSPACE']+'/_executed/agent_exec_kviwvpxu.py'
s=open(p).read()
s=s.replace("cmap=plt.get_cmap('gist_earth')","cmap=plt.matplotlib.colors.LinearSegmentedColormap.from_list('desert_relief',[(0.00,'#514338'),(0.12,'#8d7559'),(0.28,'#b7a27b'),(0.46,'#92a07a'),(0.64,'#b5a56f'),(0.82,'#c9b38a'),(1.00,'#eee5d5')],N=256)")
s=s.replace("('SANTA RITA\\nMOUNTAINS',-110.78,31.72,0,0,'center')","('SANTA RITA\\nMOUNTAINS',-110.78,31.78,0,0,'center')")
# Rewrite comparison figure block to a two-column layout with full-width map shapes.
start=s.index("# Parameter comparison: exact same elevation stretch")
end=s.index("notes='''", start)
block="""# Parameter comparison: same extent and elevation colour stretch; side-by-side panels.
fig=plt.figure(figsize=(13.2,8.4),facecolor='#f5f2e9')
fig.text(.07,.95,'RELIEF SETTINGS  /  SIDE-BY-SIDE',fontsize=10,color='#8c5838',fontweight='bold',va='top')
fig.text(.07,.912,'Same terrain, different light',fontsize=24,color='#202a29',fontweight='bold',va='top')
fig.text(.072,.872,'Elevation colours and map extent are held constant so the effect of hillshade settings is directly comparable.',fontsize=10,color='#58615c',va='top')
axes=[fig.add_axes([.035,.405,.455,.295]),fig.add_axes([.51,.405,.455,.295])]
mapbase(axes[0],315,40,1.0,False); mapbase(axes[1],270,25,1.6,False)
fig.text(.055,.735,'A  /  BALANCED, OBLIQUE LIGHT',ha='left',va='bottom',fontsize=9.3,fontweight='bold',color='#8c5838')
fig.text(.485,.735,'315° azimuth  •  40° altitude  •  1.0× Z',ha='right',va='bottom',fontsize=8.5,color='#58615c')
fig.text(.53,.735,'B  /  LOW, STRONGER RELIEF',ha='left',va='bottom',fontsize=9.3,fontweight='bold',color='#8c5838')
fig.text(.96,.735,'270° azimuth  •  25° altitude  •  1.6× Z',ha='right',va='bottom',fontsize=8.5,color='#58615c')
cax=fig.add_axes([.18,.235,.57,.018]); cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal',ticks=[250,500,1000,1500,2000,2500]); cb.outline.set_visible(False); cb.ax.tick_params(labelsize=8,length=2,color='#66706c',labelcolor='#4b5551',pad=4)
fig.text(.77,.244,'ELEVATION (m)',fontsize=8,color='#515b57',fontweight='bold',va='center')
fig.text(.072,.14,'Same projection, extent, boundary and 200–2,800 m colour range in both panels.',fontsize=9,color='#4d5752')
fig.text(.072,.105,'A is recommended for general-purpose viewing; B emphasizes slope at the cost of deeper shadows.',fontsize=9,color='#4d5752')
fig.savefig(out+'/parameter_comparison.png',dpi=240,facecolor=fig.get_facecolor(),bbox_inches='tight',pad_inches=.15)
plt.close(fig)

"""
s=s[:start]+block+s[end:]
# Update notes palette phrasing to remove claim that suggests a standard palette while reflecting custom earth palette
s=s.replace('A continuous earth-toned elevation palette, with a shared fixed display range of 200–2,800 m across both maps. The legend is in metres.','A continuous muted desert/earth elevation palette (sand, sage, ochre, pale highlands), with a shared fixed display range of 200–2,800 m across both maps. The legend is in metres.')
open(p,'w').write(s)
exec(compile(s,p,'exec'))
