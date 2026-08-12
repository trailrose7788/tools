from app.application.translate_segments import translate_segments
from app.domain.transcription import TranscriptSegment


class FakeTranslator:
    def translate(self, text: str, source_language: str, target_language: str) -> str:
        assert source_language == "en"
        assert target_language == "zh"
        return f"翻译: {text}"


def test_translate_segments_preserves_order_and_timestamps() -> None:
    result = translate_segments(
        [
            TranscriptSegment(start_ms=0, end_ms=500, text="Hello."),
            TranscriptSegment(start_ms=600, end_ms=1200, text="World."),
        ],
        FakeTranslator(),
    )

    assert [segment.translation for segment in result] == ["翻译: Hello.", "翻译: World."]
