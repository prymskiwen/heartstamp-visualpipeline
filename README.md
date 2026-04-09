# AI Visual Pipeline Starter

It uses **Next.js 15**, **FastAPI**, and **Docker**.

## Architectural Choices

### 1. Swappable Processing Engine

The `VisualProcessingService` depends on a clear `ProcessorInterface`.

That means the processing layer can use a **mock processor** today, and later move to a local model or a more advanced orchestration flow without changing the API contract.

### 2. Idempotency and Duplicate Protection

If a user uploads the same file again by mistake, the system should not create duplicate work.

To handle that, the pipeline creates a **SHA-256 hash** for the uploaded artifact.  
If the same file is already being processed, or has already been completed, the backend returns the existing job instead of starting the same work again.

### 3. Backpressure and Edge Protection

Uploads are checked early before they reach the processing layer.

The app enforces:

- **payload size limits**
- **supported file type checks**

This helps block bad or unexpected input before it can cause issues in the backend.

### 4. SWR for Frontend Synchronization

On the frontend, I used **SWR** instead of manual polling with `useEffect`.

This gives a cleaner way to handle:

- **data fetching**
- **cache updates**
- **background refresh**
- **UI sync**

### 5. Observability and Tracing

Each request can carry an `X-Trace-Id`.

This makes it easier to follow a job through the system and debug issues when something goes wrong.  
That becomes very important once a system starts handling more traffic.

### 6. Global Exception Handling

The FastAPI app uses a **global exception handler** along with custom exceptions such as:

- `ArtifactValidationError`
- `PayloadSizeExceededError`

This helps the API return clean error responses to the client while still logging the real failure details on the server side.

---

## Running the App Locally

Make sure **Docker Desktop** is running, then run:

```bash
docker-compose up --build -d
```

- **Frontend:** http://localhost:3000
- **Backend API Docs:** http://localhost:8000/docs

To run the backend test suite:
```bash
docker-compose exec api python -m pytest
```
