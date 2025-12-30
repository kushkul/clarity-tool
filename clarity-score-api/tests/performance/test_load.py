import pytest
import time
from concurrent.futures import ThreadPoolExecutor
from app.core.scoring import ScoringEngine

@pytest.fixture
def engine():
    return ScoringEngine()

class TestPerformance:
    
    def test_single_analysis_speed(self, engine):
        """Test that single analysis completes quickly"""
        text = "Approve the budget by Friday. @John will implement. Expected cost: $50K."
        
        start = time.time()
        score, breakdown, issues = engine.analyze_text(text)
        duration = time.time() - start
        
        assert duration < 1.0, f"Analysis took {duration}s, should be under 1s"
    
    def test_short_text_performance(self, engine):
        """Test performance with very short text"""
        text = "Approve this."
        
        start = time.time()
        score, breakdown, issues = engine.analyze_text(text)
        duration = time.time() - start
        
        assert duration < 0.5, "Short text should analyze in under 0.5s"
    
    def test_long_text_performance(self, engine):
        """Test performance with long text"""
        text = " ".join(["This is a test sentence." for _ in range(100)])
        
        start = time.time()
        score, breakdown, issues = engine.analyze_text(text)
        duration = time.time() - start
        
        assert duration < 2.0, f"Long text took {duration}s, should be under 2s"
    
    def test_concurrent_analysis(self, engine):
        """Test multiple concurrent analyses"""
        texts = [
            "First message to analyze quickly.",
            "Second message for concurrent testing.",
            "Third message in the batch.",
            "Fourth message to process.",
            "Fifth message for testing."
        ]
        
        start = time.time()
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(engine.analyze_text, texts))
        
        duration = time.time() - start
        
        assert len(results) == 5
        assert duration < 3.0, "5 concurrent analyses should complete in under 3s"
    
    def test_repeated_analysis_same_text(self, engine):
        """Test that analyzing same text multiple times is fast (caching simulation)"""
        text = "Standard message for repeated analysis."
        
        # First analysis (cold)
        start = time.time()
        engine.analyze_text(text)
        first_duration = time.time() - start
        
        # Subsequent analyses
        start = time.time()
        for _ in range(10):
            engine.analyze_text(text)
        batch_duration = time.time() - start
        
        avg_duration = batch_duration / 10
        # Subsequent analyses might benefit from warm caches in spaCy
        assert avg_duration <= first_duration * 1.5, "Repeated analysis shouldn't be much slower"