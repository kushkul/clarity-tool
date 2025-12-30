import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.models.database import Base
from app.dependencies import get_db
from app.core.scoring import ScoringEngine

# Test database URL
TEST_DATABASE_URL = "postgresql+asyncpg://test:test@localhost:5432/clarity_test"

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()

@pytest.fixture
async def test_db(test_engine):
    """Create test database session"""
    async_session = sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session
        await session.rollback()

@pytest.fixture
def client(test_db):
    """Create test client"""
    app.dependency_overrides[get_db] = lambda: test_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def scoring_engine():
    """Create scoring engine instance"""
    return ScoringEngine()

@pytest.fixture
def sample_texts():
    """Sample texts for testing"""
    return {
        "clear_direct": "We need to approve the budget by Friday. Please review the attached proposal and confirm your decision by EOD Thursday. @John will lead implementation starting Monday.",
        
        "unclear_passive": "It has been suggested that perhaps we might want to consider the possibility of maybe implementing some changes to the system at some point in the near future when resources become available.",
        
        "no_action": "This is an update on the project. Things are going well. There have been some challenges but we're working through them. The team is doing their best.",
        
        "too_complex": "In accordance with the aforementioned strategic initiatives and leveraging our core competencies within the paradigm of digital transformation, it is imperative that we synergize our cross-functional capabilities to facilitate the optimization of our value proposition.",
        
        "perfect_score": "Approve the Q4 marketing budget ($50K) by December 28. This funds three campaigns targeting enterprise customers, projected to generate $200K revenue. Decision needed: Yes/No. @Sarah will execute if approved.",
    }