import pytest
from app.core.scoring import ScoringEngine
from app.models.schemas import ScoreBreakdown

@pytest.fixture
def engine():
    return ScoringEngine()

class TestScoringEngine:
    
    def test_perfect_score_text(self, engine, sample_texts):
        """Test that perfect text scores very high"""
        score, breakdown, issues = engine.analyze_text(sample_texts["perfect_score"])
        
        assert score >= 85, f"Perfect text should score 85+, got {score}"
        assert breakdown.clarity >= 70
        assert breakdown.directness >= 70
        assert breakdown.action_orientation >= 80
        assert len(issues) <= 2, "Perfect text should have minimal issues"
    
    def test_poor_score_text(self, engine, sample_texts):
        """Test that poor text scores low"""
        score, breakdown, issues = engine.analyze_text(sample_texts["unclear_passive"])
        
        assert score < 60, f"Poor text should score below 60, got {score}"
        assert len(issues) >= 3, "Poor text should have multiple issues"
    
    def test_weighted_scoring(self, engine):
        """Test that weights are applied correctly"""
        # Text with perfect clarity but poor action orientation
        text = "This is a simple update. Things are clear. No jargon here. Everything is straightforward."
        score, breakdown, issues = engine.analyze_text(text)
        
        # Clarity is 40% weight, should dominate if high
        assert breakdown.clarity > breakdown.action_orientation
        # But overall score should be pulled down by poor action score
        assert score < 80
    
    def test_score_breakdown_types(self, engine, sample_texts):
        """Test that breakdown has correct structure"""
        score, breakdown, issues = engine.analyze_text(sample_texts["clear_direct"])
        
        assert isinstance(breakdown, ScoreBreakdown)
        assert 0 <= breakdown.clarity <= 100
        assert 0 <= breakdown.directness <= 100
        assert 0 <= breakdown.action_orientation <= 100
        assert 0 <= breakdown.structure <= 100
    
    def test_issue_prioritization(self, engine, sample_texts):
        """Test that high severity issues come first"""
        score, breakdown, issues = engine.analyze_text(sample_texts["unclear_passive"])
        
        # Should have issues ordered by severity
        if len(issues) >= 2:
            severity_order = {"high": 0, "medium": 1, "low": 2}
            for i in range(len(issues) - 1):
                assert severity_order[issues[i].severity] <= severity_order[issues[i+1].severity], \
                    "Issues should be sorted by severity"
    
    def test_max_five_issues(self, engine):
        """Test that only top 5 issues are returned"""
        # Create terrible text that would generate many issues
        text = "maybe perhaps we could possibly just basically actually really simply think about potentially considering the possibility of maybe implementing some synergies to leverage our paradigm shift and circle back to touch base on the low-hanging fruit soon when various people can participate in the ecosystem"
        
        score, breakdown, issues = engine.analyze_text(text)
        
        assert len(issues) <= 5, "Should return max 5 issues"
    
    def test_consistent_scoring(self, engine):
        """Test that same text always gets same score"""
        text = "Approve the budget by Friday. @John will implement. Expected cost: $50K."
        
        score1, breakdown1, issues1 = engine.analyze_text(text)
        score2, breakdown2, issues2 = engine.analyze_text(text)
        
        assert score1 == score2, "Same text should get same score"
        assert breakdown1 == breakdown2, "Same text should get same breakdown"