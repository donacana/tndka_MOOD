from __future__ import annotations

import hashlib
from typing import Any

from app.services.catalog import load_music, load_works
from app.services.image_features import ExtractedFeatures


class MockCurator:
    def analyze(self, features: ExtractedFeatures, filename: str) -> dict[str, Any]:
        candidates = []
        feature_tags = set(features.objects + features.moods + [features.spatiality])

        for work in load_works():
            tags = set(work["tags"])
            overlap = len(feature_tags & tags)
            mood_hits = sum(1 for mood in features.moods if mood in tags)
            score = overlap * 4 + mood_hits * 2
            score += int(hashlib.sha256(f"{filename}:{work['title']}".encode()).hexdigest()[:2], 16) / 255
            candidates.append((score, work))

        _, work = max(candidates, key=lambda item: item[0])
        selected_music = self._select_music(features)
        curated_line = self._build_line(features, filename)

        reason = (
            f"{', '.join(features.moods[:2])}의 분위기와 "
            f"{', '.join(features.objects[:2])} 이미지가 작품의 핵심 테마인 "
            f"{', '.join(work['themes'][:2])}와 잘 겹칩니다."
        )

        return {
            "mode": "mock",
            "keywords": features.keywords,
            "objects": features.objects,
            "moods": features.moods,
            "metrics": {
                "brightness": features.brightness,
                "saturation": features.saturation,
                "warmth": features.warmth,
                "spatiality": features.spatiality,
            },
            "work": {
                "title": work["title"],
                "category": work["category"],
                "reason": reason,
                "source_note": (
                    "저작권 보호를 위해 실제 원문 인용은 제공하지 않습니다. "
                    "대신 작품의 공개된 주제와 분위기를 독자적인 문장으로 요약합니다."
                ),
            },
            "curated_line": curated_line,
            "music": selected_music,
        }

    @staticmethod
    def _build_line(features: ExtractedFeatures, filename: str) -> str:
        subject = features.objects[0] if features.objects else "작은 풍경"
        mood = features.moods[0] if features.moods else "고요함"
        endings = [
            "그 순간만큼은 시간이 어디에도 도착하지 않았다.",
            "말보다 늦게 도착한 빛이 조용히 자리를 지켰다.",
            "아무 일도 없었지만, 그래서 오래 기억될 것 같았다.",
            "낯선 하루의 가장자리에서 마음이 잠시 멈춰 섰다.",
        ]
        index = int(hashlib.sha256(filename.encode()).hexdigest()[:2], 16) % len(endings)
        return f"{mood} 속의 {subject}. {endings[index]}"

    @staticmethod
    def _select_music(features: ExtractedFeatures) -> list[dict[str, str]]:
        music = load_music()
        feature_tags = set(features.moods + features.objects)
        ranked = []
        for track in music:
            score = len(feature_tags & set(track["tags"]))
            ranked.append((score, track))
        ranked.sort(key=lambda item: item[0], reverse=True)

        selected = []
        for _, track in ranked[:3]:
            selected.append(
                {
                    "title": track["title"],
                    "artist": track["artist"],
                    "reason": track["reason"],
                    "search_query": f"{track['title']} {track['artist']}",
                }
            )
        return selected
