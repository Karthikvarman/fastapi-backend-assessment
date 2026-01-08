# GitHub Repository Analyzer API

## 1. Problem Understanding & Assumptions

### Interpretation
The goal is to build a REST API that bridges a local database (PostgreSQL) with an external API (GitHub). The service allows users to track GitHub repositories by storing their details (fetched from GitHub) in a local database and provides CRUD operations to manage this data.

### Use Case
**"GitHub Repository Tracker"**: Users can add repositories they want to monitor. The system automatically fetches metadata (stars, description, URL) from GitHub APIs to populate the database.

### Assumptions
- **Authentication**: The API is currently open (no auth required) for simplicity, as per the requirements not specifying an auth provider.
- **GitHub API**: The application acts as an unauthenticated GitHub client. Rate limits apply (60 requests/hour for unauthenticated IPs).
- **Concurrency**: The system uses `async/await` throughout to handle I/O bound operations (DB and External API) efficiently.
- **Data Consistency**: If the GitHub API is down, we cannot add a new repository. However, existing data remains accessible.

## 2. Design Decisions

### Database Schema
We use a single `repo` table with the following fields:
- `id`: Primary Key.
- `owner`: GitHub owner name (Indexed for fast search).
- `name`: Repository name (Indexed).
- `description`, `stars`, `url`: Cached data from GitHub.
- `notes`: User-defined notes.
- `created_at`, `updated_at`: Timestamps.

**Indexing**: `owner` and `name` are indexed to optimize the check for existing repositories before creation.

### Project Structure
The project follows a modular, layer-based structure:
- `app/routers`: Contains API route definitions (Controllers).
- `app/models.py`: Database models and Pydantic schemas.
- `app/external_services.py`: logic for interacting with 3rd-party APIs.
- `app/db.py`: Database connection and session management.
- `tests/`: Separate test suite similar to project structure.

### Validation Logic
We use **Pydantic/SQLModel** for strict validation:
- Requests are validated before reaching logic (e.g., proper payload structure).
- Database models ensure types (e.g., `stars` must be an integer).

### External API Design
- We use `httpx` for asynchronous HTTP requests.
- Custom exceptions (`ExternalAPIException`, `RepoNotFoundException`) are raised to decouple the API logic from the HTTP client details.
- Validations ensure we don't save invalid repos or duplicate data.

## 3. Solution Approach

1. **Setup**: Initialize FastAPI with SQLModel and AsyncPG.
2. **Model Definition**: Define the `Repo` model matching the requirements.
3. **External Service**: Implement `fetch_github_repo_details` to query `api.github.com`.
4. **API Implementation**:
    - **POST**: Validate input -> Check DB for duplicate -> Fetch GitHub Data -> Save to DB.
    - **GET**: Retrieve by ID.
    - **PUT**: Update mutable fields (notes).
    - **DELETE**: Remove from DB.
5. **Testing**: Use `pytest` with `mock` to simulate GitHub responses, ensuring tests are deterministic and don't hit external APIs.

## 4. Error Handling Strategy

Errors are managed centrally using **FastAPI Global Exception Handlers** (`app/main.py`), ensuring consistent JSON responses:
- `404 Not Found`: When a repo doesn't exist locally or on GitHub.
- `409 Conflict`: When trying to track a duplicate repo.
- `502 Bad Gateway`: When GitHub API fails or is unreachable.
- `422 Validation Error`: Handled automatically by FastAPI/Pydantic.

## 5. How to Run the Project

### Prerequisites
- Docker & Docker Compose
- Python 3.10+

### Setup using Docker (Recommended for DB)
1. **Start PostgreSQL**:
   ```bash
   docker compose up -d
   ```

2. **Create Virtual Environment and Install Dependencies**:
   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Mac/Linux
   # source venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **Set Environment Variables**:
   Create a `.env` file from example:
   ```bash
   cp .env.example .env
   ```
   *Note: Using the default docker compose settings, the URL in .env.example should work.*

4. **Run the Application**:
   ```bash
   uvicorn app.main:app --reload
   ```

### API Documentation
Once running, visit:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Running Tests
Execute the test suite using `pytest`:
```bash
pytest
```

## Example API Calls

**Add a Repository**
```bash
curl -X POST "http://localhost:8000/repos/" \
     -H "Content-Type: application/json" \
     -d '{"owner": "fastapi", "name": "fastapi", "notes": "Awesome framework"}'
```

**Get Repository**
```bash
curl "http://localhost:8000/repos/1"
```
