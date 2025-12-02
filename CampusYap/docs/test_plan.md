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
*   **Report Location:** `docs/test_reports/python/`

### 3.2 Android Testing
*   **Framework:** JUnit 4, Mockito, Espresso/Compose Test
*   **Coverage Target:** > 70% (excluding UI boilerplate)
*   **Tools:** 
    *   JUnit 4 for test execution
    *   Mockito & Mockito-Kotlin for mocking
    *   Android built-in code coverage (via Gradle)
    *   Custom Gradle tasks for automated report generation
    *   MockWebServer (for instrumentation tests) to stub backend responses reliably
*   **Types:**
    *   **Unit Tests:** Testing business logic in ViewModels and Repositories
        *   Located in: `app/src/test/java/`
        *   Run with: `./gradlew testDebugUnitTest`
    *   **UI Tests:** Testing screen rendering and user interactions
        *   Located in: `app/src/androidTest/java/`
        *   Run with: `./gradlew connectedAndroidTest` (requires device/emulator)
    *   **Instrumentation verification tests (new):**
        *   Located in: `app/src/androidTest/java/com/campusyap/ui/verification/`
        *   These end-to-end Compose + instrumentation tests exercise the full verification flow (email entry -> token entry -> success) and mock the backend using MockWebServer. They target the `VerificationFlow`, `VerificationViewModel` behaviour via UI interactions.
        *   Run with: `./gradlew connectedDebugAndroidTest` or the new convenience task `./gradlew generateInstrumentationReports` (copies results to `docs/test_reports/android_instrumentation/`).

## 4. Test Environment
*   **CI/CD:** GitLab CI
*   **Android:**
    *   Minimum SDK: 26 (Android 8.0)
    *   Target SDK: 36
    *   JVM Target: 17
    *   Test Runner: AndroidJUnitRunner
*   **Database:** SQLite (In-memory for tests)
*   **Mocking:** 
    *   Mailtrap (Email)
    *   Geolocation
    *   API Services (using Mockito)

## 5. Test Execution

### 5.1 Local Development

**Android - Run tests with reports:**
```bash
cd CampusYap
./gradlew generateTestReports
```

**Run instrumentation tests + copy instrumentation reports (requires device/emulator):**
```bash
cd CampusYap
./gradlew generateInstrumentationReports
```

**Run both unit + instrumentation and generate all reports:**
```bash
cd CampusYap
./gradlew testWithAllReports
```

**Backend - Run tests with reports:**
```bash
cd CampusYap-Backend
pytest --html=../docs/test_reports/pytest_report.html \
       --self-contained-html \
       --cov=src \
       --cov-report=html:../docs/test_reports/python/htmlcov
```

### 5.2 Continuous Integration

The CI/CD pipeline automatically:
1. Runs all tests (Android unit tests, Android UI tests, Backend tests)
2. Generates coverage reports
3. Archives HTML reports as artifacts
4. Publishes coverage metrics
5. Fails the build if coverage drops below thresholds

### 5.3 Viewing Reports

**After running tests locally:**

Android Reports:
```bash
xdg-open docs/android/test-report/index.html
xdg-open docs/android/coverage-report/index.html
```

Backend Reports:
```bash
xdg-open docs/test_reports/pytest_report.html
xdg-open docs/test_reports/python/htmlcov/index.html
```

## 6. Deliverables
*   **Test Code:**
    *   Android: `app/src/test/` and `app/src/androidTest/`
    *   Backend: `CampusYap-Backend/tests/`
*   **Test Reports (HTML format):**
    *   Android: `docs/android/test-report/`
    *   Backend: `docs/test_reports/python/`
*   **Coverage Reports (HTML format):**
    *   Android: `docs/android/coverage-report/`
    *   Backend: `docs/test_reports/python/htmlcov/`
*   **Coverage Reports (XML format for CI):**
    *   Android: `docs/android/coverage.xml`
    *   Backend: `docs/test_reports/python/coverage.xml`
*   **Documentation:**
    *   `tests/README.md` - Comprehensive testing guide
    *   `docs/test_plan.md` - This document
    *   `docs/test_report.md` - Report locations and viewing instructions

## 7. Coverage Exclusions

**Android:**
- Generated R classes
- BuildConfig files
- Manifest files
- Data model classes (DTOs)
- Databinding classes
- Test classes themselves

**Backend:**
- Configuration files
- Migration scripts
- Development-only utilities

## 8. Test Maintenance

*   Tests should be updated whenever functionality changes
*   New features must include corresponding tests
*   Maintain coverage above target thresholds
*   Review and update test documentation quarterly
*   Archive old test reports in `docs/test_reports/archive/`

## 9. Known Issues and Limitations

*   Android UI tests require an emulator or physical device
*   Some integration tests may be flaky due to timing issues
*   Coverage calculation excludes generated code but may include some boilerplate

## 10. Future Improvements

*   Add screenshot testing for UI components
*   Implement visual regression testing
*   Add performance benchmarking tests
*   Integrate mutation testing
*   Add E2E tests for critical user journeys
