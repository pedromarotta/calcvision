# SPDX-License-Identifier: GPL-3.0-only
"""Independent token oracle: actual tivars TIString against firmware C++ bytes."""
from pathlib import Path
import subprocess
from tivars import TIString,TIProgram
from tivars.models import TI_84P
p=Path(__file__).resolve().parent
cli=p/'build/protocol_cli'
text='SOLVE X^2+2*X-3=0'
s=TIString();s.load_string(text,model=TI_84P)
raw=bytes(s.data);payload=len(raw).to_bytes(2,'little')+raw
assert subprocess.check_output([cli,'decode',payload.hex()],text=True).splitlines()[0]==text
long='X=1 OR X=-3. '*24
pages=subprocess.check_output([cli,'answer',long],text=True).splitlines()
recovered=''
for page in pages:
    data=bytes.fromhex(page)
    s=TIString();s.data=data[2:];recovered+=s.string().strip('"')
assert recovered==long
program=TIProgram.open(str(p/'AITEXT.8xp'))
assert 'Input "QUESTION:",Str0' in program.string()
assert 'Send(Str0)' in program.string()
assert 'Get(Str1)' in program.string()
print('Independent TIString oracle PASS:',len(pages),'pages; actual AITEXT tokenized input/send/get path PASS')
