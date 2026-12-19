import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:mobile_scanner/mobile_scanner.dart';

class QrPage extends StatefulWidget {
  const QrPage({super.key});
  @override
  State<QrPage> createState() => _QrPageState();
}

class _QrPageState extends State<QrPage> {
  final controller = MobileScannerController(
    detectionSpeed: DetectionSpeed.noDuplicates,
  );
  final List<String> history = [];
  bool handling = false;

  @override
  void dispose() {
    controller.dispose();
    super.dispose();
  }

  Future<void> onDetect(BarcodeCapture capture) async {
    if (handling) return;
    final value =
        capture.barcodes.isEmpty ? null : capture.barcodes.first.rawValue;
    if (value == null || value.isEmpty) return;
    handling = true;
    await HapticFeedback.mediumImpact();
    if (!mounted) return;
    if (!history.contains(value)) setState(() => history.insert(0, value));
    await showModalBottomSheet(
      context: context,
      builder: (_) => Padding(
        padding: const EdgeInsets.all(20),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          const Text('تمت القراءة', style: TextStyle(fontSize: 18)),
          const SizedBox(height: 12),
          SelectableText(value),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: () {
              Clipboard.setData(ClipboardData(text: value));
              Navigator.pop(context);
            },
            icon: const Icon(Icons.copy),
            label: const Text('نسخ'),
          ),
        ]),
      ),
    );
    if (mounted) handling = false;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('قارئ QR'), actions: [
        IconButton(
            onPressed: () => controller.toggleTorch(),
            icon: const Icon(Icons.flashlight_on)),
        IconButton(
            onPressed: () => controller.switchCamera(),
            icon: const Icon(Icons.cameraswitch)),
      ]),
      body: Column(children: [
        Expanded(
          flex: 3,
          child: MobileScanner(
            controller: controller,
            onDetect: onDetect,
            errorBuilder: (context, error) =>
                Center(child: Text('تعذر فتح الكاميرا: ${error.errorCode.name}')),
          ),
        ),
        Expanded(
          flex: 2,
          child: history.isEmpty
              ? const Center(child: Text('وجّه الكاميرا نحو رمز QR'))
              : ListView.builder(
                  itemCount: history.length,
                  itemBuilder: (_, i) => ListTile(
                    leading: const Icon(Icons.qr_code),
                    title: Text(history[i], maxLines: 2, overflow: TextOverflow.ellipsis),
                  ),
                ),
        ),
      ]),
    );
  }
}
