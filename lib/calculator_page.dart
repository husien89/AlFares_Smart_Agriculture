import 'package:flutter/material.dart';
import 'calculator.dart';

class CalculatorPage extends StatefulWidget {
  const CalculatorPage({super.key});
  @override
  State<CalculatorPage> createState() => _CalculatorPageState();
}

class _CalculatorPageState extends State<CalculatorPage> {
  final c = List.generate(8, (_) => TextEditingController());
  String result = '';

  double v(int i) => double.tryParse(c[i].text) ?? 0;

  Widget field(int i, String label) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: TextField(
          controller: c[i],
          keyboardType: TextInputType.number,
          decoration: InputDecoration(
              labelText: label, border: const OutlineInputBorder()),
        ),
      );

  void calc() {
    final area = v(0);
    if (v(3) <= 0 || v(4) <= 0 || v(7) <= 0) {
      setState(() => result = 'أدخل قيماً صحيحة');
      return;
    }
    final seed = Calc.seedKgPerHa(
        plantsPerM2: v(1),
        thousandSeedWeightG: v(2),
        germinationPct: v(3),
        purityPct: v(4));
    final fert = Calc.fertilizerKgPerHa(
        needKgPerHa: v(5), soilSuppliedKgPerHa: v(6), nutrientPct: v(7));
    setState(() => result =
        'البذار: ${seed.toStringAsFixed(1)} كغ/هكتار '
        '(الإجمالي ${(seed * area).toStringAsFixed(1)} كغ)\n'
        'السماد: ${fert.toStringAsFixed(1)} كغ/هكتار '
        '(الإجمالي ${(fert * area).toStringAsFixed(1)} كغ)');
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('حاسبة البذار والسماد')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        field(0, 'المساحة (هكتار)'),
        field(1, 'الكثافة المستهدفة (نبات/م²)'),
        field(2, 'وزن الألف حبة (غ)'),
        field(3, 'نسبة الإنبات %'),
        field(4, 'نسبة النقاوة %'),
        field(5, 'احتياج المحصول من العنصر (كغ/هكتار)'),
        field(6, 'المتوفر في التربة (كغ/هكتار)'),
        field(7, 'نسبة العنصر في السماد %'),
        const SizedBox(height: 12),
        FilledButton(onPressed: calc, child: const Text('احسب')),
        const SizedBox(height: 16),
        Text(result, style: Theme.of(context).textTheme.titleMedium),
      ]),
    );
  }
}
