import 'package:flutter/material.dart';
import 'calculator.dart';

class CalculatorPage extends StatefulWidget {
  const CalculatorPage({super.key});
  @override
  State<CalculatorPage> createState() => _CalculatorPageState();
}

class _CalculatorPageState extends State<CalculatorPage> {
  final _controllers = List.generate(8, (_) => TextEditingController());
  String result = '';

  double _value(int i) => double.tryParse(_controllers[i].text) ?? 0;
  @override
  void dispose() {
    for (final controller in _controllers) {
      controller.dispose();
    }
    super.dispose();
  }

  Widget field(int i, String label) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: TextField(
          controller: _controllers[i],
          keyboardType: TextInputType.number,
          decoration: InputDecoration(
              labelText: label, border: const OutlineInputBorder()),
        ),
      );

  void calc() {
    final area = _value(0);
    final germination = _value(3);
    final purity = _value(4);
    final nutrient = _value(7);
    if (!_controllers.every(
          (controller) =>
              double.tryParse(controller.text)?.isFinite ?? true,
        ) ||
        area <= 0 ||
        _value(1) <= 0 ||
        _value(2) <= 0 ||
        _value(5) < 0 ||
        _value(6) < 0 ||
        germination <= 0 ||
        germination > 100 ||
        purity <= 0 ||
        purity > 100 ||
        nutrient <= 0 ||
        nutrient > 100) {
      setState(() => result = 'أدخل قيماً صحيحة');
      return;
    }
    final seed = Calc.seedKgPerHa(
        plantsPerM2: _value(1),
        thousandSeedWeightG: _value(2),
        germinationPct: germination,
        purityPct: purity);
    final fert = Calc.fertilizerKgPerHa(
        needKgPerHa: _value(5),
        soilSuppliedKgPerHa: _value(6),
        nutrientPct: nutrient);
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
