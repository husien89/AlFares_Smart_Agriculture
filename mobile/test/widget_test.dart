import 'package:al_fares_agri/main.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('shows the Arabic app header', (tester) async {
    await tester.pumpWidget(const AlFaresApp());

    expect(find.text('الفارس'), findsOneWidget);
    expect(find.text('للزراعة الذكية'), findsOneWidget);
    expect(find.text('إضافة مزرعة'), findsOneWidget);
  });
}
