import re
from typing import List, Tuple
from app.models.schemas import Issue

class DirectnessAnalyzer:
    def __init__(self):
        self.hedge_words = {
            "maybe", "perhaps", "possibly", "might", "could", "should",
            "somewhat", "fairly", "quite", "rather", "probably", "potentially"
        }
        
        self.qualifier_words = {
            "just", "actually", "basically", "simply", "really", "very",
            "literally", "honestly", "clearly", "obviously"
        }
        
        self.vague_terms = {
            "soon", "many", "few", "significant", "substantial", "various",
            "several", "numerous", "lots", "some", "things", "stuff"
        }
    
    def analyze(self, text: str) -> Tuple[float, List[Issue]]:
        """
        Analyze directness of communication
        Returns: (score 0-100, list of issues)
        """
        issues = []
        text_lower = text.lower()
        words = text_lower.split()
        total_words = len(words)
        
        # 1. Passive voice detection (40 points)
        passive_score = self._check_passive_voice(text, issues)
        
        # 2. Hedge words (30 points)
        hedge_count = sum(1 for word in words if word in self.hedge_words)
        hedge_ratio = hedge_count / max(total_words, 1)
        
        hedge_score = 30
        if hedge_ratio > 0.05:  # More than 5% hedge words
            hedge_score = max(0, 30 - (hedge_ratio * 100 - 5) * 3)
            hedge_found = [w for w in self.hedge_words if w in text_lower]
            issues.append(Issue(
                type="hedge_words",
                severity="high",
                message=f"Too many hedge words ({hedge_count}): {', '.join(list(hedge_found)[:5])}",
                suggestion="Be more direct. Replace 'might be able to' with 'can'."
            ))
        
        # 3. Qualifier overuse (20 points)
        qualifier_count = sum(1 for word in words if word in self.qualifier_words)
        qualifier_ratio = qualifier_count / max(total_words, 1)
        
        qualifier_score = 20
        if qualifier_ratio > 0.03:
            qualifier_score = max(0, 20 - (qualifier_ratio * 100 - 3) * 5)
            issues.append(Issue(
                type="qualifier_overuse",
                severity="medium",
                message=f"{qualifier_count} filler words like 'just', 'actually', 'basically'.",
                suggestion="Remove unnecessary qualifiers for stronger writing."
            ))
        
        # 4. Vague terms (10 points)
        vague_count = sum(1 for word in words if word in self.vague_terms)
        
        vague_score = 10
        if vague_count > 2:
            vague_score = max(0, 10 - (vague_count - 2) * 2)
            issues.append(Issue(
                type="vague_terms",
                severity="medium",
                message=f"Vague terms found: 'soon', 'many', 'significant', etc.",
                suggestion="Use specific numbers, dates, or measurements."
            ))
        
        total_score = passive_score + hedge_score + qualifier_score + vague_score
        return (total_score, issues)
    
    def _check_passive_voice(self, text: str, issues: List[Issue]) -> float:
        """Check for passive voice constructions"""
        # Simple passive voice patterns
        passive_patterns = [
            r'\b(is|are|was|were|be|been|being)\s+\w+ed\b',
            r'\b(is|are|was|were|be|been|being)\s+\w+en\b',
        ]
        
        sentences = text.split('.')
        passive_count = 0
        
        for pattern in passive_patterns:
            passive_count += len(re.findall(pattern, text, re.IGNORECASE))
        
        passive_ratio = passive_count / max(len(sentences), 1)
        
        score = 40
        if passive_ratio > 0.2:  # More than 20% passive
            score = max(0, 40 - (passive_ratio * 100 - 20) * 2)
            issues.append(Issue(
                type="passive_voice",
                severity="high",
                message=f"Passive voice detected in {int(passive_ratio * 100)}% of sentences.",
                suggestion="Use active voice: 'We decided' not 'It was decided'."
            ))
        
        return score