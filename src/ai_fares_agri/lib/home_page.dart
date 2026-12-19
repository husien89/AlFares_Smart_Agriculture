import 'package:flutter/material.dart';
import 'api_health_page.dart';
import 'calculator_page.dart';
import 'qr_page.dart';
import 'weather_page.dart';

class HomePage extends StatelessWidget {
  const HomePage({super.key});

  @override
  Widget build(BuildContext context) {
    final items = <_Item>[
      _Item('حاسبة البذار والسماد', Icons.calculate,
          (_) => const CalculatorPage()),
      _Item('حالة الخادم', Icons.cloud_done, (_) => const ApiHealthPage()),
      _Item('الطقس', Icons.cloud, (_) => const WeatherPage()),
      _Item('الكاميرا', Icons.camera_alt, null),
      _Item('قارئ QR', Icons.qr_code_scanner, (_) => const QrPage()),
      _Item('تشخيص الأمراض', Icons.biotech, null),
      _Item('الأقمار الصناعية', Icons.satellite_alt, null),
      _Item('تقارير PDF', Icons.picture_as_pdf, null),
    ];
    return Scaffold(
      appBar: AppBar(title: const Text('الفارس للزراعة الذكية')),
      body: GridView.count(
        padding: const EdgeInsets.all(16),
        crossAxisCount: 2,
        mainAxisSpacing: 12,
        crossAxisSpacing: 12,
        children: [
          for (final i in items)
            Card(
              child: InkWell(
                onTap: () {
                  if (i.page == null) {
                    ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('قريباً')));
                  } else {
                    Navigator.push(
                      context,
                      MaterialPageRoute<void>(builder: i.page!),
                    );
                  }
                },
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(i.icon, size: 48),
                    const SizedBox(height: 8),
                    Text(i.title, textAlign: TextAlign.center),
                  ],
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _Item {
  final String title;
  final IconData icon;
  final WidgetBuilder? page;
  _Item(this.title, this.icon, this.page);
}
