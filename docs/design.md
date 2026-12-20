
# FinTech Caching Layer Overhaul

## 1. Project Overview

This project implements a Redis-based caching layer for a micro-lending application serving small shop owners.

The application uses:

- Python and FastAPI for REST API development.
- MySQL for permanent borrower data storage.
- Redis for fast temporary data access.
- SQLAlchemy for database operations.
- k6 for HTTP load testing.
- Pytest for automated testing.

### Main Objectives

1. Reduce database read operations.
2. Improve API response time.
3. Maintain correct and fresh borrower information.
4. Prevent cross-tenant cache data leakage through tenant-specific keys.
5. Support increased application traffic.
6. Measure performance before and after caching.

## 2. System Architecture

### Architecture Diagram

```mermaid
flowchart TD
    A[Client / Shop Owner] --> B[FastAPI Application]
    B --> C{Redis Cache}
    C -->|Cache Hit| D[Return Cached Borrower Data]
    C -->|Cache Miss| E[MySQL Database]
    E --> F[Fetch Borrower Record]
    F --> G[Store Data in Redis]
    G --> D
    D --> A

    H[Update Borrower Request] --> B
    B --> I[Update MySQL]
    I --> J[Delete Related Redis Key]
    J --> K[Next Read Fetches Fresh Data]
```

### Architecture Components

| Component | Responsibility |
|---|---|
| Client | Sends API requests |
| FastAPI | Handles business logic and REST endpoints |
| Redis | Stores frequently accessed borrower data |
| MySQL | Stores permanent borrower records |
| SQLAlchemy | Communicates with MySQL |
| k6 | Measures HTTP performance |

### Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14.6 | Programming language |
| FastAPI | Backend framework |
| Redis-compatible Memurai | Caching service |
| MySQL 8.0 | Relational database |
| SQLAlchemy | ORM |
| Pytest | Automated testing |
| k6 2.4.0 | Load testing |


## 3. Caching Strategy

The project uses the Cache-Aside (Lazy Loading) pattern.

### How Cache-Aside Works

1. The client requests borrower information.
2. FastAPI checks Redis using a unique cache key.
3. If the data exists, Redis returns the cached information.
4. If the data does not exist, FastAPI retrieves it from MySQL.
5. FastAPI stores the retrieved record in Redis.
6. The API returns the borrower information to the client.

### Cache Key Design

The application uses tenant-specific cache keys:

`borrower:{tenant_id}:{borrower_id}`

Example:

- `borrower:1:2`
- `borrower:2:2`

This separates cache entries belonging to different tenants.

### Cache Configuration

| Setting | Value |
|---|---|
| Cache technology | Redis-compatible Memurai |
| Cache pattern | Cache-Aside |
| Default TTL | 300 seconds |
| Serialization | JSON |
| Cache key | Tenant ID + Borrower ID |

## 4. Cache Invalidation Strategy

Correct cache invalidation is important because financial information must remain accurate.

### Update Operation

When borrower information changes:

1. FastAPI finds the borrower in MySQL.
2. The application updates the borrower record.
3. MySQL commits the transaction.
4. FastAPI deletes the related Redis cache key.
5. The next GET request retrieves fresh information from MySQL.
6. Fresh information is stored in Redis again.

### Delete Operation

When a borrower is deleted:

1. FastAPI deletes the borrower from MySQL.
2. MySQL commits the transaction.
3. FastAPI removes the corresponding Redis key.

### TTL-Based Expiration

Redis entries automatically expire after 300 seconds.

TTL provides an additional protection against indefinitely outdated cache entries.

### Tenant Isolation

Tenant ID is included in every borrower cache key and in the database lookup condition.

This helps prevent accidental reuse of another tenant's cached borrower record.

Note: The current API accepts tenant_id from the request. Production deployment should derive tenant identity from authenticated user credentials rather than trusting a caller-supplied tenant ID.

## 5. Design Trade-offs

| Decision | Advantage | Disadvantage |
|---|---|---|
| Redis caching | Fast data retrieval | Additional infrastructure |
| Cache-Aside | Simple implementation | First request may be slower |
| TTL of 300 seconds | Limits cache lifetime | Data may remain stale until expiry if invalidation fails |
| Tenant-specific keys | Separates tenant cache entries | More cache entries |
| Delete-on-update | Keeps subsequent reads fresh | Additional Redis operation |
| MySQL as primary storage | Persistent and reliable data | Database can become a bottleneck |


## 6. Performance Testing and Results

Performance testing was conducted using two approaches:

1. Python profiling benchmark with 500 iterations.
2. k6 HTTP load testing with up to 20 virtual users.

### 6.1 Python Benchmark: MySQL vs Redis

The benchmark compared direct MySQL reads against Redis cache reads.

| Metric | MySQL Without Cache | Redis With Cache |
|---|---:|---:|
| Average latency | 0.9104 ms | 0.0686 ms |
| P50 latency | 0.8890 ms | 0.0616 ms |
| P95 latency | 1.3343 ms | 0.0849 ms |
| Operations/sec | 1,098.44 | 14,585.47 |

### Benchmark Analysis

Average latency speedup:

`0.9104 / 0.0686 = 13.28x`

Redis achieved approximately 13.28 times faster data access in this local benchmark.

Average latency reduction:

`(1 - 0.0686 / 0.9104) × 100 = 92.47%`

### 6.2 HTTP Load Testing with k6

The FastAPI application was tested using k6.

Test configuration:

- Ramp-up: 10 virtual users over 30 seconds.
- Sustained load: 20 virtual users for 1 minute.
- Ramp-down: 0 virtual users over 30 seconds.
- Total test duration: approximately 2 minutes.

### HTTP Test Results

| Metric | Result |
|---|---:|
| Maximum virtual users | 20 |
| HTTP requests | 1,339 |
| Completed iterations | 1,337 |
| Average response time | 3.16 ms |
| Median response time | 2.84 ms |
| P90 response time | 5.93 ms |
| P95 response time | 6.66 ms |
| Maximum response time | 31.77 ms |
| HTTP request failures | 0 |
| Failed checks | 0 |
| Request throughput | 11.11 requests/sec |

### HTTP Test Analysis

- All 1,339 HTTP requests completed without HTTP failures.
- All 2,674 checks passed.
- The API returned the correct borrower information.
- Redis cache warm-up was verified before the load test.
- The measured P95 response time was 6.66 ms.

These measurements represent a local development environment, not production capacity.

### 6.3 Test Tools

- Python benchmark: `load_tests/benchmark.py`
- k6 script: `load_tests/http_load_test.js`
- k6 final results: `load_tests/k6-results-final.json`

## 7. Capacity Planning for 10× Growth

### 7.1 Planning Assumptions

The following values are hypothetical planning assumptions, not measured production traffic.

| Parameter | Assumption |
|---|---:|
| Expected baseline traffic | 100 requests/sec |
| Growth factor | 10× |
| Target traffic | 1,000 requests/sec |
| Cache hit ratio target | 90% |
| Cache miss ratio | 10% |
| Average cached record size | 2 KB |
| Cache TTL | 300 seconds |

### 7.2 Traffic Calculation

Target traffic:

`100 × 10 = 1,000 requests/sec`

At a 90% cache hit ratio:

- Redis cache hits = 900 requests/sec.
- MySQL reads = 100 requests/sec.

This reduces the database read workload significantly compared with sending every request directly to MySQL.

### 7.3 Redis Memory Estimate

Assume 100,000 unique borrower records are cached.

Memory for cached records:

`100,000 × 2 KB = 200,000 KB`

Approximately:

`195.3 MB`

Allowing additional memory for Redis overhead, keys, fragmentation and operational headroom, allocate approximately 400 MB for this illustrative workload.

A larger production deployment should be sized using measured serialized record sizes and actual cache cardinality.

### 7.4 Application and Database Scaling

To support increased traffic:

1. Run multiple FastAPI application instances behind a load balancer.
2. Use Redis as a shared cache across application instances.
3. Configure appropriate SQLAlchemy connection pooling.
4. Monitor MySQL CPU, memory, connections and query latency.
5. Use Redis monitoring for memory usage, hit ratio and evictions.
6. Apply rate limiting to protect backend services.
7. Use horizontal scaling when CPU or request latency approaches defined limits.

### 7.5 Reliability Improvements

Recommended production improvements:

- Configure Redis persistence or a suitable managed Redis service.
- Implement fail-open cache behavior when Redis is unavailable.
- Use authentication to derive tenant identity securely.
- Monitor cache hit ratio and cache invalidation failures.
- Use replication and backups for MySQL.
- Consider Redis clustering or managed high availability when required.

### 7.6 Capacity Planning Conclusion

The proposed architecture separates frequently accessed data from permanent storage.

With a hypothetical 1,000 requests/sec target and a 90% cache hit ratio, the expected MySQL read workload is approximately 100 requests/sec.

This is a capacity-planning model, not proof that the current laptop or development environment can sustain 1,000 requests/sec. Actual capacity must be established through staged load testing.


## 8. Limitations and Future Improvements

### Current Limitations

1. The application currently uses a single Redis-compatible Memurai instance.
2. Cache failures are not yet handled with fail-open behavior.
3. Tenant identity is supplied through API parameters rather than verified authentication credentials.
4. The HTTP load test covers one borrower GET endpoint.
5. The current load test reaches a maximum of 20 virtual users.
6. The 10× capacity estimate is theoretical and requires further validation.

### Future Improvements

1. Implement Redis fail-open behavior.
2. Add JWT-based authentication and tenant authorization.
3. Add cache hit/miss monitoring.
4. Implement Redis high availability.
5. Test multiple borrowers and concurrent update requests.
6. Perform higher-load tests with more virtual users.
7. Add automated monitoring and alerting.
8. Test cache consistency during concurrent database updates.

## 9. Conclusion

The FinTech Caching Layer Overhaul project successfully demonstrates how Redis caching can improve data retrieval performance in a micro-lending application.

The implementation uses FastAPI, MySQL and Redis-compatible Memurai with the Cache-Aside pattern.

The local Python benchmark measured a 13.28× average data-access speedup with Redis compared with direct MySQL reads.

The final k6 HTTP test completed 1,339 requests with zero HTTP request failures and all 2,674 checks passing.

The project also includes tenant-specific cache keys, cache invalidation after borrower updates and a 10× capacity-planning model.

The results demonstrate the benefits of caching while identifying further work required before production deployment.

