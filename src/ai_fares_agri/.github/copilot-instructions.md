# Copilot instructions

- Keep Flutter UI in `lib/*_page.dart` and shared navigation in `lib/home_page.dart`.
- Keep API, device, and platform access in `lib/*_service.dart`; pure calculations belong in `lib/calculator.dart`.
- Follow the layer boundaries in `analyzer.yaml`; do not import presentation code from a service or domain file.
- Dispose controllers and subscriptions, and check `mounted` before using widget state after an `await`.
- Use the Dart Sentinel MCP tools (`get_architecture`, `check_import`, `analyze_file`) when available; run `flutter analyze` and relevant tests after edits.
- Do not commit credentials, Firebase configuration, model files, or generated platform files unless explicitly requested.
