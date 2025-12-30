import pytest
from app.core.analyzers.structure import StructureAnalyzer

@pytest.fixture
def analyzer():
    return StructureAnalyzer()

class TestStructureAnalyzer:
    
    def test_strong_topic_sentence(self, analyzer):
        """Test recognition of strong topic sentence"""
        text = "We need to approve the Q4 budget. This includes three major initiatives. The deadline is next week."
        score, issues = analyzer.analyze(text)
        
        assert score >= 70, "Strong topic sentence should score well"
        assert not any(issue.type == "weak_topic_sentence" for issue in issues)
    
    def test_question_as_topic(self, analyzer):
        """Test question as topic sentence"""
        text = "Should we proceed with the acquisition? Here are the key considerations. The deadline is Friday."
        score, issues = analyzer.analyze(text)
        
        assert score >= 65, "Question as topic is acceptable"
    
    def test_weak_topic_sentence(self, analyzer):
        """Test weak opening"""
        text = "There are some things to discuss. Various items need attention. Several people have questions."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "weak_topic_sentence" for issue in issues), "Should flag weak opening"
    
    def test_logical_flow_with_transitions(self, analyzer):
        """Test logical flow with transition words"""
        text = "First, we need budget approval. However, there are concerns. Therefore, I recommend a phased approach. Finally, we'll review in 30 days."
        score, issues = analyzer.analyze(text)
        
        assert score >= 75, "Good transitions should score well"
        assert not any(issue.type == "poor_flow" for issue in issues)
    
    def test_no_transitions(self, analyzer):
        """Test lack of logical connectors"""
        text = "We have a project. It needs funding. The team is ready. Management wants updates."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "poor_flow" for issue in issues), "Should flag missing transitions"
    
    def test_clear_conclusion(self, analyzer):
        """Test presence of conclusion"""
        text = "We need to decide on the vendor. I've reviewed three options. Please approve Option A by Friday."
        score, issues = analyzer.analyze(text)
        
        assert not any(issue.type == "no_conclusion" for issue in issues), "Should recognize conclusion"
    
    def test_missing_conclusion(self, analyzer):
        """Test missing conclusion"""
        text = "Here is an update on the project. Progress is being made. There are some challenges."
        score, issues = analyzer.analyze(text)
        
        assert any(issue.type == "no_conclusion" for issue in issues), "Should flag missing conclusion"
    
    def test_single_sentence_text(self, analyzer):
        """Test very short text"""
        text = "Please approve the budget."
        score, issues = analyzer.analyze(text)
        
        # Short text should still get decent score if it's clear
        assert score >= 50, "Short clear text should score reasonably"
    
    def test_empty_text(self, analyzer):
        """Test empty text handling"""
        text = ""
        score, issues = analyzer.analyze(text)
        
        assert score == 0, "Empty text should score 0"
        assert any(issue.type == "empty_text" for issue in issues)