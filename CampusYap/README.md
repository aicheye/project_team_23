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

## License
Educational use only.
