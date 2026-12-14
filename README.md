# Al-Fares Smart Agriculture

Smart agriculture platform for monitoring and managing farm operations.

## Android app

The Flutter app is in [`mobile/`](mobile/). Install Flutter and Android Studio,
then from that directory run:

```sh
flutter create --platforms=android --org=com.alfaris --project-name=al_fares_agri --no-pub .
flutter pub get
flutter analyze
flutter build apk --release --dart-define=API_BASE_URL=https://your-api.example
```

The APK is written to
`mobile/build/app/outputs/flutter-apk/app-release.apk`. A GitHub Actions
workflow also builds the release APK and uploads it as an artifact.

The app requires a reachable deployment of the FastAPI service. For local
Android emulator testing, the default API address is `http://10.0.2.2:8000`;
debug builds allow HTTP for local development. Release builds should use an
HTTPS API URL. Change the API address in the app's connection settings.

## API

Install the Python project and run the service with:

```sh
python -m pip install -e .
uvicorn al_fares_agri.api.app:app --app-dir src --host 0.0.0.0 --port 8000
```
