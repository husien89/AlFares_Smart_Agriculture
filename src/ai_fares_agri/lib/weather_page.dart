import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'location_service.dart';
import 'weather_service.dart';

class WeatherPage extends StatefulWidget {
  const WeatherPage({super.key});
  @override
  State<WeatherPage> createState() => _WeatherPageState();
}

class _WeatherPageState extends State<WeatherPage> {
  WeatherData? data;
  Position? pos;
  String? error;
  bool loading = true;

  @override
  void initState() {
    super.initState();
    load();
  }

  Future<void> load() async {
    setState(() {
      loading = true;
      error = null;
    });
    try {
      pos = await LocationService.current();
      data = await WeatherService.fetch(pos!.latitude, pos!.longitude);
    } catch (e) {
      error = e.toString();
    }
    if (mounted) setState(() => loading = false);
  }

  static const _days = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد'];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('الطقس والموقع'), actions: [
        IconButton(onPressed: load, icon: const Icon(Icons.refresh)),
      ]),
      body: loading
          ? const Center(child: CircularProgressIndicator())
          : error != null
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(mainAxisSize: MainAxisSize.min, children: [
                      Text(error!, textAlign: TextAlign.center),
                      const SizedBox(height: 12),
                      FilledButton(onPressed: load, child: const Text('إعادة المحاولة')),
                    ]),
                  ),
                )
              : _body(context),
    );
  }

  Widget _body(BuildContext context) {
    final w = data!;
    return ListView(padding: const EdgeInsets.all(16), children: [
      Card(
        child: ListTile(
          leading: const Icon(Icons.my_location),
          title: Text('${pos!.latitude.toStringAsFixed(4)}, ${pos!.longitude.toStringAsFixed(4)}'),
          subtitle: const Text('موقعك الحالي'),
        ),
      ),
      Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(children: [
            Text('${w.temp.toStringAsFixed(1)}°م',
                style: Theme.of(context).textTheme.displayMedium),
            Text(WeatherService.describe(w.code)),
            const SizedBox(height: 8),
            Text('الرطوبة ${w.humidity.toStringAsFixed(0)}%  |  الرياح ${w.wind.toStringAsFixed(0)} كم/س  |  الهطول ${w.precipitation} مم'),
          ]),
        ),
      ),
      Card(
        color: Colors.green.shade50,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Text(WeatherService.adviceFor(w)),
        ),
      ),
      const SizedBox(height: 8),
      Text('توقعات 7 أيام', style: Theme.of(context).textTheme.titleMedium),
      for (final d in w.days)
        Card(
          child: ListTile(
            title: Text('${_days[d.date.weekday - 1]}  ${d.date.month}/${d.date.day}'),
            subtitle: Text('${WeatherService.describe(d.code)}  •  مطر ${d.rain.toStringAsFixed(1)} مم  •  ET₀ ${d.et0.toStringAsFixed(1)}'),
            trailing: Text('${d.tMax.toStringAsFixed(0)}° / ${d.tMin.toStringAsFixed(0)}°'),
          ),
        ),
    ]);
  }
}
