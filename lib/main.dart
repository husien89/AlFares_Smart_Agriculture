import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'home_page.dart';

void main() => runApp(const ProviderScope(child: AlFaresApp()));

class AlFaresApp extends StatelessWidget {
  const AlFaresApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'الفارس للزراعة الذكية',
      debugShowCheckedModeBanner: false,
      locale: const Locale('ar'),
      supportedLocales: const [Locale('ar')],
      localizationsDelegates: const [
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      theme: ThemeData(
        colorSchemeSeed: Colors.green,
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}
