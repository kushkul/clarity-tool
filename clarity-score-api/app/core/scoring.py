from typing import List, Tuple
from app.models.schemas import ScoreBreakdown, Issue
from app.core.analyzers.clarity import ClarityAnalyzer
from app.core.analyzers.directness import DirectnessAnalyzer
from app.core.analyzers.action import ActionAnalyzer
from app.core.analyzers.structure import StructureAnalyzer

class ScoringEngine:
    def __init__(self):
        self.clarity_analyzer = ClarityAnalyzer()
        self.directness_analyzer = DirectnessAnalyzer()
        self.action_analyzer = ActionAnalyzer()
        self.structure_analyzer = StructureAnalyzer()
        
        # Weights for overall score
        self.weights = {
            "clarity": 0.40,
            "directness": 0.30,
            "action": 0.20,
            "structure": 0.10
        }
    
    def analyze_text(self, text: str) -> Tuple[float, ScoreBreakdown, List[Issue]]:
        """
        Run all analyzers and aggregate scores
        Returns: (overall_score, breakdown, all_issues)
        """
        # Run all analyzers in parallel (could use asyncio here)
        clarity_score, clarity_issues = self.clarity_analyzer.analyze(text)
        directness_score, directness_issues = self.directness_analyzer.analyze(text)
        action_score, action_issues = self.action_analyzer.analyze(text)
        structure_score, structure_issues = self.structure_analyzer.analyze(text)
        
        # Create breakdown
        breakdown = ScoreBreakdown(
            clarity=round(clarity_score, 1),
            directness=round(directness_score, 1),
            action_orientation=round(action_score, 1),
            structure=round(structure_score, 1)
        )
        
        # Calculate weighted overall score
        overall_score = (
            clarity_score * self.weights["clarity"] +
            directness_score * self.weights["directness"] +
            action_score * self.weights["action"] +
            structure_score * self.weights["structure"]
        )
        
        # Combine all issues and sort by severity
        all_issues = clarity_issues + directness_issues + action_issues + structure_issues
        all_issues = self._prioritize_issues(all_issues)
        
        return (round(overall_score, 1), breakdown, all_issues)
    
    def _prioritize_issues(self, issues: List[Issue]) -> List[Issue]:
        """Sort issues by severity, return top 5"""
        severity_order = {"high": 0, "medium": 1, "low": 2}
        sorted_issues = sorted(issues, key=lambda x: severity_order.get(x.severity, 3))
        return sorted_issues[:5]  # Return top 5 most important issues