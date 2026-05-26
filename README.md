# Mini Mart Loyalty Membership API

A high-performance RESTful web service that manages a supermarket's loyalty membership program. It handles member registration, wallet balances, tier-based point accumulation, and checkout processing with real-time data persistence.

This project uses **FastAPI** for robust and fast routing, **Redis** for high-speed in-memory data processing, and local JSON file syncing to prevent data loss. It's designed for efficiency and ease of use, packaged with Docker for simple deployment.

## Features

- High-Performance Processing: Powered by FastAPI and Redis for blazing-fast in-memory data manipulation.
- Data Persistence: Automatically synchronizes Redis in-memory data to a local `members.json` file on every mutation (POST, PUT, DELETE) to prevent data loss.
- Tier-based Rewards: Automatically calculates base points and bonus points based on membership tiers (Bronze, Silver, Gold) during checkout.
- Strict Data Validation: Uses Pydantic models to strictly validate incoming payloads and enforce business rules (e.g., fail-fast on insufficient balance or locked status).
- Dockerized: Fully containerized with Docker and Docker Compose for one-command setup and deployment.
- Interactive API Docs: Automatically generates Swagger/OpenAPI documentation for all endpoints.

## Requirements

-   Docker
-   Docker Compose

The service, including Redis and all Python dependencies, runs inside Docker containers, so you do not need to install anything on your host machine.

## How to Run

1.  **Configure (Optional):** The service can be configured using a `.env` file in the project root. You can copy the provided example:
    ```bash
    cp .env.example .env
    ```
    You can then edit the `.env` file to change the exposed ports or Redis configuration.

2.  **Build and Run:** From the project root directory, build and run the service with a single command:
    ```bash
    docker compose up -d --build
    ```
3.  The service is now running. The API is available at `http://localhost:8000`.

## API Endpoints

An interactive API documentation (Swagger UI) is available at [http://localhost:8000/docs] after you start the service.

You can also use `curl` for testing.

---

### 1. Service Health

-   **Check if the service is running:**
    ```bash
    curl http://localhost:8000/
    ```

### 2. Member Management

-   **Get a list of all members:**
    ```bash
    curl http://localhost:8000/members
    ```

-   **Get a specific member's profile:**
    ```bash
    curl http://localhost:8000/members/MEM001
    ```

-   **Register a new member:**
    ```bash
    curl -X POST http://localhost:8000/members \
    -H "Content-Type: application/json" \
    -d '{"member_id": "MEM099", "name": "John Doe"}'
    ```

-   **Update member profile and wallet:**
    ```bash
    curl -X PUT http://localhost:8000/members/MEM099 \
    -H "Content-Type: application/json" \
    -d '{
          "name": "John Doe", 
          "status": "ACTIVE", 
          "tier": "SILVER", 
          "balance": 500000, 
          "points": 50
        }'
    ```

-   **Delete a member:**
    ```bash
    curl -X DELETE http://localhost:8000/members/MEM099
    ```

### 3. Transactions & Checkout

-   **Process a checkout (deduct balance, add points):**
    ```bash
    # Example: Member MEM001 spends 150,000 VND
    curl -X POST http://localhost:8000/members/MEM001/checkout \
    -H "Content-Type: application/json" \
    -d '{"amount": 150000}'
    ```