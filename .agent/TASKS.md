---

## 3. TASKS.md (Покроковий беклог для виконання)

Розбий завдання на спринти. Агент повинен брати по одному завданню за раз.

```markdown
# Task Backlog & Definition of Done

## Phase 1: Core Features (Mandatory)

### Task 1.1: Sphinx Documentation
- **Goal:** Add docstrings to all major functions/methods and configure Sphinx.
- **DoD:** `make html` inside the `docs/` directory runs without errors and generates full API documentation.

### Task 1.2: User Roles and Access Control
- **Goal:** Implement "user" and "admin" roles.
- **DoD:** Only users with the "admin" role can hit the endpoint to change their default avatar. Non-admins receive a `403 Forbidden` response.

### Task 1.3: Redis Caching for Current User
- **Goal:** Cache the user object during authentication inside `get_current_user`.
- **DoD:** Subsequent requests with the same JWT token read user data from Redis, avoiding redundant SQL queries. Cache invalidates or updates when user profiles change.

### Task 1.4: Password Reset Mechanism
- **Goal:** Implement secure password reset requests with email tokens.
- **DoD:** User hits `/auth/password-reset-request`, receives a secure tokenized link via email, and can successfully change the password at `/auth/password-reset-confirm`.

### Task 1.5: Docker Compose Integration
- **Goal:** Containerize the application, PostgreSQL/MySQL, and Redis.
- **DoD:** Running `docker-compose up --build` spins up the app, database, and Redis cache in a single command, network-linked correctly.

### Task 1.6: Testing & 75%+ Coverage
- **Goal:** Write unit tests for repositories and integration tests for routes.
- **DoD:** Running `pytest --cov=app tests/` passes successfully with total test coverage showing a minimum of **75%**.

---

## Phase 2: Extra Credits (Optional but Highly Preferred)

### Task 2.1: JWT Token Pair (Access + Refresh)
- **Goal:** Replace single token authentication with an `access_token` (short-lived) and `refresh_token` (long-lived) mechanism.
- **DoD:** Implement a `/auth/refresh` endpoint that verifies a valid refresh token and issues a new access token.

### Task 2.2: Cloud Deployment
- **Goal:** Deploy the stack to a cloud provider (Render, Railway, AWS, or DigitalOcean).
- **DoD:** Provide a working, live public URL of the API in the README.