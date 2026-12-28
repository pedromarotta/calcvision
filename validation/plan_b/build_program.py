# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
from tivars import TIProgram, TIString
from tivars.models import TI_84P
import json
p=Path(__file__).resolve().parent
source=(p/"AITEXT.tib").read_text().rstrip("\n")
program=TIProgram(name="AITEXT");program.load_string(source,model=TI_84P);program.save(str(p/"AITEXT.8xp"))
assert program.string()==source
# "Pause" without its trailing space becomes P + lowercase letters and fails on the TI.
assert bytes(program.data).count(0xD8)==source.count("Pause "),"Pause was not tokenized"
question="SOLVE X^2+2*X-3=0"
s=TIString();s.load_string(question,model=TI_84P)
raw=bytes(s.data)
(p/"typed_fixture.json").write_text(json.dumps({"question":question,"payloadHex":(len(raw).to_bytes(2,"little")+raw).hex()},indent=2)+"\n")
print("AITEXT.8xp tokenizer roundtrip PASS:",len(program.data),"token bytes; typed TIString fixture generated")
