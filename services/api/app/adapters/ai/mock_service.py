from app.domain.ai import AIService, Answer, KnowledgePoint, KnowledgeSource, StudyMaterials


class MockAIService(AIService):
    def generate_study_materials(self, transcript: str) -> StudyMaterials:
        sentences = [item.strip() for item in transcript.split(".") if item.strip()]
        points = [
            KnowledgePoint(title=f"Point {index}", explanation=sentence + ".") for index, sentence in enumerate(sentences[:10], start=1)
        ]
        summary = "This class covers: " + " ".join(sentence + "." for sentence in sentences[:3])
        markdown = "# Class notes\n\n## Summary\n\n" + summary + "\n\n## Knowledge points\n"
        markdown += "".join(f"\n- **{point.title}**: {point.explanation}" for point in points)
        return StudyMaterials(summary=summary, knowledge_points=points, markdown=markdown)

    def answer_question(self, question: str, sources: list[KnowledgeSource]) -> Answer:
        if not sources:
            return Answer(answer="I could not find supporting course material.", sources=[])
        source = sources[0]
        return Answer(
            answer=f"Based on {source.document_title}: {source.content}",
            sources=sources,
        )
