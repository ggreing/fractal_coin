# Scalability & Maintenance Strategy

## 1. Adding New Coin Pairs

To support additional cryptocurrency pairs (e.g., ETHUSDT, SOLUSDT):

1.  **Configuration**: Update the ingestion configuration (e.g., a config file or database table `monitored_symbols`) to include the new symbols.
2.  **Database**: The `market_data` table is designed with `symbol` as part of the primary key and partitioning key. No schema change is needed. TimescaleDB handles the data volume efficiently.
3.  **Scheduler**: The ingestion job (`src/ingestion/binance_fetcher.py`) needs to iterate through the list of active symbols. Using a task queue (Celery or ARQ) is recommended to fetch data for multiple symbols in parallel.

## 2. Performance Optimization for Large-Scale Datasets

As the dataset grows (e.g., 1-minute data for 100+ coins over 5 years), performance bottlenecks may arise in the Fractal Search Engine.

### Database Layer
-   **TimescaleDB Hypertables**: Ensure `market_data` is a hypertable partitioned by time.
-   **Continuous Aggregates**: Create downsampled views (e.g., 1h, 4h candles from 1m data) using TimescaleDB's continuous aggregates to speed up queries for higher timeframes.
-   **Compression**: Enable native compression on older chunks (e.g., > 1 month old) to save 90%+ storage and improve I/O.

### Analysis Layer (Fractal Engine)
The current implementation scans the entire history linearly ($O(N)$). For millions of candles, this is slow.

**Optimizations:**
1.  **Vectorization**: Ensure all calculations leverage SIMD via NumPy/Pandas (already partially implemented).
2.  **Dimensionality Reduction**:
    -   Use **SAX (Symbolic Aggregate approXimation)** or **PAA (Piecewise Aggregate Approximation)** to reduce the time series into a compressed string or vector.
    -   Index these compressed representations.
3.  **Indexing**:
    -   Implement a vector database (like Faiss or pgvector) to store embeddings of chart patterns.
    -   Instead of sliding window over raw prices, pre-compute embeddings for sliding windows and search using Approximate Nearest Neighbor (ANN).
4.  **Parallelism**:
    -   Distribute the search workload across multiple worker nodes (e.g., using Dask or Ray).

## 3. Maintenance

-   **Logs**: Centralized logging (ELK stack or similar).
-   **Monitoring**: Prometheus + Grafana to monitor API latency, ingestion lag, and fractal search duration.
-   **Retraining**: If the AI model (Gemini) requires fine-tuning or if we switch to a custom model, a pipeline for dataset generation from user feedback (upvotes on predictions) should be established.
