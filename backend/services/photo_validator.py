from pathlib import Path
from fastapi import UploadFile
from PIL import Image
import io

MIN_WIDTH = 413
MIN_HEIGHT = 626
MAX_FILE_SIZE = 200 * 1024
WHITE_THRESHOLD = 200


class PhotoValidationError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


def validate_photo(file: UploadFile) -> bytes:
    contents = file.file.read()

    if len(contents) > MAX_FILE_SIZE:
        raise PhotoValidationError(f"文件过大: {len(contents)} 字节，上限 {MAX_FILE_SIZE} 字节")

    try:
        img = Image.open(io.BytesIO(contents))
    except Exception:
        raise PhotoValidationError("无法解析图片文件")

    width, height = img.size
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        raise PhotoValidationError(
            f"分辨率不达标: {width}x{height}，须 ≥ {MIN_WIDTH}x{MIN_HEIGHT}"
        )

    _check_background(img)

    file.file.seek(0)
    return contents


def _check_background(img: Image.Image):
    if img.mode != "RGB":
        img = img.convert("RGB")

    w, h = img.size
    sample_pixels = [
        (0, 0),
        (w - 1, 0),
        (0, h - 1),
        (w - 1, h - 1),
        (w // 2, 0),
        (0, h // 2),
        (w - 1, h // 2),
        (w // 2, h - 1),
    ]

    white_count = 0
    for x, y in sample_pixels:
        r, g, b = img.getpixel((x, y))
        if r >= WHITE_THRESHOLD and g >= WHITE_THRESHOLD and b >= WHITE_THRESHOLD:
            white_count += 1

    if white_count < len(sample_pixels) // 2:
        raise PhotoValidationError("背景色不合规：需近似白色背景（RGB 各通道 ≥ 200）")
