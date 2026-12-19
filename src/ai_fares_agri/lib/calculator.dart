class Calc {
  /// كغ/هكتار. الكثافة: نبات/م²، وزن الألف حبة: غرام، النسب بين 0 و100
  static double seedKgPerHa({
    required double plantsPerM2,
    required double thousandSeedWeightG,
    required double germinationPct,
    required double purityPct,
  }) {
    final g = germinationPct / 100, p = purityPct / 100;
    return plantsPerM2 * thousandSeedWeightG * 10 / (g * p) / 1000 * 1;
  }

  /// كغ سماد/هكتار = (الاحتياج - المتوفر) / نسبة العنصر * 100
  static double fertilizerKgPerHa({
    required double needKgPerHa,
    required double soilSuppliedKgPerHa,
    required double nutrientPct,
  }) {
    final net = (needKgPerHa - soilSuppliedKgPerHa).clamp(0, double.infinity);
    return net / nutrientPct * 100;
  }
}
