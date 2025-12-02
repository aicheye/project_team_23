# Test Reports

This file points to where test reports are stored for the repository and how to view or regenerate them.

## Locations

- **Project (summarized reports):** `./docs/test_reports/` — contains `coverage.xml`, `junit.xml`, `pytest_report.html` and `htmlcov/`.
- **Backend (Python):** tests live in `CampusYap-Backend/tests/`. Built or archived reports are placed in `./docs/test_reports/python`.
- **Android app (CampusYap):** 
  - **Automatic reports:** `./docs/android/` — contains HTML test reports and coverage reports generated automatically
  - **Build reports:** `CampusYap/app/build/reports/` — raw build output (unit test reports in `tests/` subfolders and instrumentation/connected test reports)
  - **Note:** The Android reports in `./docs/android/` DO NOT contain instrumentation test reports, only unit test reports (their coverage only represents logic tests).

## How to View Reports

### Android Reports (HTML)

After generating reports (see below), open them in your browser:

**Test Report:**
```bash
xdg-open ./docs/android/test-report/index.html
```

**Coverage Report:**
```bash
xdg-open ./docs/android/coverage-report/index.html
```

### Backend Reports (HTML)

```bash
xdg-open ./docs/test_reports/pytest_report.html
xdg-open ./docs/test_reports/python/htmlcov/index.html
```

### XML Reports

Open XML/JUnit or coverage files in CI dashboards, IDEs, or tools that consume those formats:
- Android coverage XML: `./docs/android/coverage.xml`
- Python coverage XML: `./docs/test_reports/python/coverage.xml`

## Regenerate Reports

### Android (Gradle)

**Automated HTML + Coverage Reports (Recommended):**
```bash
cd CampusYap
./gradlew generateTestReports
```
or
```bash
./gradlew testWithReports
```

This command will:
1. Run all unit tests (`testDebugUnitTest`)
2. Generate code coverage reports
3. Copy HTML test reports to `docs/android/test-report/`
4. Copy HTML coverage reports to `docs/android/coverage-report/`
5. Copy coverage XML to `docs/android/coverage.xml`
6. Display file paths for easy viewing

**Manual test execution:**
```bash
cd CampusYap
./gradlew testDebugUnitTest  # run unit tests only
./gradlew connectedAndroidTest  # run instrumentation tests (device/emulator required)
```

### Backend (pytest)

**Basic test execution:**
```bash
cd CampusYap-Backend
pytest
```

**With HTML/JUnit outputs:**
```bash
pytest --junitxml=../docs/test_reports/backend-junit.xml \
       --html=../docs/test_reports/pytest_report.html \
       --self-contained-html \
       --cov=src \
       --cov-report=html:../docs/test_reports/python/htmlcov \
       --cov-report=xml:../docs/test_reports/python/coverage.xml
```
(requires `pytest-html` and `pytest-cov`)

## Notes

- The repository keeps a copy of recent reports in `./docs/test_reports/` and `./docs/android/` for quick reference.
- The Android build produces more detailed reports in `CampusYap/app/build/reports/` after a Gradle build, which are then copied to the docs directory.
- If a report you expect is missing, run the corresponding test command above and check the target `build/reports` or `docs/` paths.
- For detailed testing information, see `tests/README.md`

---

## Latest Python test run (summary)

Location: `CampusYap/docs/test_reports/python/`

- Coverage: **80%**
- Tests: **21** passed, **0** failed
- Coverage breakdown (top-level files):
	- `src/app.py` — 79%
	- `src/config.py` — 100%
	- `src/models.py` — 94%
	- `src/routes.py` — 71%
	- `src/services.py` — 82%

- Reports generated:
	- JUnit XML: `CampusYap/docs/test_reports/python/junit.xml`
	- Coverage XML (cobertura): `CampusYap/docs/test_reports/python/coverage.xml`
	- Coverage HTML: `CampusYap/docs/test_reports/python/htmlcov/` (open `index.html`)
	- Pytest HTML report: `CampusYap/docs/test_reports/python/pytest_report.html`

Quick view (open locally):

```bash
xdg-open CampusYap/docs/test_reports/python/pytest_report.html
xdg-open CampusYap/docs/test_reports/python/htmlcov/index.html
```

---

## Latest Android test run (summary)

Location: `CampusYap/docs/android/`

- Coverage: **14%** (unit tests only, excludes instrumentation tests)
- Tests: **20** passed, **0** failed
- Coverage breakdown (modules):
	- `com.campusyap.ui.verification` — 10%
    - `com.campusyap.ui.feed` — 19%
    - `com.campusyap.ui.theme` — 0%
    - `com.campusyap.data.preferences` — 6%
    - `com.campusyap.data.api` — 0%
    - `com.campusyap.data.repository` — 97%
    - `com.campusyap.data.model` — 73%
    - `com.campusyap.utils` — 88%

- Reports generated:
    - HTML Test Report: `CampusYap/docs/android/test-report/` (open `index.html`)
	- HTML Coverage Report: `CampusYap/docs/android/coverage-report/` (open `index.html`)
	- Coverage XML: `CampusYap/docs/android/coverage.xml`

### Instrumentation (connected) Android Reports

- Reports generated for instrumentation tests are copied to `docs/test_reports/android_instrumentation/`.
  - Test results: `docs/test_reports/android_instrumentation/test-results/` (contains connected device folders and JUnit XMLs)
  - Coverage HTML: `docs/test_reports/android_instrumentation/coverage-report/index.html` (if AGP generated coverage)
  - Coverage XML: `docs/test_reports/android_instrumentation/coverage.xml`

To run unit tests and generate their reports (unchanged):
```bash
cd CampusYap
./gradlew generateTestReports
```

To run instrumentation tests on a connected device/emulator and copy instrumentation reports:
```bash
cd CampusYap
./gradlew generateInstrumentationReports
```

To run both unit + instrumentation test runs (requires a connected device/emulator):
```bash
cd CampusYap
./gradlew testWithAllReports
```

Note: instrumentation tests require an emulator or device. If coverage HTML is not generated for the instrumentation run your AGP version may not expose the coverage task; check the Gradle output for paths under `build/reports/coverage/connected`.
