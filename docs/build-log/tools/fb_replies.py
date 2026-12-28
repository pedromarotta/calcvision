#!/usr/bin/env python3
"""Check Facebook Marketplace (Compra inbox) for seller replies about the calculators.

Prints new replies, or NO_REPLY when nothing changed. Uses the logged-in OpenClaw Chrome via cdp.mjs.
"""
import json, os, re, subprocess, sys, time

CDP = os.path.expanduser("~/Documents/github/hq/ops/tools/cdp.mjs")
STATE = os.path.expanduser("~/Documents/github/calcvision/tools/.fb_replies_state.json")
MATCH = re.compile(r"calculadora|texas|t84|ti-84", re.I)
SAFETY = "Si te vas a reunir con alguien en persona"
OURS = "Me interesa la calculadora"

JS = r"""(async()=>{
 const sleep=t=>new Promise(r=>setTimeout(r,t));
 if(!location.href.includes('/marketplace/inbox')){location.href='https://www.facebook.com/marketplace/inbox/';return 'NAV';}
 const c=[...document.querySelectorAll('[role=main] *')].find(e=>e.children.length===0&&e.innerText&&e.innerText.trim()==='Compra');
 if(c){c.click();await sleep(4000);}
 if(!/c_user=/.test(document.cookie)) return 'LOGGED_OUT';
 return document.querySelector('[role=main]')?.innerText||'';
})()"""


def cdp(*args):
    return subprocess.run(["node", CDP, *args], capture_output=True, text=True, timeout=40).stdout.strip()


def tab():
    tabs = json.loads(cdp("list") or "[]")
    for tid, url in tabs:
        if "facebook.com/marketplace/inbox" in url:
            return tid
    return cdp("open", "https://www.facebook.com/marketplace/inbox/")


def main():
    t = tab()
    time.sleep(6)
    out = cdp("eval", t, JS)
    if out == '"NAV"':
        time.sleep(7)
        out = cdp("eval", t, JS)
    text = json.loads(out) if out.startswith('"') else out
    if text == "LOGGED_OUT":
        print("Aviso: el Chrome de OpenClaw perdió la sesión de Facebook; no puedo revisar respuestas de los vendedores.")
        return
    # entries: Name \n \n · Product \n last message \n time
    entries = re.findall(r"(?:Unread\n)?([^\n]+)\n \n · ([^\n]+)\n([^\n]+)\n", text)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    new = []
    for name, product, last in entries:
        if not MATCH.search(product) or SAFETY in last or OURS in last:
            continue
        key = f"{name}|{product}"
        if state.get(key) != last:
            state[key] = last
            new.append(f"• {name} ({product[:50]}): {last[:300]}")
    json.dump(state, open(STATE, "w"), ensure_ascii=False, indent=1)
    if new:
        print("Respondieron vendedores de calculadoras en Facebook:\n" + "\n".join(new) +
              "\nAbrí Marketplace > Inbox > Compra para ver fotos y contestar.")
    else:
        print("NO_REPLY")


if __name__ == "__main__":
    main()
