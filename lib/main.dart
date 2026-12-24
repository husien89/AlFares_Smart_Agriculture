import 'dart:async';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

const String apiUrl = 'https://alfares-smart-agriculture-4.onrender.com';

// The free server sleeps when idle and needs time to wake up.
const Duration apiTimeout = Duration(seconds: 90);

const Color field = Color(0xFF0F2A1D);
const Color card = Color(0xFF1A3D2B);
const Color leaf = Color(0xFF7BC96F);
const Color wheat = Color(0xFFE5B94E);

void main() => runApp(const AlfaresApp());

class AlfaresApp extends StatelessWidget {
  const AlfaresApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'AlFares Agri',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        scaffoldBackgroundColor: field,
        colorScheme: ColorScheme.fromSeed(
          seedColor: leaf,
          brightness: Brightness.dark,
          surface: field,
        ),
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  static const tabs = ['Home', 'Machines', 'Fields', 'Analytics', 'Settings'];
  int tab = 0;
  bool loading = false;
  bool? online;

  @override
  void initState() {
    super.initState();
    checkApi();
  }

  Future<void> checkApi() async {
    setState(() => loading = true);
    var ok = false;
    try {
      final response =
          await http.get(Uri.parse('$apiUrl/health')).timeout(apiTimeout);
      ok = response.statusCode == 200;
    } catch (_) {
      ok = false;
    }
    if (!mounted) return;
    setState(() {
      online = ok;
      loading = false;
    });
  }

  void soon(String name) {
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text('$name is coming soon')));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: tab == 0
            ? home()
            : Center(child: Text('${tabs[tab]} is coming soon')),
      ),
      bottomNavigationBar: NavigationBar(
        backgroundColor: card,
        selectedIndex: tab,
        onDestinationSelected: (i) => setState(() => tab = i),
        destinations: [
          for (final (i, icon) in [
            Icons.home,
            Icons.agriculture,
            Icons.grass,
            Icons.bar_chart,
            Icons.settings,
          ].indexed)
            NavigationDestination(icon: Icon(icon), label: tabs[i]),
        ],
      ),
    );
  }

  Widget home() {
    final serverText = loading
        ? 'Connecting...'
        : online == true
            ? 'Server online'
            : 'Server offline, tap to retry';

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        const Text('Welcome, AlFares',
            style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold)),
        const SizedBox(height: 8),
        Align(
          alignment: Alignment.centerLeft,
          child: ActionChip(
            avatar: Icon(Icons.circle,
                size: 12, color: online == true ? leaf : wheat),
            label: Text(serverText),
            onPressed: loading ? null : checkApi,
          ),
        ),
        const SizedBox(height: 16),
        panel(
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Smart farm overview (sample data)',
                  style: TextStyle(fontSize: 18)),
              meter('Soil moisture', 0.62),
              meter('Crop health', 0.85),
              meter('Harvest progress', 0.40),
            ],
          ),
        ),
        GridView.count(
          crossAxisCount: 3,
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          mainAxisSpacing: 8,
          crossAxisSpacing: 8,
          children: [
            feature('Pest check', Icons.camera_alt),
            feature('Weather', Icons.cloud),
            feature('Calculator', Icons.calculate),
            feature('Satellite', Icons.satellite_alt),
            feature('Soil', Icons.landscape),
            feature('Reports', Icons.description),
          ],
        ),
        const SizedBox(height: 12),
        machine('Tractor #1'),
        machine('Harvester #2'),
      ],
    );
  }

  Widget panel(Widget child) => Container(
        margin: const EdgeInsets.only(bottom: 12),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: card,
          borderRadius: BorderRadius.circular(16),
        ),
        child: child,
      );

  Widget meter(String label, double value) => Padding(
        padding: const EdgeInsets.only(top: 12),
        child: Column(
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [Text(label), Text('${(value * 100).round()}%')],
            ),
            const SizedBox(height: 4),
            LinearProgressIndicator(
                value: value, minHeight: 8, color: wheat),
          ],
        ),
      );

  Widget feature(String name, IconData icon) => Material(
        color: card,
        borderRadius: BorderRadius.circular(16),
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: () => soon(name),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(icon, size: 32, color: leaf),
              const SizedBox(height: 8),
              Text(name, textAlign: TextAlign.center),
            ],
          ),
        ),
      );

  Widget machine(String name) => panel(
        Row(
          children: [
            const Icon(Icons.agriculture, color: wheat),
            const SizedBox(width: 12),
            Expanded(child: Text(name)),
            const Text('Sample'),
          ],
        ),
      );
}
