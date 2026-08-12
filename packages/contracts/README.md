# Cross-Boundary Contracts

HTTP and event payloads are versioned under `/api/v1`. The first committed contract is the health response:

```json
{
  "status": "ok",
  "service": "lectureai-api",
  "version": "0.1.0"
}
```

Future transcript events will use stable `sessionId`, `segmentId`, `sequence`, and timestamp fields so clients can safely retry and reorder at-least-once deliveries.
