import 'dart:convert';
import 'package:http/http.dart' as http;

class DayForecast {
  final DateTime date;
  final double tMax, tMin, rain, et0, windMax;
  final int code;
  DayForecast(this.date, this.tMax, this.tMin, this.rain, this.et0,
      this.windMax, this.code);
}

class WeatherData {
  final double temp, humidity, wind, precipitation;
  final int code;
  final List<DayForecast> days;
  WeatherData(this.temp, this.humidity, this.wind, this.precipitation,
      this.code, this.days);
}

class WeatherService {
  static Future<WeatherData> fetch(double lat, double lon) async {
    final uri = Uri.https('api.open-meteo.com', '/v1/forecast', {
      'latitude': '$lat',
      'longitude': '$lon',
      'current':
          'temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code',
      'daily':
          'weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,et0_fao_evapotranspiration,wind_speed_10m_max',
      'timezone': 'auto',
      'forecast_days': '7',
    });
    final r = await http.get(uri).timeout(const Duration(seconds: 15));
    if (r.statusCode != 200) {
      throw Exception('تعذر جلب الطقس (${r.statusCode})');
    }
    final j = jsonDecode(r.body) as Map<String, dynamic>;
    final c = j['current'];
    final d = j['daily'];
    double n(dynamic x) => (x ?? 0).toDouble();
    final days = <DayForecast>[
      for (var i = 0; i < (d['time'] as List).length; i++)
        DayForecast(
          DateTime.parse(d['time'][i]),
          n(d['temperature_2m_max'][i]),
          n(d['temperature_2m_min'][i]),
          n(d['precipitation_sum'][i]),
          n(d['et0_fao_evapotranspiration'][i]),
          n(d['wind_speed_10m_max'][i]),
          (d['weather_code'][i] ?? 0) as int,
        ),
    ];
    return WeatherData(
      n(c['temperature_2m']),
      n(c['relative_humidity_2m']),
      n(c['wind_speed_10m']),
      n(c['precipitation']),
      (c['weather_code'] ?? 0) as int,
      days,
    );
  }

  static String describe(int code) {
    if (code == 0) return 'صافٍ';
    if (code <= 3) return 'غائم جزئياً';
    if (code == 45 || code == 48) return 'ضباب';
    if (code >= 51 && code <= 57) return 'رذاذ';
    if (code >= 61 && code <= 67) return 'مطر';
    if (code >= 71 && code <= 77) return 'ثلج';
    if (code >= 80 && code <= 82) return 'زخات مطر';
    if (code >= 95) return 'عاصفة رعدية';
    return 'غير معروف';
  }

  static String adviceFor(WeatherData w) {
    final today = w.days.first;
    final tips = <String>[];
    if (today.tMin <= 2) tips.add('خطر صقيع، احمِ الشتلات');
    if (today.tMax >= 38) tips.add('حرارة عالية، زد الريّ وتجنب الرش وقت الظهيرة');
    if (today.windMax >= 25) tips.add('رياح قوية، أجّل الرش');
    if (today.rain >= 5) tips.add('أمطار متوقعة، أجّل الريّ والتسميد');
    if (today.rain < 1 && today.et0 > 0) {
      tips.add('احتياج الريّ التقريبي اليوم ${today.et0.toStringAsFixed(1)} مم (= لتر/م²)');
    }
    return tips.isEmpty ? 'الظروف مناسبة للعمل الحقلي' : tips.join('\n');
  }
}
