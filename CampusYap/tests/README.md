# CampusYap Testing Documentation

This directory contains information about testing for the CampusYap project, including both Android app tests and backend tests.

## Overview

The CampusYap project uses comprehensive testing strategies for both frontend (Android) and backend (Python) components.

### Android Testing

**Location:** `app/src/test/` (unit tests) and `app/src/androidTest/` (instrumentation tests)

**Frameworks:**
- JUnit 4 for unit testing
- Mockito for mocking dependencies
- Espresso/Compose Test for UI testing
- Android built-in code coverage reporting

**Current Test Files:**
- `PostRepositoryTest.kt` - Tests for the post repository layer
- `FeedViewModelTest.kt` - Tests for the feed view model
- `ExampleUnitTest.kt` - Example unit test template

### Backend Testing

**Location:** `CampusYap-Backend/tests/`

**Frameworks:**
- pytest for testing
- pytest-cov for coverage reporting
- pytest-html for HTML reports

## Running Tests

### Android Tests

#### Run Unit Tests Only
```bash
cd CampusYap
./gradlew testDebugUnitTest
```

#### Run Tests with HTML Reports and Coverage
```bash
cd CampusYap
./gradlew generateTestReports
```
or
```bash
./gradlew testWithReports
```

This command will:
1. Run all unit tests
2. Generate code coverage reports
3. Copy HTML reports to `docs/android/test-report/`
4. Copy coverage reports to `docs/android/coverage-report/`
5. Copy coverage XML to `docs/android/coverage.xml`

#### Run Instrumentation Tests (requires device/emulator)

The project includes instrumentation tests that exercise full flows and hit a mocked backend via MockWebServer. These tests live in `app/src/androidTest/`.

Run connected instrumentation tests and copy results to the documentation folder:

```bash
cd CampusYap
./gradlew generateInstrumentationReports
```

This will run `connectedDebugAndroidTest` (requires an emulator or connected device) and then copy test results and coverage (if generated) to `docs/test_reports/android_instrumentation/`.

To run both unit tests and instrumentation tests and copy their reports:

```bash
cd CampusYap
./gradlew testWithAllReports
```

Instrumentation tests use `MockWebServer` to stub backend responses and `RetrofitInstance.setBaseUrl(...)` is called by tests to point the app to the mock server. If you need to write more instrumentation tests, follow the existing patterns in `app/src/androidTest/java/com/campusyap/`.

### Backend Tests

```bash
cd CampusYap-Backend
pytest
```

**With HTML and Coverage:**
```bash
pytest --junitxml=../docs/test_reports/backend-junit.xml \
       --html=../docs/test_reports/pytest_report.html \
       --self-contained-html \
       --cov=src \
       --cov-report=html:../docs/test_reports/python/htmlcov \
       --cov-report=xml:../docs/test_reports/python/coverage.xml
```

## Viewing Test Reports

### Android Reports

After running `./gradlew generateTestReports`, open the reports in your browser:

**Test Report:**
```bash
xdg-open docs/android/test-report/index.html
```

**Coverage Report:**
```bash
xdg-open docs/android/coverage-report/index.html
```

Or navigate to:
- Test Report: `file:///path/to/CampusYap/docs/android/test-report/index.html`
- Coverage Report: `file:///path/to/CampusYap/docs/android/coverage-report/index.html`

### Backend Reports

```bash
xdg-open docs/test_reports/pytest_report.html
xdg-open docs/test_reports/python/htmlcov/index.html
```

## Test Coverage Goals

- **Backend:** > 80% code coverage
- **Android:** > 70% code coverage (excluding UI boilerplate)

## Writing New Tests

### Android Unit Tests

1. Create test files in `app/src/test/java/com/campusyap/`
2. Use the same package structure as the main code
3. Name test files with `Test` suffix (e.g., `PostRepositoryTest.kt`)
4. Use JUnit annotations (`@Test`, `@Before`, `@After`)
5. Mock dependencies using Mockito

**Example:**
```kotlin
class MyViewModelTest {
    @Mock
    private lateinit var repository: MyRepository
    
    private lateinit var viewModel: MyViewModel
    
    @Before
    fun setup() {
        MockitoAnnotations.openMocks(this)
        viewModel = MyViewModel(repository)
    }
    
    @Test
    fun `test feature returns expected result`() {
        // Arrange
        val expected = "result"
        `when`(repository.getData()).thenReturn(expected)
        
        // Act
        val actual = viewModel.processData()
        
        // Assert
        assertEquals(expected, actual)
    }
}
```

### Android UI / Instrumentation Tests (new)

1. Create test files in `app/src/androidTest/java/com/campusyap/`
2. Use Compose Test or Espresso
3. Require a device or emulator to run

### Backend Tests

1. Create test files in `CampusYap-Backend/tests/`
2. Use pytest conventions (prefix files with `test_` or suffix with `_test.py`)
3. Use fixtures for common setup

## Continuous Integration

Test reports are automatically generated in CI/CD pipelines and stored in:
- `docs/android/` for Android reports
- `docs/test_reports/` for backend and combined reports

## Troubleshooting

### Android Tests Failing

1. Ensure you're using the correct Java version (17)
2. Clean and rebuild: `./gradlew clean build`
3. Check that all dependencies are properly mocked
4. Verify test resources are in the correct location

### Coverage Reports Not Generating

1. Ensure you run `generateTestReports` task, not just `test`
2. Check that the `docs/android/` directory exists
3. Verify that tests are actually running (not skipped)

### Tests Can't Find Resources

1. Make sure test resources are in `app/src/test/resources/`
2. Enable Android resources in tests (already configured in build.gradle.kts)

## Additional Resources

- [JUnit Documentation](https://junit.org/junit4/)
- [Mockito Documentation](https://site.mockito.org/)
- [Android Testing Guide](https://developer.android.com/training/testing)
- [pytest Documentation](https://docs.pytest.org/)
