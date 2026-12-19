import 'package:alfares_agri/main.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('home screen loads', (tester) async {
    await tester.pumpWidget(const AlfaresApp());

    expect(find.text('الفارس للزراعة الذكية'), findsOneWidget);
  });
}
