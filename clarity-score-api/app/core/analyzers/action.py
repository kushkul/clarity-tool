import re
from typing import List, Tuple
from app.models.schemas import Issue

class ActionAnalyzer:
    def __init__(self):
        self.action_verbs = {
            "decide", "approve", "review", "complete", "deliver", "send",
            "call", "meet", "schedule", "confirm", "update", "create"
        }
        
        # Date patterns
        self.date_patterns = [
            r'\b\d{1,2}/\d{1,2}/\d{2,4}\b',  # 12/25/2024
            r'\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\b(today|tomorrow|next week|this week|by eod|by eow)\b',
            r'\bby\s+\w+\s+\d{1,2}\b',  # by December 25
        ]
    
    def analyze(self, text: str) -> Tuple[float, List[Issue]]:
        """
        Analyze action orientation
        Returns: (score 0-100, list of issues)
        """
        issues = []
        text_lower = text.lower()
        
        # 1. Clear ask present (40 points)
        ask_score = self._check_clear_ask(text, text_lower, issues)
        
        # 2. Decision required (30 points)
        decision_score = self._check_decision_callout(text, text_lower, issues)
        
        # 3. Owner identified (20 points)
        owner_score = self._check_owner(text, issues)
        
        # 4. Deadline specified (10 points)
        deadline_score = self._check_deadline(text, text_lower, issues)
        
        total_score = ask_score + decision_score + owner_score + deadline_score
        return (total_score, issues)
    
    def _check_clear_ask(self, text: str, text_lower: str, issues: List[Issue]) -> float:
        """Check if there's a clear question or request"""
        has_question = '?' in text
        has_action_verb = any(verb in text_lower for verb in self.action_verbs)
        has_request = any(phrase in text_lower for phrase in [
            "please", "could you", "can you", "would you", "need you to"
        ])
        
        if has_question or (has_action_verb and has_request):
            return 40
        
        issues.append(Issue(
            type="no_clear_ask",
            severity="high",
            message="No clear question or request found.",
            suggestion="End with: 'Can you approve by EOD?' or 'Please confirm.'"
        ))
        return 0
    
    def _check_decision_callout(self, text: str, text_lower: str, issues: List[Issue]) -> float:
        """Check if decision is explicitly called out"""
        decision_indicators = [
            "decision needed", "please decide", "need approval", "requires approval",
            "decision:", "approve", "sign off", "green light"
        ]
        
        if any(indicator in text_lower for indicator in decision_indicators):
            return 30
        
        # Partial credit if asking a question
        if '?' in text:
            return 15
        
        issues.append(Issue(
            type="no_decision_callout",
            severity="medium",
            message="Decision requirement not explicitly stated.",
            suggestion="Add: 'Decision needed: Should we proceed?'"
        ))
        return 0
    
    def _check_owner(self, text: str, issues: List[Issue]) -> float:
        """Check if action owners are identified"""
        # Look for @mentions or names
        has_mention = '@' in text
        has_name_pattern = bool(re.search(r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b', text))
        
        if has_mention or has_name_pattern:
            return 20
        
        issues.append(Issue(
            type="no_owner",
            severity="low",
            message="No clear owner assigned to action items.",
            suggestion="Tag people: '@John to review' or 'Sarah will send update'."
        ))
        return 10  # Partial credit
    
    def _check_deadline(self, text: str, text_lower: str, issues: List[Issue]) -> float:
        """Check if deadline is specified"""
        for pattern in self.date_patterns:
            if re.search(pattern, text_lower):
                return 10
        
        issues.append(Issue(
            type="no_deadline",
            severity="medium",
            message="No deadline or timeframe specified.",
            suggestion="Add: 'by Friday' or 'before Dec 31'."
        ))
        return 0