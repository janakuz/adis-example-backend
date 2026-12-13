---

name: implement-endpoint

description: Implements a new FastAPI endpoint using Test-Driven Development (TDD) anchored to project ERD and Gherkin user stories.

---



# Workflow: Implement New API Endpoint



Follow these exact steps whenever asked to create or implement a new backend endpoint:



## Step 1: Verify Specifications

- Read `@docs/erd.mmd` and `@docs/class-diagram.puml` to verify exact table columns, types, and method signatures.

- Read `@docs/user-stories.md` to locate the Gherkin Acceptance Criteria (`Given / When / Then`) for the requested feature.

- Do NOT invent new database columns or rename attributes.



## Step 2: Write Failing Tests First (TDD)

- Create or update a test file in `tests/test_<feature>.py`.

- Translate each Gherkin scenario into a `pytest` function using FastAPI's `TestClient`.

- Run `pytest` in the terminal to confirm the tests fail before writing implementation code.



## Step 3: Implement Schema & Route

- Define Pydantic request/response schemas in `app/schemas.py`.

- Implement the SQL database query and FastAPI route in `app/main.py` (or the appropriate router module).

- Ensure any Premium-only endpoints check `subscription_status == True` before executing business logic.



## Step 4: Verify & Clean Up

- Re-run `pytest` and fix any errors until 100% of tests pass.

- Output a brief summary of modified files and list any new environment variables required.

