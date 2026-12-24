import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';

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
      home: const LoginPage(),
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

  void open(String name) {
    final Widget? page = switch (name) {
      'Weather' => const WeatherPage(),
      'Calculator' => const CalculatorPage(),
      'Farms' => const FarmsPage(),
      'Pest check' => const DiagnosePage(),
      'Reports' => const SummaryPage(),
      _ => null,
    };
    if (page != null) {
      Navigator.push(context, MaterialPageRoute(builder: (_) => page));
      return;
    }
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
            feature('Farms', Icons.landscape),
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
          onTap: () => open(name),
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

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final form = GlobalKey<FormState>();
  bool hidden = true;

  // Demo only: checks the fields, does not verify any account.
  void login() {
    if (!form.currentState!.validate()) return;
    Navigator.pushReplacement(
        context, MaterialPageRoute(builder: (_) => const HomePage()));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [field, card, Color(0xFF5C4A1E)],
          ),
        ),
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: Form(
              key: form,
              child: Column(
                children: [
                  const Icon(Icons.agriculture, size: 80, color: wheat),
                  const Text('AlFares Smart Agriculture',
                      textAlign: TextAlign.center,
                      style: TextStyle(fontSize: 24, color: wheat)),
                  const SizedBox(height: 32),
                  TextFormField(
                    decoration: const InputDecoration(
                        labelText: 'Username or email',
                        prefixIcon: Icon(Icons.person),
                        border: OutlineInputBorder()),
                    validator: (v) => (v ?? '').trim().isEmpty
                        ? 'Enter your username'
                        : null,
                  ),
                  const SizedBox(height: 16),
                  TextFormField(
                    obscureText: hidden,
                    decoration: InputDecoration(
                      labelText: 'Password',
                      prefixIcon: const Icon(Icons.lock),
                      border: const OutlineInputBorder(),
                      suffixIcon: IconButton(
                        icon: Icon(
                            hidden ? Icons.visibility : Icons.visibility_off),
                        onPressed: () => setState(() => hidden = !hidden),
                      ),
                    ),
                    validator: (v) => (v ?? '').length < 6
                        ? 'At least 6 characters'
                        : null,
                  ),
                  const SizedBox(height: 24),
                  SizedBox(
                    width: double.infinity,
                    height: 52,
                    child: FilledButton(
                        onPressed: login, child: const Text('تسجيل الدخول')),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class WeatherPage extends StatefulWidget {
  const WeatherPage({super.key});

  @override
  State<WeatherPage> createState() => _WeatherPageState();
}

class _WeatherPageState extends State<WeatherPage> {
  static const cities = {
    'Damascus': (33.51, 36.29),
    'Aleppo': (36.20, 37.16),
    'Deir ez-Zor': (35.34, 40.14),
    'Hasakah': (36.50, 40.75),
  };
  String city = 'Damascus';
  late Future<Map<String, dynamic>> data = load();

  Future<Map<String, dynamic>> load() async {
    final (lat, lon) = cities[city]!;
    final r = await http
        .get(Uri.parse('https://api.open-meteo.com/v1/forecast'
            '?latitude=$lat&longitude=$lon'
            '&current=temperature_2m,relative_humidity_2m,wind_speed_10m'))
        .timeout(const Duration(seconds: 20));
    if (r.statusCode != 200) throw Exception('HTTP ${r.statusCode}');
    return jsonDecode(r.body)['current'] as Map<String, dynamic>;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Weather')),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          DropdownButton<String>(
            value: city,
            isExpanded: true,
            items: [
              for (final c in cities.keys)
                DropdownMenuItem(value: c, child: Text(c)),
            ],
            onChanged: (c) => setState(() {
              city = c!;
              data = load();
            }),
          ),
          FutureBuilder(
            future: data,
            builder: (context, snap) {
              if (snap.connectionState != ConnectionState.done) {
                return const Center(child: CircularProgressIndicator());
              }
              if (snap.hasError) {
                return FilledButton(
                  onPressed: () => setState(() {
                    data = load();
                  }),
                  child: const Text('Could not load. Try again'),
                );
              }
              final w = snap.data!;
              return Column(
                children: [
                  Text('${w['temperature_2m']} °C',
                      style: const TextStyle(fontSize: 56, color: wheat)),
                  Text('Humidity: ${w['relative_humidity_2m']}%'),
                  Text('Wind: ${w['wind_speed_10m']} km/h'),
                  const SizedBox(height: 16),
                  const Text('Weather data by Open-Meteo.com'),
                ],
              );
            },
          ),
        ],
      ),
    );
  }
}

class CalculatorPage extends StatefulWidget {
  const CalculatorPage({super.key});

  @override
  State<CalculatorPage> createState() => _CalculatorPageState();
}

class _CalculatorPageState extends State<CalculatorPage> {
  final area = TextEditingController();
  final rate = TextEditingController();
  final percent = TextEditingController();
  final price = TextEditingController();
  String result = '';

  @override
  void dispose() {
    for (final c in [area, rate, percent, price]) {
      c.dispose();
    }
    super.dispose();
  }

  void calculate() {
    final a = double.tryParse(area.text);
    final r = double.tryParse(rate.text);
    final p = double.tryParse(percent.text);
    final cost = double.tryParse(price.text) ?? 0;
    setState(() {
      if (a == null || r == null || p == null || a <= 0 || r <= 0 ||
          p <= 0 || p > 100) {
        result = 'Check the numbers';
        return;
      }
      final kg = a * r / (p / 100);
      result = 'Fertilizer: ${kg.toStringAsFixed(1)} kg\n'
          'Cost: ${(kg * cost).toStringAsFixed(0)}';
    });
  }

  Widget input(String label, TextEditingController c) => Padding(
        padding: const EdgeInsets.only(bottom: 12),
        child: TextField(
          controller: c,
          keyboardType: const TextInputType.numberWithOptions(decimal: true),
          decoration: InputDecoration(
              labelText: label, border: const OutlineInputBorder()),
        ),
      );

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Fertilizer calculator')),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          input('Area (dunum)', area),
          input('Nutrient needed (kg per dunum)', rate),
          input('Nutrient in fertilizer (%)', percent),
          input('Price per kg (optional)', price),
          FilledButton(onPressed: calculate, child: const Text('Calculate')),
          const SizedBox(height: 24),
          Text(result,
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 22)),
        ],
      ),
    );
  }
}

Future<dynamic> getJson(String path) async {
  final r = await http.get(Uri.parse('$apiUrl$path')).timeout(apiTimeout);
  if (r.statusCode != 200) throw Exception('HTTP ${r.statusCode}');
  return jsonDecode(utf8.decode(r.bodyBytes));
}

class FarmsPage extends StatefulWidget {
  const FarmsPage({super.key});

  @override
  State<FarmsPage> createState() => _FarmsPageState();
}

class _FarmsPageState extends State<FarmsPage> {
  final name = TextEditingController();
  final region = TextEditingController();
  late Future<dynamic> farms = getJson('/api/v1/farms');
  bool saving = false;

  @override
  void dispose() {
    name.dispose();
    region.dispose();
    super.dispose();
  }

  Future<void> add() async {
    if (name.text.trim().isEmpty || region.text.trim().isEmpty) return;
    setState(() => saving = true);
    var message = 'Farm saved';
    try {
      final r = await http
          .post(Uri.parse('$apiUrl/api/v1/farms'),
              headers: {'Content-Type': 'application/json'},
              body: jsonEncode({
                'name': name.text.trim(),
                'region': region.text.trim(),
              }))
          .timeout(apiTimeout);
      if (r.statusCode != 201) throw Exception('HTTP ${r.statusCode}');
      name.clear();
      region.clear();
    } catch (_) {
      message = 'Could not confirm. Check the list before retrying';
    }
    if (!mounted) return;
    setState(() {
      saving = false;
      farms = getJson('/api/v1/farms');
    });
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Farms')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          TextField(
              controller: name,
              decoration: const InputDecoration(labelText: 'Farm name')),
          TextField(
              controller: region,
              decoration: const InputDecoration(labelText: 'Region')),
          const SizedBox(height: 12),
          FilledButton(
              onPressed: saving ? null : add,
              child: Text(saving ? 'Saving...' : 'Add farm')),
          FutureBuilder(
            future: farms,
            builder: (context, snap) {
              if (snap.connectionState != ConnectionState.done) {
                return const Center(child: CircularProgressIndicator());
              }
              if (snap.hasError) return const Text('Could not load farms');
              return Column(
                children: [
                  for (final f in snap.data as List)
                    ListTile(
                      title: Text('${f['name']}'),
                      subtitle: Text('${f['region']}'),
                    ),
                ],
              );
            },
          ),
        ],
      ),
    );
  }
}

class SummaryPage extends StatelessWidget {
  const SummaryPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Summary')),
      body: FutureBuilder(
        future: getJson('/api/v1/dashboard'),
        builder: (context, snap) {
          if (snap.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snap.hasError) {
            return const Center(child: Text('Could not load the summary'));
          }
          return ListView(
            children: [
              for (final e in (snap.data as Map).entries)
                ListTile(
                  title: Text('${e.key}'.replaceAll('_', ' ')),
                  subtitle: Text('${e.value}'),
                ),
            ],
          );
        },
      ),
    );
  }
}

class DiagnosePage extends StatefulWidget {
  const DiagnosePage({super.key});

  @override
  State<DiagnosePage> createState() => _DiagnosePageState();
}

class _DiagnosePageState extends State<DiagnosePage> {
  bool sending = false;
  String result = '';

  Future<void> send(ImageSource source) async {
    setState(() {
      sending = true;
      result = '';
    });
    var text = '';
    try {
      final photo = await ImagePicker()
          .pickImage(source: source, maxWidth: 1280, imageQuality: 80);
      if (photo != null) {
        final request = http.MultipartRequest(
            'POST', Uri.parse('$apiUrl/api/v1/diagnose'));
        request.files
            .add(await http.MultipartFile.fromPath('file', photo.path));
        final r = await http.Response.fromStream(
                await request.send().timeout(apiTimeout))
            .timeout(apiTimeout);
        if (r.statusCode != 200) throw Exception('HTTP ${r.statusCode}');
        final body = jsonDecode(utf8.decode(r.bodyBytes));
        text = '${body['data']['disease_name']}\n'
            '${body['data']['recommendation']}\n\n'
            'Report: ${body['qr_link']}';
      }
    } catch (e) {
      text = 'Failed: $e';
    }
    if (!mounted) return;
    setState(() {
      sending = false;
      result = text;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Pest check (demo)')),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          const Text('Demo only: no AI analyzes the photo yet. '
              'Do not choose a pesticide based on this.'),
          const SizedBox(height: 16),
          FilledButton.icon(
              onPressed: sending ? null : () => send(ImageSource.camera),
              icon: const Icon(Icons.camera_alt),
              label: const Text('Take photo')),
          OutlinedButton.icon(
              onPressed: sending ? null : () => send(ImageSource.gallery),
            Icons.photo
        
