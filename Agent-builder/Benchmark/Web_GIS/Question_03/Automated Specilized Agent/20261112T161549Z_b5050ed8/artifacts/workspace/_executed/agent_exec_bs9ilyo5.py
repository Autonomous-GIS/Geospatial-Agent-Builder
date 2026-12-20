import pathlib,os
A=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'brooklyn-webgis'
s=(A/'index.html').read_text()
js=s.split('<script>',1)[1].split('</script>',1)[0]
# Basic delimiter balance outside quoted strings/comments via a small scanner to catch accidental truncation.
stack=[]; quote=None; esc=False; line=False; block=False; pairs={')':'(',']':'[','}':'{'}; i=0
while i<len(js):
 c=js[i];n=js[i+1] if i+1<len(js) else ''
 if line:
  if c=='\n':line=False
  i+=1;continue
 if block:
  if c=='*' and n=='/':block=False;i+=2;continue
  i+=1;continue
 if quote:
  if esc:esc=False
  elif c=='\\':esc=True
  elif c==quote:quote=None
  i+=1;continue
 if c=='/' and n=='/':line=True;i+=2;continue
 if c=='/' and n=='*':block=True;i+=2;continue
 if c in ('"',"'",'`'):quote=c;i+=1;continue
 if c in '([{':stack.append((c,i))
 elif c in ')]}':
  if not stack or stack[-1][0]!=pairs[c]:raise ValueError(f'mismatch at {i}: {c}, stack {stack[-1:]})')
  stack.pop()
 i+=1
print('JS strings/comments closed',quote is None and not block,'delimiter stack remaining',len(stack),'length',len(js))
if stack:print(stack[-5:])
