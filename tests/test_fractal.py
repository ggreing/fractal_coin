import pytest
import numpy as np
import pandas as pd
from src.analysis.fractal_engine import FractalEngine

@pytest.fixture
def mock_data():
    # Create a simple sine wave + noise
    x = np.linspace(0, 100, 200)
    y = np.sin(x)
    df = pd.DataFrame({'close': y})
    return df

def test_normalization(mock_data):
    engine = FractalEngine(mock_data)
    series = np.array([1, 2, 3, 4, 5])
    norm = engine.normalize(series, 'z-score')
    assert np.isclose(np.mean(norm), 0, atol=1e-7)
    assert np.isclose(np.std(norm), 1, atol=1e-7)

def test_search_exact_match(mock_data):
    engine = FractalEngine(mock_data)

    # Pick a segment from the data
    target = mock_data['close'].values[10:20]

    candidates = engine.search(target.tolist(), top_k=5)

    # The best match should be the segment itself (or very close to it)
    # The index 10 should be found (or something very close if NMS removes exact self-match logic,
    # but here we allow it)
    found = False
    for cand in candidates:
        if cand['index'] == 10:
            found = True
            assert cand['score'] > 0.99
            break
    assert found

def test_nms():
    engine = FractalEngine(pd.DataFrame())
    # Create artificial candidates
    candidates = [
        {'index': 100, 'score': 0.9},
        {'index': 102, 'score': 0.8}, # Overlap
        {'index': 200, 'score': 0.85},
    ]

    kept = engine.non_max_suppression(candidates, window_size=10, top_k=2)

    # Should keep 100 (score 0.9) and 200 (score 0.85). 102 is removed.
    assert len(kept) == 2
    indices = [c['index'] for c in kept]
    assert 100 in indices
    assert 200 in indices
    assert 102 not in indices
