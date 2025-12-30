import pytest
from app.core.analyzers.directness import DirectnessAnalyzer

@pytest.fixture
def analyzer():
    return DirectnessAnalyzer()

class TestDirectnessAnalyzer:
    
    def test_direct_active_voice(self, analyzer):
        """Test that active voice scores high"""
        text = "We approved the budget. The team will implement the changes. I recommend moving forward."
        score, issues = analyzer.analyze(text)
        
        assert score >= 75, "Active voice should score 75+"
        assert not any(issue.type == "passive_voice" for issue in issues), "Should not flag active voice"
    
    def test_passive_voice_detection(self, analyzer):
        """Test passive voice is detected and penalized"""
        text = "The budget was approved. Changes were implemented. A decision was made."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "passive_voice" for issue in issues), "Should detect passive voice"
        assert score < 70, "Passive voice should reduce score"
    
    def test_excessive_hedge_words(self, analyzer):
        """Test that hedge words are penalized"""
        text = "Maybe we could possibly consider perhaps implementing this if it might be feasible."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "hedge_words" for issue in issues), "Should flag hedge words"
        assert score < 60, "Excessive hedging should score low"
    
    def test_qualifier_overuse(self, analyzer):
        """Test qualifier word detection"""
        text = "I just wanted to basically say that we should actually really just simply do this."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "qualifier_overuse" for issue in issues), "Should flag qualifiers"
    
    def test_vague_terms(self, analyzer):
        """Test vague term detection"""
        text = "We'll do this soon. Many people think various things are significant. Several items need attention."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "vague_terms" for issue in issues), "Should flag vague terms"
    
    def test_clear_direct_communication(self, analyzer):
        """Test that clear, direct text scores very high"""
        text = "Approve the proposal by Friday. We need $50,000 for three campaigns. Expected ROI is 4x."
        score, issues = analyzer.analyze(text)
        
        assert score >= 80, "Clear direct text should score 80+"
    
    def test_mixed_voice(self, analyzer):
        """Test text with mix of active and passive"""
        text = "We decided to proceed. The budget was approved. I will implement next week."
        score, issues = analyzer.analyze(text)
        
        # Should get partial credit
        assert 40 <= score <= 80, "Mixed voice should score moderately"