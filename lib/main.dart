import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

const String apiUrl = 'http://192.168.10.24:8000';

void main() => runApp(const AlfaresApp());

class AlfaresApp extends StatelessWidget {
  const AlfaresApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Al Fares Agri',
      theme: ThemeData(
        colorSchemeSeed: Colors.green,
        useMaterial3: true,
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
  String status = 'Not checked';
  bool loading = false;

  Future<void> checkApi() async {
    setState(() {
      loading = true;
      status = 'Checking...';
    });

    String result;
    try {
      final r = await http
          .get(Uri.parse('$apiUrl/health'))
          .timeout(const Duration(seconds: 15));

      if (r.statusCode == 200) {
        final data = jsonDecode(r.body);
        result = 'OK: $data';
      } else {
        result = 'Server error: ${r.statusCode}';
      }
    } catch (e) {
      result = 'Error: $e';
    }

    if (!mounted) return;
    setState(() {
      status = result;
      loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Al Fares Smart Agriculture')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(status, textAlign: TextAlign.center),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: loading ? null : checkApi,
                child: Text(loading ? 'Loading...' : 'Check API'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
