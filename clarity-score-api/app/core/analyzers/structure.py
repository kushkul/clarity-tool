from typing import List, Tuple
from app.models.schemas import Issue

class StructureAnalyzer:
    def analyze(self, text: str) -> Tuple[float, List[Issue]]:
        """
        Analyze structural quality
        Returns: (score 0-100, list of issues)
        """
        issues = []
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        if not sentences:
            return (0, [Issue(
                type="empty_text",
                severity="high",
                message="Text is empty or has no sentences.",
                suggestion="Add content to analyze."
            )])
        
        # 1. Topic sentence (40 points)
        topic_score = self._check_topic_sentence(sentences, issues)
        
        # 2. Logical flow (40 points)
        flow_score = self._check_logical_flow(text, sentences, issues)
        
        # 3. Conclusion present (20 points)
        conclusion_score = self._check_conclusion(sentences, issues)
        
        total_score = topic_score + flow_score + conclusion_score
        return (total_score, issues)
    
    def _check_topic_sentence(self, sentences: List[str], issues: List[Issue]) -> float:
        """Check if first sentence states the main point"""
        first_sentence = sentences[0].lower()
        
        # Good topic sentences often contain these patterns
        good_patterns = [
            "we need", "i'm writing to", "the purpose", "this is to",
            "we should", "i recommend", "the goal", "we're planning"
        ]
        
        if any(pattern in first_sentence for pattern in good_patterns):
            return 40
        
        # Check if it's a question (also acceptable)
        if first_sentence.endswith('?'):
            return 35
        
        issues.append(Issue(
            type="weak_topic_sentence",
            severity="medium",
            message="First sentence doesn't clearly state the main point.",
            suggestion="Start with: 'We need to decide...' or 'I'm writing to request...'"
        ))
        return 20
    
    def _check_logical_flow(self, text: str, sentences: List[str], issues: List[Issue]) -> float:
        """Check for logical connectors between ideas"""
        transition_words = [
            "however", "therefore", "additionally", "furthermore", "meanwhile",
            "consequently", "as a result", "for example", "specifically",
            "first", "second", "finally", "in conclusion"
        ]
        
        text_lower = text.lower()
        transition_count = sum(1 for word in transition_words if word in text_lower)
        
        # Expect at least one transition per 3 sentences
        expected_transitions = len(sentences) // 3
        
        if transition_count >= expected_transitions:
            return 40
        
        if transition_count > 0:
            return 25
        
        issues.append(Issue(
            type="poor_flow",
            severity="low",
            message="Ideas not connected with transition words.",
            suggestion="Use 'However', 'Therefore', 'Additionally' to connect ideas."
        ))
        return 15
    
    def _check_conclusion(self, sentences: List[str], issues: List[Issue]) -> float:
        """Check if there's a concluding statement or next step"""
        if len(sentences) < 2:
            return 20  # Too short to need conclusion
        
        last_sentence = sentences[-1].lower()
        
        conclusion_patterns = [
            "next step", "please", "let me know", "i'll", "we'll",
            "looking forward", "thank", "?", "confirm", "approve"
        ]
        
        if any(pattern in last_sentence for pattern in conclusion_patterns):
            return 20
        
        issues.append(Issue(
            type="no_conclusion",
            severity="low",
            message="No clear conclusion or next step.",
            suggestion="End with action: 'Please confirm by Friday' or 'Next steps are...'"
        ))
        return 10