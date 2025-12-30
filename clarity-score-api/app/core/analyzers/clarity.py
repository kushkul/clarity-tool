import spacy
from textstat import flesch_reading_ease, flesch_kincaid_grade
from typing import List, Tuple
from app.models.schemas import Issue

class ClarityAnalyzer:
    def __init__(self):
        # Load spaCy model (do this once at startup)
        self.nlp = spacy.load("en_core_web_sm")
        
        # Corporate jargon to flag
        self.jargon_words = {
            "synergy", "leverage", "paradigm", "ecosystem", "bandwidth",
            "circle back", "touch base", "deep dive", "move the needle",
            "low-hanging fruit", "boil the ocean", "drinking the kool-aid"
        }
    
    def analyze(self, text: str) -> Tuple[float, List[Issue]]:
        """
        Analyze text clarity
        Returns: (score 0-100, list of issues)
        """
        doc = self.nlp(text)
        issues = []
        
        # 1. Readability score (40 points)
        flesch_score = flesch_reading_ease(text)
        readability_score = min(40, (flesch_score / 100) * 40)
        
        if flesch_score < 50:
            issues.append(Issue(
                type="low_readability",
                severity="high",
                message=f"Text is difficult to read (Flesch score: {flesch_score:.1f}). Aim for 60+.",
                suggestion="Use shorter sentences and simpler words."
            ))
        
        # 2. Sentence complexity (30 points)
        sentences = list(doc.sents)
        avg_sentence_length = sum(len(sent) for sent in sentences) / max(len(sentences), 1)
        
        complexity_score = 30
        if avg_sentence_length > 25:
            complexity_score = max(0, 30 - (avg_sentence_length - 25) * 2)
            issues.append(Issue(
                type="long_sentences",
                severity="medium",
                message=f"Average sentence length is {avg_sentence_length:.1f} words. Aim for 15-20.",
                suggestion="Break long sentences into shorter ones."
            ))
        
        # 3. Paragraph length (15 points)
        paragraphs = text.split('\n\n')
        long_paragraphs = [p for p in paragraphs if len(p.split('.')) > 5]
        
        paragraph_score = 15
        if long_paragraphs:
            paragraph_score = max(0, 15 - len(long_paragraphs) * 3)
            issues.append(Issue(
                type="long_paragraphs",
                severity="low",
                message=f"{len(long_paragraphs)} paragraph(s) are too long (>5 sentences).",
                suggestion="Keep paragraphs to 3-4 sentences."
            ))
        
        # 4. Jargon density (15 points)
        text_lower = text.lower()
        jargon_found = [word for word in self.jargon_words if word in text_lower]
        
        jargon_score = max(0, 15 - len(jargon_found) * 3)
        if jargon_found:
            issues.append(Issue(
                type="jargon",
                severity="medium",
                message=f"Corporate jargon detected: {', '.join(jargon_found[:3])}",
                suggestion="Use plain language instead of buzzwords."
            ))
        
        total_score = readability_score + complexity_score + paragraph_score + jargon_score
        return (total_score, issues)