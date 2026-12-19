# AlFares Agriculture Android app

This Flutter project uses Flutter 3.47.0 or newer (Dart 3.13 or newer).
The release build runs from this directory in
`../../.github/workflows/flutter_build.yml`.

The Android platform scaffold is generated during CI because this repository
does not check in Android platform files. CI then applies the permissions and
Android `minSdk` settings in `tool/prepare_android.py`. Android 26 is required
by the bundled LiteRT runtime. The app uses app-private storage, so it does not
request broad external-storage permissions.

Firebase packages are included, but a Firebase project configuration is still
needed before push notifications can be used at runtime.
