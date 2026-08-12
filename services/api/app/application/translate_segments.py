from app.domain.transcription import TranscriptSegment, Translator


def translate_segments(segments: list[TranscriptSegment], translator: Translator) -> list[TranscriptSegment]:
    translated: list[TranscriptSegment] = []
    for segment in segments:
        translated.append(
            TranscriptSegment(
                start_ms=segment.start_ms,
                end_ms=segment.end_ms,
                text=segment.text,
                language=segment.language,
                confidence=segment.confidence,
                translation=translator.translate(segment.text, segment.language, "zh"),
                translation_status="completed",
            )
        )
    return translated
