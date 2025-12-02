
# Test Reports

This file points to where test reports are stored for the repository and how to view or regenerate them.

**Locations**
- **Project (summarized reports):** `./docs/test_reports/` — contains `coverage.xml`, `junit.xml`, `pytest_report.html` and `htmlcov/`.
- **Backend (Python):** tests live in `CampusYap-Backend/tests/`. Built or archived reports are placed in `./docs/test_reports/python`.
- **Android app (CampusYap):** test outputs are under `CampusYap/app/build/reports/` — unit test reports in the `tests/` subfolders and instrumentation/connected test reports under `androidTests/` or similar paths. Built reports are placed on `.docs/test_reports/android`

**How to view reports**
- Open HTML reports in your browser (Linux):

	`xdg-open ./docs/test_reports/pytest_report.html`

- Open XML/JUnit or coverage files in CI dashboards, IDEs, or tools that consume those formats.

**Regenerate reports**
- Backend (pytest):

	```bash
	cd CampusYap-Backend
	pytest
	```

	(If you want HTML/JUnit outputs use `pytest --junitxml=../docs/test_reports/backend-junit.xml --html=../docs/test_reports/pytest_report.html --self-contained-html` — requires `pytest-html`.)

- Android (Gradle):

	```bash
	cd CampusYap
	./gradlew test        # run unit tests and generate reports
	./gradlew connectedAndroidTest  # run instrumentation tests (device/emulator required)
	```

**Notes**
- The repository keeps a copy of recent reports in `./docs/test_reports/` for quick reference. The Android build produces more detailed reports in `CampusYap/app/build/reports/` after a Gradle build.
- If a report you expect is missing, run the corresponding test command above and check the target `build/reports` or `docs/test_reports/` paths.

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
