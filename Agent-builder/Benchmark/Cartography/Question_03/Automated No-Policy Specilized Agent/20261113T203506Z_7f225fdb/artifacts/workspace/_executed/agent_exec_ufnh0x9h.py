import glob,os
p=glob.glob(os.path.join(os.environ['AGENT_WORKSPACE'],'_executed','agent_exec_n58pc0x5.py'))[0]; s=open(p).read().splitlines()
for i,l in enumerate(s):
 if 'with PdfPages' in l or 'pdf.savefig' in l or 'PAGE' in l or 'PDFCollector' in l: print(i+1,repr(l))