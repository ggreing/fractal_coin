import numpy as np
import pandas as pd
from typing import List, Dict, Tuple

class FractalEngine:
    def __init__(self, historical_data: pd.DataFrame):
        """
        historical_data: DataFrame with at least ['close'] column.
        """
        self.data = historical_data

    def normalize(self, series: np.ndarray, method: str = 'z-score') -> np.ndarray:
        """
        Normalize the series to compare shapes.
        """
        if method == 'z-score':
            return (series - np.mean(series)) / (np.std(series) + 1e-8)
        elif method == 'min-max':
            return (series - np.min(series)) / (np.max(series) - np.min(series) + 1e-8)
        return series

    def calculate_similarity(self, target: np.ndarray, candidate: np.ndarray, metric: str = 'pearson') -> float:
        """
        Calculate similarity between two normalized series.
        """
        if metric == 'pearson':
            # Pearson correlation coefficient
            # Assumes inputs are already normalized (z-score usually helps, but correlation handles scale invarince nicely)
            # np.corrcoef returns a matrix
            return np.corrcoef(target, candidate)[0, 1]
        elif metric == 'cosine':
            return np.dot(target, candidate) / (np.linalg.norm(target) * np.linalg.norm(candidate) + 1e-8)
        elif metric == 'dtw':
            # Simplified DTW or use a library like fastdtw.
            # For pure numpy implementation, Euclidean distance is a fast proxy for strict shape matching.
            # We return negative distance as "similarity" (closer is better)
            return -np.linalg.norm(target - candidate)
        return 0.0

    def search(self, target_series: List[float], metric: str = 'pearson', top_k: int = 20) -> List[Dict]:
        """
        Scan the historical data for patterns similar to target_series.
        Uses vectorized sliding window view for performance.
        """
        target = np.array(target_series)
        window_size = len(target)
        prices = self.data['close'].values.astype(np.float64)

        if len(prices) < window_size:
            return []

        # Create sliding window view: shape (N - window_size + 1, window_size)
        # This creates a view, not a copy, so it's memory efficient
        windows = np.lib.stride_tricks.sliding_window_view(prices, window_size)

        # Normalize target
        norm_target = self.normalize(target, 'z-score')

        scores = []

        if metric == 'pearson':
            # Vectorized Pearson Correlation
            # corr = cov(x, y) / (std(x) * std(y))
            # Since we z-score normalized both, mean=0, std=1 => corr = mean(x * y)

            # Normalize all windows at once
            # mean and std along axis 1
            w_mean = np.mean(windows, axis=1, keepdims=True)
            w_std = np.std(windows, axis=1, keepdims=True) + 1e-8

            norm_windows = (windows - w_mean) / w_std

            # Dot product of normalized target with all normalized windows
            # norm_target shape: (window_size,)
            # norm_windows shape: (num_windows, window_size)
            # Result: (num_windows,)
            # We divide by window_size because Pearson is E[X*Y] for normalized vars
            correlations = np.dot(norm_windows, norm_target) / window_size
            scores = correlations

        elif metric == 'cosine':
            # Cosine Similarity
            # dot(A, B) / (norm(A) * norm(B))
            t_norm = np.linalg.norm(target)

            w_norm = np.linalg.norm(windows, axis=1) + 1e-8
            dot_products = np.dot(windows, target)

            scores = dot_products / (w_norm * t_norm + 1e-8)

        elif metric == 'dtw':
            # DTW is hard to fully vectorize without a specialized library or heavy memory usage for matrix.
            # Falling back to Euclidean distance as a proxy for "shape" in vector space
            # Negative distance
             distances = np.linalg.norm(windows - target, axis=1)
             scores = -distances

        # Identify top candidates
        # We can sort all, or argpartition for top K
        # For NMS, we need more than K candidates initially to filter overlaps
        # Let's keep top 3*K before NMS
        initial_k = min(len(scores), top_k * 5)
        top_indices = np.argpartition(scores, -initial_k)[-initial_k:]

        # Sort these top indices
        top_indices = top_indices[np.argsort(scores[top_indices])[::-1]]

        candidates = []
        for idx in top_indices:
            candidates.append({
                "index": int(idx),
                "score": float(scores[idx]),
                "start_time": self.data.index[idx] if hasattr(self.data, 'index') and hasattr(self.data.index, 'name') else idx, # Fallback
                "values": windows[idx].tolist()
            })

        # Apply Non-Maximum Suppression (NMS)
        return self.non_max_suppression(candidates, window_size, top_k)

    def non_max_suppression(self, candidates: List[Dict], window_size: int, top_k: int) -> List[Dict]:
        """
        Remove overlapping time windows, keeping the best match.
        """
        kept_candidates = []
        indices_taken = set()

        for cand in candidates:
            idx = cand['index']

            # Check overlap
            # Overlap defined as: distance between indices < window_size
            # A stricter overlap might be < window_size / 2
            is_overlapping = False
            for taken_idx in indices_taken:
                if abs(taken_idx - idx) < window_size:
                    is_overlapping = True
                    break

            if not is_overlapping:
                kept_candidates.append(cand)
                indices_taken.add(idx)

            if len(kept_candidates) >= top_k:
                break

        return kept_candidates
