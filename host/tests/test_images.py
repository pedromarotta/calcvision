"""Loading a photo from disk. No network."""
import io

import pytest
from PIL import Image

import simulator
import vision as vision_cli
from calcvision import vision


def test_phone_photo_is_turned_upright(tmp_path):
    exif = Image.Exif()
    exif[0x0112] = 6  # stored on its side, viewers turn it 90 degrees clockwise
    img = Image.new("RGB", (60, 80), "white")
    img.paste("black", (0, 0, 60, 20))  # top of the stored image = right side of the photo
    img.save(tmp_path / "phone.jpg", exif=exif)
    out = Image.open(io.BytesIO(vision.load_jpeg(tmp_path / "phone.jpg"))).convert("L")
    assert out.size == (80, 60)
    assert out.getpixel((75, 30)) < 50 and out.getpixel((5, 30)) > 200


@pytest.mark.parametrize("args", [["--image"], []])
@pytest.mark.parametrize("name", ["missing.png", "notes.txt"])
def test_bad_image_stops_with_one_line(tmp_path, capsys, args, name):
    (tmp_path / "notes.txt").write_text("not an image")
    main = simulator.main if args else vision_cli.main
    with pytest.raises(SystemExit, match="Cannot open the image: .*" + name):
        main([*args, str(tmp_path / name), "--mock"])
    assert capsys.readouterr().out == ""
