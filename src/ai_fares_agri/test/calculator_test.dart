import 'package:alfares_agri/calculator.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Calc', () {
    test('calculates seed rate per hectare', () {
      expect(
        Calc.seedKgPerHa(
          plantsPerM2: 100,
          thousandSeedWeightG: 40,
          germinationPct: 100,
          purityPct: 100,
        ),
        40,
      );
    });

    test('calculates fertilizer rate after soil supply', () {
      expect(
        Calc.fertilizerKgPerHa(
          needKgPerHa: 100,
          soilSuppliedKgPerHa: 40,
          nutrientPct: 20,
        ),
        300,
      );
    });
  });
}
