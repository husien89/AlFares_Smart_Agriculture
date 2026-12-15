import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import 'config.dart';

class Diagnosis {
  final String nameAr, advice;
  final double confidence;
  Diagnosis(this.nameAr, this.advice, this.confidence);
}

class DiagnosisResult {
  final bool certain;
  final List<Diagnosis> items;
  DiagnosisResult(this.certain, this.items);
}

class DiagnosisService {
  static Future<DiagnosisResult> predict(File image) async {
    final req = http.MultipartRequest(
        'POST', Uri.parse('${Config.apiBase}/diagnosis/predict'))
      ..files.add(await http.MultipartFile.fromPath('file', image.path));
    final streamed = await req.send().timeout(const Duration(seconds: 40));
    final res = await http.Response.fromStream(streamed);
    final body = utf8.decode(res.bodyBytes);
    if (res.statusCode != 200) {
      String msg = 'خطأ ${res.statusCode}';
      try {
        msg = jsonDecode(body)['detail'].toString();
      } catch (_) {}
      throw msg;
    }
    final j = jsonDecode(body);
    return DiagnosisResult(
      j['certain'] as bool,
      [
        for (final r in j['results'])
          Diagnosis(r['name_ar'], r['advice'] ?? '',
              (r['confidence'] as num).toDouble()),
      ],
    );
  }
}
