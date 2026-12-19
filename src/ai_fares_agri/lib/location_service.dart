import 'package:geolocator/geolocator.dart';

class LocationService {
  static Future<Position> current() async {
    if (!await Geolocator.isLocationServiceEnabled()) {
      throw Exception('خدمة الموقع (GPS) مغلقة، فعّلها من الإعدادات');
    }
    var perm = await Geolocator.checkPermission();
    if (perm == LocationPermission.denied) {
      perm = await Geolocator.requestPermission();
    }
    if (perm == LocationPermission.denied) {
      throw Exception('تم رفض إذن الموقع');
    }
    if (perm == LocationPermission.deniedForever) {
      throw Exception('الإذن مرفوض نهائياً، فعّله من إعدادات التطبيق');
    }
    return Geolocator.getCurrentPosition(
      locationSettings:
          const LocationSettings(accuracy: LocationAccuracy.high),
    );
  }
}
