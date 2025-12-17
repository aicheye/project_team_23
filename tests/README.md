# Tests Directory

This directory contains test-related notes. Project test code and test suites are located in the backend and frontend projects — see the pointers below.

- **Backend tests (Python):** `CampusYap-Backend/tests/` — run with `pytest` from the `CampusYap-Backend` directory.

	```bash
	cd CampusYap-Backend
	pytest
	```

- **Android tests (Frontend):** tests live in `CampusYap/app/src/test/` (unit tests) and `CampusYap/app/src/androidTest/` (instrumentation tests). Run them with Gradle from the `CampusYap` directory:

	```bash
	cd CampusYap
	./gradlew test
	./gradlew connectedAndroidTest
	```

- **Aggregated reports:** some generated reports are stored in `CampusYap/docs/test_reports/` and Android-specific reports are under `CampusYap/app/build/reports/` after a build.
