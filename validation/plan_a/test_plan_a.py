"""Offline validation; never contacts a provider or connected hardware."""
import re
import subprocess
import sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]
FW = ROOT / "firmware/esp32cam_calcvision"
S3 = ROOT / "firmware/esp32s3_calcvision"
sys.path.insert(0, str(ROOT / "host"))

@pytest.mark.parametrize("name", ["formatter.cpp", "formatter.h", "charset.h", "llm.cpp", "llm.h", "prompt.h", "ca_roots.h", "secrets.h.example"])
def test_common_sources_are_identical(name):
    assert (FW/name).read_bytes() == (S3/name).read_bytes()

def test_actual_classic_camera_map_and_link_conflicts():
    pins = {k:int(v) for k,v in re.findall(r"#define\s+(\w+)\s+(-?\d+)", (FW/"board_pins.h").read_text())}
    camera = dict(PWDN_GPIO_NUM=32, RESET_GPIO_NUM=-1, XCLK_GPIO_NUM=0,
        SIOD_GPIO_NUM=26, SIOC_GPIO_NUM=27, Y9_GPIO_NUM=35, Y8_GPIO_NUM=34,
        Y7_GPIO_NUM=39, Y6_GPIO_NUM=36, Y5_GPIO_NUM=21, Y4_GPIO_NUM=19,
        Y3_GPIO_NUM=18, Y2_GPIO_NUM=5, VSYNC_GPIO_NUM=25, HREF_GPIO_NUM=23, PCLK_GPIO_NUM=22)
    assert all(pins[k] == v for k,v in camera.items())
    link = {pins["LINK_TIP_PIN"], pins["LINK_RING_PIN"]}
    assert link == {13,14}
    assert not link.intersection(set(camera.values()) | {6,7,8,9,10,11,16,17,0,2,5,12,15,1,3})
    ino=(FW/"esp32cam_calcvision.ino").read_text()
    assert "#include <SD" not in ino and "SD_MMC.begin" not in ino

def test_application_protocol_matches_standard_ti84():
    from calcvision import protocol as P, sim
    ino=(FW/"esp32cam_calcvision.ino").read_text()
    for k,v in dict(CMD_SNAP=P.SNAP,CMD_PAGE=P.PAGE_REQ,CMD_PLOT=P.PLOT_REQ,CMD_BYE=P.BYE,
                    R_BUSY=P.BUSY,R_PAGE=P.PAGE,R_ERROR=P.ERROR,R_PLOT=P.PLOT,R_IDLE=P.IDLE).items():
        assert f"{k} = {v}" in ino
    assert sim.MODELS["ti84plus"]["width"] == 22
    assert "LOWERCASE = false" in ino

def test_native_actual_firmware_pipeline(tmp_path):
    exe=tmp_path/"pipeline"
    subprocess.run(["c++", "-std=c++17", "-I"+str(ROOT/"validation/plan_a/stubs"),
        str(ROOT/"validation/plan_a/native_pipeline.cpp"),str(FW/"formatter.cpp"),"-o",str(exe)], check=True)
    r=subprocess.run([str(exe)],check=True,capture_output=True,text=True,timeout=10)
    assert "12 pages" in r.stdout and "PASS actual sketch" in r.stdout

def test_provider_security_and_image_contract():
    llm=(FW/"llm.cpp").read_text()
    for token in ["mbedtls_base64_encode", "image/jpeg", "inline_data", "image_url", "source",
                  "tls.setCACert(CA_ROOTS_PEM)", "http.POST", "ERROR JSON", "ERROR EMPTY ANSWER",
                  "http.setTimeout(90000)", "MALLOC_CAP_SPIRAM"]:
        assert token in llm
    assert "setInsecure" not in llm

def test_exact_build_target_and_no_flash():
    script=(ROOT/"validation/plan_a/build.sh").read_text()
    assert "esp32:esp32:esp32cam:" in script and "arduino-cli upload" not in script
    assert "esp32s3_calcvision" not in script


def test_image_model_request_to_standard_ti84_pages(monkeypatch):
    import base64
    from calcvision import vision, sim
    jpeg=b"\xff\xd8synthetic-not-a-real-capture\xff\xd9"
    seen=[]
    monkeypatch.setenv("GEMINI_API_KEY", "mock-not-a-credential")
    response="\n".join(f"{i}) STEP NUMBER {i}: SOLVE THE NEXT EQUATION" for i in range(30))+"\nANS: X=2"
    def post(url, body, headers, timeout):
        image=body["contents"][0]["parts"][0]["inline_data"]
        assert image["mime_type"]=="image/jpeg"
        assert base64.b64decode(image["data"])==jpeg
        assert "?key=" not in url and headers["x-goog-api-key"]=="mock-not-a-credential"
        seen.append(body)
        return {"candidates":[{"content":{"parts":[{"text":response}]},"finishReason":"STOP"}]}
    def solve(image):
        text=vision.solve_gemini(image,post=post)
        return vision.Result(text,"mock","mock",0,len(image))
    frames=[]
    esp,calc,wire=sim.build(lambda:jpeg,solve,model="ti84plus",out=frames.append,threaded=False,poll_s=0)
    calc.run(iter(["ENTER","RIGHT","RIGHT","LEFT","CLEAR"]))
    assert len(seen)==1 and len(esp.job.pages)>2
    assert "3/" in "\n".join(frames)
    assert all(len(line)<=22 for page in esp.job.pages for line in page)
    assert wire.bytes_moved>0 and calc.stats["retries"]==0
