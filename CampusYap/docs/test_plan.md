# Test Plan

## 1. Introduction
This document outlines the testing strategy for the CampusYap application, covering both the Android client and the Python backend.

## 2. Scope
*   **Backend:** Unit tests for API endpoints, integration tests for database interactions, and load testing.
*   **Android:** Unit tests for ViewModels and Repositories, and UI tests for critical user flows.

## 3. Test Strategy

### 3.1 Backend Testing
*   **Framework:** pytest
*   **Coverage Target:** > 80%
*   **Tools:** `pytest-cov` for coverage, `pytest-html` for reports.
*   **Types:**
    *   **Unit/Integration:** Testing `routes.py` with an in-memory SQLite database.
    *   **Load Testing:** Using Locust to simulate 100 concurrent users.

### 3.2 Android Testing
*   **Framework:** JUnit 4, Mockito, Espresso/Compose Test.
*   **Types:**
    *   **Unit:** Testing business logic in ViewModels and Repositories.
    *   **UI:** Testing screen rendering and user interactions.

## 4. Test Environment
*   **CI/CD:** GitLab CI
*   **Database:** SQLite (In-memory for tests)
*   **Mocking:** Mailtrap (Email), Geolocation.

## 5. Deliverables
*   Test Code (in `tests/` directories)
*   Test Reports (HTML format)
*   Coverage Reports
