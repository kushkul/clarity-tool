import pytest
from app.core.analyzers.clarity import ClarityAnalyzer

@pytest.fixture
def analyzer():
    return ClarityAnalyzer()

class TestClarityAnalyzer:
    
    def test_simple_clear_text(self, analyzer):
        """Test that simple, clear text scores high"""
        text = "We need to approve the budget. The deadline is Friday. Please confirm."
        score, issues = analyzer.analyze(text)
        
        assert score >= 70, "Simple clear text should score 70+"
        assert len(issues) <= 2, "Should have minimal issues"
    
    def test_complex_jargon_text(self, analyzer):
        """Test that jargon-heavy text scores low"""
        text = "We need to leverage our synergies to move the needle on this paradigm shift. Let's circle back and touch base on the low-hanging fruit."
        score, issues = analyzer.analyze(text)
        
        assert score < 70, "Jargon-heavy text should score below 70"
        assert any(issue.type == "jargon" for issue in issues), "Should flag jargon"
    
    def test_long_sentences(self, analyzer):
        """Test that overly long sentences are penalized"""
        text = "This is a very long sentence that goes on and on without really saying much of substance and could easily be broken into multiple shorter sentences for better readability and comprehension by the reader who might otherwise get lost in the complexity."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "long_sentences" for issue in issues), "Should flag long sentences"
        assert score < 80, "Long sentences should reduce score"
    
    def test_empty_text(self, analyzer):
        """Test handling of empty text"""
        text = ""
        score, issues = analyzer.analyze(text)
        
        assert score < 50, "Empty text should score low"
    
    def test_readable_text_high_flesch(self, analyzer):
        """Test that readable text gets good Flesch score"""
        text = "The cat sat on the mat. The dog ran in the park. Birds fly in the sky."
        score, issues = analyzer.analyze(text)
        
        assert score >= 60, "Simple readable text should score well"
    
    def test_paragraph_length(self, analyzer):
        """Test paragraph length detection"""
        # Create a very long paragraph
        long_paragraph = ". ".join([f"This is sentence {i}" for i in range(10)])
        score, issues = analyzer.analyze(long_paragraph)
        
        assert any(issue.type == "long_paragraphs" for issue in issues), "Should flag long paragraphs"
    
    def test_multiple_jargon_words(self, analyzer):
        """Test detection of multiple jargon words"""
        text = "Let's leverage our synergy to touch base on the paradigm shift and circle back on the low-hanging fruit."
        score, issues = analyzer.analyze(text)
        
        jargon_issue = next((i for i in issues if i.type == "jargon"), None)
        assert jargon_issue is not None, "Should detect jargon"
        assert jargon_issue.severity in ["medium", "high"], "Multiple jargon should be medium/high severity"