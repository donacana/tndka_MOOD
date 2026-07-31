from __future__ import annotations

import hashlib
import io
import math
from dataclasses import dataclass

from PIL import Image, ImageStat, UnidentifiedImageError


class InvalidImageError(ValueError):
    pass


@dataclass(slots=True)
class ExtractedFeatures:
    brightness: float
    saturation: float
    warmth: float
    spatiality: str
    objects: list[str]
    moods: list[str]
    keywords: list[str]


def _round(value: float) -> float:
    return round(max(-100.0, min(100.0, value)), 1)


def _filename_objects(filename: str) -> list[str]:
    lowered = filename.lower()
    mapping = {
        "cat": "고양이",
        "고양이": "고양이",
        "coffee": "커피잔",
        "cafe": "커피잔",
        "커피": "커피잔",
        "rain": "비",
        "비": "비",
        "window": "창가",
        "창": "창가",
        "night": "밤",
        "밤": "밤",
        "street": "거리",
        "road": "거리",
        "sea": "바다",
        "ocean": "바다",
        "book": "책",
        "책": "책",
        "train": "기차",
        "station": "역",
    }
    return list(dict.fromkeys(label for token, label in mapping.items() if token in lowered))


def extract_image_features(image_bytes: bytes, filename: str) -> ExtractedFeatures:
    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            image = image.convert("RGB")
            image.thumbnail((192, 192))
            pixels = list(image.getdata())
            if not pixels:
                raise InvalidImageError("이미지에 픽셀 데이터가 없습니다.")

            stat = ImageStat.Stat(image)
            red, green, blue = stat.mean
            brightness = (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255 * 100

            hsv = image.convert("HSV")
            saturation = ImageStat.Stat(hsv).mean[1] / 255 * 100
            warmth = (red - blue) / 255 * 100

            gray = image.convert("L")
            contrast = ImageStat.Stat(gray).stddev[0]
            width, height = image.size
            aspect = width / max(height, 1)

            if aspect >= 1.5:
                spatiality = "넓고 수평적인 공간"
            elif aspect <= 0.72:
                spatiality = "세로로 깊은 공간"
            elif contrast < 24:
                spatiality = "고요하고 평면적인 공간"
            else:
                spatiality = "시선이 머무는 중간 거리"

            objects = _filename_objects(filename)
            digest = hashlib.sha256(image_bytes[:4096]).digest()
            fallback_pool = ["창가", "빈 의자", "그림자", "작은 불빛", "멀리 있는 길", "정적인 실내"]
            if not objects:
                objects = [fallback_pool[digest[0] % len(fallback_pool)]]
                if digest[1] % 3 == 0:
                    objects.append(fallback_pool[digest[2] % len(fallback_pool)])
            objects = list(dict.fromkeys(objects))[:4]

            moods: list[str] = []
            if brightness < 32:
                moods.extend(["고독", "야간의 정적"])
            elif brightness < 62:
                moods.append("차분함")
            else:
                moods.append("맑은 여백")

            if saturation < 28:
                moods.append("멜랑콜리")
            elif saturation > 65:
                moods.append("선명한 생동감")
            else:
                moods.append("나른함")

            if warmth > 12:
                moods.append("따뜻한 회상")
            elif warmth < -10:
                moods.append("서늘한 거리감")

            if contrast > 62:
                moods.append("긴장된 대비")
            moods = list(dict.fromkeys(moods))[:5]

            keywords = list(dict.fromkeys(objects + moods + [spatiality]))
            return ExtractedFeatures(
                brightness=_round(brightness),
                saturation=_round(saturation),
                warmth=_round(warmth),
                spatiality=spatiality,
                objects=objects,
                moods=moods,
                keywords=keywords,
            )
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError("지원되는 이미지 파일이 아닙니다.") from exc
