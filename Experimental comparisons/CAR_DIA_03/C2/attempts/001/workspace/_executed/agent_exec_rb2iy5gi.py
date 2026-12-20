import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read(); start=s.index('# Full-county overview plus a true-coordinate zoom'); end=s.index('# Hard checks on counts and group conservation.')
new=r'''# Full-county overview and a separate zoom panel. All facility marks retain
# their original coordinates; labels in the zoom point to group centroids only.
fig=plt.figure(figsize=(12,8.3),facecolor="white")
ax=fig.add_axes([.045,.11,.63,.78])
ax.set_facecolor("#f7f8f8")
xb,yb=county_m.exterior.xy
ax.fill(xb,yb,color="#eef2f3",zorder=0); ax.plot(xb,yb,color="#74858c",lw=1.05,zorder=1)
for ring in county_m.interiors:
    rx,ry=ring.xy; ax.fill(rx,ry,color="white",zorder=0); ax.plot(rx,ry,color="#74858c",lw=.7,zorder=1)
mask=np.array([not bool(g) for g in near_ids])
ax.scatter(px[mask],py[mask],s=19,marker="o",c="#16728a",edgecolors="white",linewidths=.4,zorder=3)
for gid,comp in members.items():
    ax.scatter(px[comp],py[comp],s=29,marker="o",c="#d95f36",edgecolors="white",linewidths=.45,zorder=4)
xmin,ymin,xmax,ymax=county_m.bounds
ax.set_xlim(xmin-2500,xmax+2500); ax.set_ylim(ymin-1800,ymax+1800); ax.set_aspect("equal"); ax.set_axis_off()
# Scale bar in fit-for-purpose projected metres.
bar=10000.; sx=xmin+.06*(xmax-xmin); sy=ymin+.06*(ymax-ymin)
ax.plot([sx,sx+bar],[sy,sy],color="#263238",lw=2,zorder=6)
ax.plot([sx,sx],[sy-350,sy+350],color="#263238",lw=1,zorder=6); ax.plot([sx+bar,sx+bar],[sy-350,sy+350],color="#263238",lw=1,zorder=6)
ax.text(sx+bar/2,sy+700,"10 km",ha="center",va="bottom",fontsize=7.5,color="#263238")
# Nearby group members are highlighted, but no centroid is rendered as a facility.
fig.suptitle("OPEN hospitals recorded in Harris County, Texas",x=.055,y=.965,ha="left",fontsize=17,fontweight="bold",color="#20333a")
fig.text(.057,.921,f"{len(opened)} facility records · source coordinates retained · {len(multi)} nearby groups (linked within {NEAR_M:.0f} m)",fontsize=9.5,color="#4c6067")

# Sidebar zoom of the dense south-central cluster; annotation IDs link to table/CSV.
zoom=fig.add_axes([.705,.56,.27,.27])
zoom.set_facecolor("#f7f8f8")
zoom.fill(xb,yb,color="#f0f2f2",zorder=0); zoom.plot(xb,yb,color="#c2cdd1",lw=.45,zorder=1)
central=[g for g in members if g in ("G04","G05","G06","G07")]
if central:
    zx=float(np.mean([center_x[g] for g in central])); zy=float(np.mean([center_y[g] for g in central]))
else:
    zx=float(np.mean(px)); zy=float(np.mean(py))
zoom.set_xlim(zx-1900,zx+1900); zoom.set_ylim(zy-1300,zy+1300); zoom.set_aspect("equal")
zoom.scatter(px[mask],py[mask],s=11,c="#16728a",edgecolors="white",linewidths=.3,zorder=3)
for gid,comp in members.items(): zoom.scatter(px[comp],py[comp],s=19,c="#d95f36",edgecolors="white",linewidths=.35,zorder=4)
label_offsets={"G04":(15,17),"G05":(20,-16),"G06":(-22,-18),"G07":(-22,19)}
for gid in central:
    dx,dy=label_offsets[gid]
    zoom.annotate(gid,(center_x[gid],center_y[gid]),xytext=(dx,dy),textcoords="offset points",fontsize=6.3,
                  color="#71351f",ha="center",va="center",bbox=dict(boxstyle="round,pad=.15",fc="white",ec="#d95f36",lw=.5),
                  arrowprops=dict(arrowstyle="-",color="#d95f36",lw=.55),zorder=6)
zoom.set_title("Central Houston zoom · group IDs",fontsize=8,color="#20333a",pad=4)
zoom.set_xticks([]); zoom.set_yticks([])
for spine in zoom.spines.values(): spine.set_color("#7a8c92"); spine.set_linewidth(.7)

# Group directory maps the IDs to original hospital IDs; no facility names are
# inferred because the source name field is generic for these Texas rows.
side=fig.add_axes([.705,.205,.27,.30]); side.axis("off")
side.text(0,1.0,"NEARBY GROUP DIRECTORY",transform=side.transAxes,ha="left",va="top",fontsize=9,fontweight="bold",color="#20333a")
side.text(0,.91,"IDs link to map_data.csv · source hospital_id values",transform=side.transAxes,ha="left",va="top",fontsize=6.4,color="#586a70")
header_y=.80
side.text(.00,header_y,"Group",transform=side.transAxes,fontsize=6.7,fontweight="bold",color="#586a70")
side.text(.23,header_y,"n",transform=side.transAxes,fontsize=6.7,fontweight="bold",color="#586a70")
side.text(.38,header_y,"Source hospital_id records",transform=side.transAxes,fontsize=6.7,fontweight="bold",color="#586a70")
for j,(gid,comp) in enumerate(members.items()):
    yy=header_y-.105*(j+1)
    ids=", ".join(str(int(opened.iloc[i].hospital_id)) for i in comp)
    side.text(.00,yy,gid,transform=side.transAxes,fontsize=6.7,color="#b34a28",fontweight="bold",va="center")
    side.text(.23,yy,str(len(comp)),transform=side.transAxes,fontsize=6.7,color="#293a40",va="center")
    side.text(.38,yy,ids,transform=side.transAxes,fontsize=6.0,color="#293a40",va="center")
    side.plot([0,.98],[yy-.045,yy-.045],transform=side.transAxes,color="#e1e6e8",lw=.4,clip_on=False)

legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor="#16728a",markeredgecolor="white",markersize=5.5,label="No other record within 250 m"),
        Line2D([0],[0],marker='o',color='none',markerfacecolor="#d95f36",markeredgecolor="white",markersize=6.5,label="Member of a nearby group")]
fig.legend(handles=legend,loc="lower left",bbox_to_anchor=(.705,.105),frameon=False,fontsize=7.0,ncol=1,labelspacing=.65)
fig.text(.055,.035,"Groups are connected components of pairwise distances <=250 m in EPSG:26915; proximity is descriptive, not evidence of a shared address. All 80 OPEN records have distinct coordinates.",fontsize=7.4,color="#465a61")
fig.savefig(OUT/"map.png",dpi=240,bbox_inches="tight",facecolor="white")
plt.close(fig)

'''
s=s[:start]+new+s[end:]; open(p,'w').write(s); print('rewrote plotting code')