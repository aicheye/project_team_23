# Source Overview

This README points to the primary source code locations in the repository and provides quick commands for running and testing each part.

- **Backend (API server):** `CampusYap-Backend/` — Flask application and Python services.

	Quick commands:

	```bash
	cd CampusYap-Backend
	# run tests
	pytest
	# run the app (local/dev)
	FLASK_APP=run.py flask run
	```

- **Frontend (Android app):** `CampusYap/` — Android project built with Gradle.

	Quick commands:

	```bash
	cd CampusYap
	# build the app
	./gradlew assembleDebug
	# run unit tests
	./gradlew test
	```
