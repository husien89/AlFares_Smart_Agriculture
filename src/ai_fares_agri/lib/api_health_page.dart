import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import 'config.dart';

class ApiHealthPage extends StatefulWidget {
  const ApiHealthPage({super.key});

  @override
  State<ApiHealthPage> createState() => _ApiHealthPageState();
}

class _ApiHealthPageState extends State<ApiHealthPage> {
  String _status = 'لم يتم الفحص';
  bool _loading = false;

  Future<void> _checkApi() async {
    setState(() {
      _loading = true;
      _status = 'جارٍ الفحص...';
    });

    String result;
    try {
      final response = await http
          .get(Uri.parse('${Config.apiBase}/health'))
          .timeout(const Duration(seconds: 15));
      result = response.statusCode == 200
          ? 'يعمل الخادم: ${jsonDecode(response.body)}'
          : 'خطأ الخادم: ${response.statusCode}';
    } catch (error) {
      result = 'تعذر الاتصال: $error';
    }

    if (!mounted) return;
    setState(() {
      _status = result;
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('حالة الخادم')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(_status, textAlign: TextAlign.center),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: _loading ? null : _checkApi,
                child: Text(_loading ? 'جارٍ الفحص...' : 'فحص الاتصال'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
