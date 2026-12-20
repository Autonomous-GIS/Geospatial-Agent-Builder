import os
p=os.environ['AGENT_WORKSPACE']+'/analysis.py'
s=open(p).read()
s=s.replace("res[f'known_beds_{km}km']=knownbeds", "res[f'known_beds_{km}km']=np.where(has_known,knownbeds,np.nan)") if False else s
# Need ensure has_known is declared before field assignment, reorder block text
old="""        knownbeds=np.where(known,beds[None,:],0).sum(axis=1)
        res[f'known_beds_{km}km']=knownbeds
        res[f'facilities_unknown_beds_{km}km']=unknown.sum(axis=1)
        res[f'known_bed_facility_share_{km}km']=np.divide(known.sum(axis=1),within.sum(axis=1),out=np.full(len(tr),np.nan),where=within.sum(axis=1)>0)
        # NA where there is no nearby bed report: unknown is not zero.
        has_known=known.sum(axis=1)>0
        res[f'known_beds_per_1000_pop_{km}km']=np.divide(knownbeds*1000,popv,out=np.full(len(tr),np.nan),where=(popv>0)&has_known)
        acute=within & (types=='GENERAL ACUTE CARE')[None,:]
        res[f'open_general_acute_facilities_{km}km']=acute.sum(axis=1)
        res[f'known_general_acute_beds_{km}km']=np.where(acute & np.isfinite(beds)[None,:],beds[None,:],0).sum(axis=1)
        res[f'unknown_bed_general_acute_facilities_{km}km']=(acute & ~np.isfinite(beds)[None,:]).sum(axis=1)
"""
new="""        knownbeds=np.where(known,beds[None,:],0).sum(axis=1)
        has_known=known.sum(axis=1)>0
        res[f'known_beds_{km}km']=np.where(has_known,knownbeds,np.nan)
        res[f'facilities_unknown_beds_{km}km']=unknown.sum(axis=1)
        res[f'known_bed_facility_share_{km}km']=np.divide(known.sum(axis=1),within.sum(axis=1),out=np.full(len(tr),np.nan),where=within.sum(axis=1)>0)
        # NA where there is no nearby bed report: unknown is not zero.
        res[f'known_beds_per_1000_pop_{km}km']=np.divide(knownbeds*1000,popv,out=np.full(len(tr),np.nan),where=(popv>0)&has_known)
        acute=within & (types=='GENERAL ACUTE CARE')[None,:]
        res[f'open_general_acute_facilities_{km}km']=acute.sum(axis=1)
        acute_known=acute & np.isfinite(beds)[None,:]
        acute_beds=np.where(acute_known,beds[None,:],0).sum(axis=1)
        res[f'known_general_acute_beds_{km}km']=np.where(acute_known.sum(axis=1)>0,acute_beds,np.nan)
        res[f'unknown_bed_general_acute_facilities_{km}km']=(acute & ~np.isfinite(beds)[None,:]).sum(axis=1)
"""
assert old in s
open(p,'w').write(s.replace(old,new))
import subprocess
r=subprocess.run(['python',p],capture_output=True,text=True);print(r.returncode,r.stdout,r.stderr[:600])