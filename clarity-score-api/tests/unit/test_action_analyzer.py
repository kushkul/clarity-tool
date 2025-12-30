import pytest
from app.core.analyzers.action import ActionAnalyzer

@pytest.fixture
def analyzer():
    return ActionAnalyzer()

class TestActionAnalyzer:
    
    def test_clear_ask_with_question(self, analyzer):
        """Test that questions are recognized as clear asks"""
        text = "Can you approve this by Friday?"
        score, issues = analyzer.analyze(text)
        
        assert score >= 60, "Question should be recognized as clear ask"
        assert not any(issue.type == "no_clear_ask" for issue in issues)
    
    def test_action_verb_with_please(self, analyzer):
        """Test action verbs with polite requests"""
        text = "Please review the document and send feedback."
        score, issues = analyzer.analyze(text)
        
        assert score >= 60, "Action verb + please should score well"
    
    def test_no_clear_ask(self, analyzer):
        """Test text without clear ask"""
        text = "Here is some information about the project. Things are going well."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "no_clear_ask" for issue in issues), "Should flag missing ask"
        assert score < 60, "No ask should reduce score"
    
    def test_decision_callout(self, analyzer):
        """Test explicit decision callout"""
        text = "Decision needed: Should we proceed with Plan A or Plan B? Please approve by EOD."
        score, issues = analyzer.analyze(text)
        
        assert score >= 80, "Explicit decision should score high"
        assert not any(issue.type == "no_decision_callout" for issue in issues)
    
    def test_owner_identification_with_mention(self, analyzer):
        """Test owner identification with @mention"""
        text = "Please review this. @John will handle implementation. @Sarah will provide updates."
        score, issues = analyzer.analyze(text)
        
        assert not any(issue.type == "no_owner" for issue in issues), "Should recognize @mentions"
    
    def test_owner_identification_with_names(self, analyzer):
        """Test owner identification with names"""
        text = "John Smith will lead the project. Sarah Jones will manage the budget."
        score, issues = analyzer.analyze(text)
        
        assert not any(issue.type == "no_owner" for issue in issues), "Should recognize names"
    
    def test_deadline_with_date(self, analyzer):
        """Test deadline detection with specific date"""
        text = "Please complete by 12/31/2024."
        score, issues = analyzer.analyze(text)
        
        assert not any(issue.type == "no_deadline" for issue in issues), "Should detect date"
    
    def test_deadline_with_relative_date(self, analyzer):
        """Test deadline with relative timeframe"""
        text = "We need this by next Friday. Please confirm by EOD tomorrow."
        score, issues = analyzer.analyze(text)
        
        assert not any(issue.type == "no_deadline" for issue in issues), "Should detect relative dates"
    
    def test_no_deadline(self, analyzer):
        """Test missing deadline"""
        text = "Please review this document when you get a chance."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "no_deadline" for issue in issues), "Should flag missing deadline"
    
    def test_perfect_action_orientation(self, analyzer):
        """Test text with all action elements"""
        text = "Decision needed: Approve Q4 budget? @John to implement by Friday 12/27. Please confirm by EOD."
        score, issues = analyzer.analyze(text)
        
        assert score >= 90, "Perfect action orientation should score 90+"
        assert len(issues) <= 1, "Should have minimal issues"