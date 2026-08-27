import sys
import types

from app.adapters.translation.llm import LocalOfflineTranslator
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


def test_local_translator_loads_once_and_returns_neural_translation(monkeypatch, tmp_path) -> None:
    class FakeTokenizer:
        instances = 0

        def __init__(self):
            self.__class__.instances += 1

        def LoadFromSerializedProto(self, payload):
            assert payload == b"tokenizer"

        def encode(self, text, out_type):
            assert out_type is str
            return ["▁Hello", "▁everyone"]

        def decode_pieces(self, tokens):
            assert tokens == ["▁大家", "好"]
            return "▁大家好"

    class FakeEngine:
        instances = 0

        def __init__(self, model_path, **kwargs):
            self.__class__.instances += 1
            assert model_path == str(tmp_path / "model")
            assert kwargs == {"device": "cpu", "compute_type": "int8"}

        def translate_batch(self, batches, **kwargs):
            assert batches == [["▁Hello", "▁everyone"]]
            assert kwargs == {"beam_size": 4, "replace_unknowns": True}
            return [types.SimpleNamespace(hypotheses=[["▁大家", "好"]])]

    (tmp_path / "model").mkdir()
    (tmp_path / "sentencepiece.model").write_bytes(b"tokenizer")
    monkeypatch.setitem(sys.modules, "sentencepiece", types.SimpleNamespace(SentencePieceProcessor=FakeTokenizer))
    monkeypatch.setitem(sys.modules, "ctranslate2", types.SimpleNamespace(Translator=FakeEngine))
    translator = LocalOfflineTranslator(tmp_path)

    assert translator.translate("Hello everyone", "en", "zh") == "大家好"
    assert translator.translate("Hello everyone", "en", "zh") == "大家好"
    assert FakeTokenizer.instances == 1
    assert FakeEngine.instances == 1
