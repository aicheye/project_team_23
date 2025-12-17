# CampusYap

CampusYap is an Android app that displays location-based campus posts in real time for Waterloo and Laurier students.

---

## Tech Stack

### Android
- Kotlin
- Jetpack Compose (Material 3)
- ViewModel + StateFlow
- Google Play Services Location
- Material3 Pull-To-Refresh

### Backend
- Python 3
- Flask
- SQLAlchemy
- REST API

---

## System Requirements

### General
- Internet connection
- Git

---

## Android Requirements

- Android Studio (Hedgehog or newer)
- JDK 17
- Android SDK API 26+
- Google Play Services (for location)
- Physical Android device or emulator with Play Store support

---

## Backend Requirements

- Python 3.10+
- pip

---

## Backend Setup (Flask)

### 1. Clone the Repository
```
git clone https://git.uwaterloo.ca/se101-fall2025/projects/project_team_23.git
```

### 2. Create a virtual environment (recommended)
```
python -m venv venv
```

Activate it:
**macOS / Linux**
``` 
source venv/bin/activate
```
**Windows**
```
venv\Scripts\activate
```

---

### 3. Install Python dependencies
```
cd CampusYap-Backend
pip install -r requirements.txt
```

---

### 4. Run the backend server
```
python run.py
```
Backend will run on: `http://127.0.0.1:5000`


---

## Android App Setup

### 1. Open Project
- Open **Android Studio**
- Select **Open**
- Choose the project root

---

### 2. Configure Backend URL

In `CampusYap/app/src/main/java/com/campusyap/data/api/RetrofitInstance.kt`, ensure the base URL is correct.

For emulators, use `10.0.2.2` for localhost.

For physical devices, use your machine's local network IP.

---

### 3. Sync Gradle
- Let Android Studio sync dependencies automatically

---

### 4. Run the App
- Select a device
- Click **Run ▶**
- Grant **Location Permission** when prompted
- **IMPORTANT**: on emulators, location needs to be set manually to around the UWaterloo area via extended controls -> Location

---

## Permissions Required

- `ACCESS_FINE_LOCATION`
- `INTERNET`

If location permission is denied:
- The feed will not load
- An error message is displayed

---

## Environment Variable Configuration

### Backend Environment Variables

The backend uses the following environment variables (optional):

- `FLASK_ENV` - Set to `development` or `production` (default: `production`)
- `DATABASE_URL` - Database connection string (default: SQLite `instance/campusyap.db`)
- `SECRET_KEY` - Flask secret key for sessions (auto-generated if not set)
- `PORT` - Server port (default: `5000`)
- `HOST` - Server host (default: `127.0.0.1`)

Create a `.env` file in `CampusYap-Backend/` directory:
```
FLASK_ENV=development
DATABASE_URL=sqlite:///instance/campusyap.db
SECRET_KEY=your-secret-key-here
PORT=5000
HOST=0.0.0.0
```

### Frontend Configuration

The Android app requires configuration in `RetrofitInstance.kt`:

- `BASE_URL` - Backend API endpoint
  - For emulator: `http://10.0.2.2:5000/`
  - For physical device: `http://<your-local-ip>:5000/`
  - For production: `https://your-backend-domain.com/`

Example:
```kotlin
private const val BASE_URL = "http://10.0.2.2:5000/"
```

---

## Architecture Overview

### System Architecture

CampusYap follows a client-server architecture:

```
┌─────────────────────┐
│   Android Client    │
│  (Kotlin/Compose)   │
└──────────┬──────────┘
           │ HTTP/REST
           │
┌──────────▼──────────┐
│   Flask Backend     │
│   (Python/REST)     │
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│   MySQL Database    │
└─────────────────────┘
```

### Android App Architecture

- **UI Layer**: Jetpack Compose with Material 3 components
- **ViewModel**: Manages UI state using StateFlow
- **Repository**: Data access abstraction layer
- **API Service**: Retrofit for REST API communication
- **Models**: Data classes representing domain entities

### Backend Architecture

- **Flask Application**: RESTful API server
- **Routes**: API endpoints (`/posts`, `/posts/nearby`, etc.)
- **Services**: Business logic layer
- **Models**: SQLAlchemy ORM models
- **Database**: SQLite for data persistence

### Key Features

- **Location-based filtering**: Posts are filtered by geographic proximity
- **Real-time updates**: Pull-to-refresh functionality
- **Rate limiting**: API protection against abuse
- **Upvote/downvote system**: Community engagement features

---

## Troubleshooting

### Backend Issues

**Problem: Backend won't start**
- Ensure Python 3.10+ is installed: `python --version`
- Check all dependencies are installed: `pip install -r requirements.txt`
- Verify no other service is using port 5000: `lsof -i :5000` (macOS/Linux) or `netstat -ano | findstr :5000` (Windows)

**Problem: Database errors**
- Run migrations: `python migrations.py`
- Restart the server

**Problem: CORS errors**
- Ensure Flask-CORS is installed
- Check backend logs for CORS configuration

### Android App Issues

**Problem: App can't connect to backend**
- Verify backend is running: Check `http://127.0.0.1:5000` in browser
- For emulator: Use `10.0.2.2` instead of `localhost` or `127.0.0.1`
- For physical device: Ensure device and computer are on same network
- Check firewall settings aren't blocking port 5000
- Verify BASE_URL in `RetrofitInstance.kt` is correct

**Problem: Location not working**
- Grant location permission in app settings
- For emulator: Set location manually via Extended Controls → Location
- Ensure Google Play Services is available on device/emulator
- Check device location services are enabled

**Problem: No posts showing**
- Ensure location is set within campus boundaries (UWaterloo area)
- Pull down to refresh the feed
- Check backend logs for errors
- Verify backend has posts in database

**Problem: Build/Gradle errors**
- Invalidate caches: File → Invalidate Caches → Invalidate and Restart
- Clean project: Build → Clean Project
- Rebuild project: Build → Rebuild Project
- Check JDK version is 17
- Ensure internet connection for dependency downloads

**Problem: App crashes on startup**
- Check Logcat for error messages
- Verify all permissions are declared in AndroidManifest.xml
- Ensure minimum SDK version is met (API 26+)

### General Tips

- Clear app data/cache if experiencing persistent issues
- Check logs: Backend logs in terminal, Android logs in Logcat
- Ensure all dependencies are up to date
- Try restarting both backend and app

---

## License

Educational use only.
