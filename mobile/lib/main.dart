import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:material_ui/material_ui.dart';

const _defaultApiUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://10.0.2.2:8000',
);

void main() {
  runApp(const AlFaresApp());
}

class AlFaresApp extends StatelessWidget {
  const AlFaresApp({super.key});

  @override
  Widget build(BuildContext context) {
    const green = Color(0xFF246B45);
    return MaterialApp(
      title: 'الفارس للزراعة الذكية',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: green),
        useMaterial3: true,
        scaffoldBackgroundColor: const Color(0xFFF6F8F5),
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFFF6F8F5),
          foregroundColor: Color(0xFF173C2A),
          centerTitle: false,
        ),
      ),
      home: const Directionality(
        textDirection: TextDirection.rtl,
        child: DashboardPage(),
      ),
    );
  }
}

class ApiClient {
  ApiClient(this.baseUrl);

  final String baseUrl;
  final HttpClient _client = HttpClient()..connectionTimeout = const Duration(seconds: 8);

  Uri _uri(String path) {
    final normalized = baseUrl.trim().replaceFirst(RegExp(r'/+$'), '');
    return Uri.parse('$normalized$path');
  }

  Future<dynamic> _request(String method, String path, {Object? body}) async {
    final request = await _client.openUrl(method, _uri(path)).timeout(
          const Duration(seconds: 12),
        );
    request.headers.set(HttpHeaders.acceptHeader, 'application/json');
    if (body != null) {
      request.headers.contentType = ContentType.json;
      request.write(jsonEncode(body));
    }

    final response = await request.close().timeout(const Duration(seconds: 12));
    final content = await utf8.decoder.bind(response).join();
    dynamic data;
    if (content.isNotEmpty) {
      data = jsonDecode(content);
    }

    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = data is Map<String, dynamic> ? data['detail'] : null;
      throw ApiException(
        detail?.toString() ?? 'تعذر إكمال الطلب (${response.statusCode})',
      );
    }
    return data;
  }

  Future<Map<String, dynamic>> getDashboard() async {
    final data = await _request('GET', '/api/v1/dashboard');
    return Map<String, dynamic>.from(data as Map);
  }

  Future<List<Map<String, dynamic>>> getFarms() async {
    final data = await _request('GET', '/api/v1/farms') as List<dynamic>;
    return data.map((item) => Map<String, dynamic>.from(item as Map)).toList();
  }

  Future<void> createFarm({
    required String name,
    required String region,
    String? ownerName,
    String? village,
  }) async {
    await _request(
      'POST',
      '/api/v1/farms',
      body: {
        'name': name,
        'region': region,
        if (ownerName != null && ownerName.isNotEmpty) 'owner_name': ownerName,
        if (village != null && village.isNotEmpty) 'village': village,
      },
    );
  }

  void close() => _client.close(force: true);
}

class ApiException implements Exception {
  const ApiException(this.message);

  final String message;

  @override
  String toString() => message;
}

class DashboardPage extends StatefulWidget {
  const DashboardPage({super.key});

  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  late String _apiUrl;
  late ApiClient _api;
  Map<String, dynamic> _summary = {};
  List<Map<String, dynamic>> _farms = [];
  String? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _apiUrl = _defaultApiUrl;
    _api = ApiClient(_apiUrl);
    _refresh();
  }

  @override
  void dispose() {
    _api.close();
    super.dispose();
  }

  Future<void> _refresh() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final results = await Future.wait([_api.getDashboard(), _api.getFarms()]);
      if (!mounted) return;
      setState(() {
        _summary = results[0] as Map<String, dynamic>;
        _farms = results[1] as List<Map<String, dynamic>>;
        _loading = false;
      });
    } on SocketException {
      _showError('تعذر الاتصال بالخادم. تحقق من رابط API واتصال الإنترنت.');
    } on TimeoutException {
      _showError('انتهت مهلة الاتصال بالخادم.');
    } on FormatException {
      _showError('استجابة الخادم غير صالحة.');
    } on ApiException catch (error) {
      _showError(error.message);
    } on Exception catch (error) {
      _showError('حدث خطأ أثناء تحميل البيانات: $error');
    }
  }

  void _showError(String message) {
    if (!mounted) return;
    setState(() {
      _error = message;
      _loading = false;
    });
  }

  Future<void> _showApiSettings() async {
    final controller = TextEditingController(text: _apiUrl);
    final url = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('إعداد الاتصال'),
        content: TextField(
          controller: controller,
          keyboardType: TextInputType.url,
          textDirection: TextDirection.ltr,
          decoration: const InputDecoration(
            labelText: 'رابط الخادم',
            hintText: 'https://example.com',
            helperText: 'أدخل عنوان FastAPI دون مسار إضافي.',
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('إلغاء'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, controller.text.trim()),
            child: const Text('اتصال'),
          ),
        ],
      ),
    );
    controller.dispose();

    if (url == null || url.isEmpty || !mounted) return;
    final parsed = Uri.tryParse(url);
    if (parsed == null ||
        !parsed.hasAuthority ||
        (parsed.scheme != 'http' && parsed.scheme != 'https')) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('أدخل رابطاً صحيحاً يبدأ بـ http أو https.')),
      );
      return;
    }
    _api.close();
    setState(() {
      _apiUrl = url;
      _api = ApiClient(url);
    });
    await _refresh();
  }

  Future<void> _showCreateFarm() async {
    final name = TextEditingController();
    final region = TextEditingController();
    final owner = TextEditingController();
    final village = TextEditingController();
    final formKey = GlobalKey<FormState>();

    final values = await showDialog<List<String>>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('إضافة مزرعة'),
        content: Form(
          key: formKey,
          child: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                _formField(name, 'اسم المزرعة', required: true),
                const SizedBox(height: 12),
                _formField(region, 'المنطقة', required: true),
                const SizedBox(height: 12),
                _formField(owner, 'اسم المالك'),
                const SizedBox(height: 12),
                _formField(village, 'القرية'),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('إلغاء'),
          ),
          FilledButton(
            onPressed: () {
              if (!formKey.currentState!.validate()) return;
              Navigator.pop(context, [
                name.text.trim(),
                region.text.trim(),
                owner.text.trim(),
                village.text.trim(),
              ]);
            },
            child: const Text('حفظ'),
          ),
        ],
      ),
    );
    name.dispose();
    region.dispose();
    owner.dispose();
    village.dispose();

    if (values == null) return;
    try {
      await _api.createFarm(
        name: values[0],
        region: values[1],
        ownerName: values[2],
        village: values[3],
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('تمت إضافة المزرعة بنجاح.')),
      );
      await _refresh();
    } on SocketException {
      _showError('تعذر الاتصال بالخادم. تحقق من رابط API واتصال الإنترنت.');
    } on TimeoutException {
      _showError('انتهت مهلة الاتصال بالخادم.');
    } on ApiException catch (error) {
      _showError(error.message);
    } on Exception catch (error) {
      _showError('تعذر حفظ المزرعة: $error');
    }
  }

  Widget _formField(
    TextEditingController controller,
    String label, {
    bool required = false,
  }) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(labelText: label),
      validator: required
          ? (value) => value == null || value.trim().isEmpty ? 'هذا الحقل مطلوب' : null
          : null,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('الفارس', style: TextStyle(fontWeight: FontWeight.bold)),
            Text('للزراعة الذكية', style: TextStyle(fontSize: 12)),
          ],
        ),
        actions: [
          IconButton(
            tooltip: 'إعداد الاتصال',
            onPressed: _showApiSettings,
            icon: const Icon(Icons.settings_outlined),
          ),
          IconButton(
            tooltip: 'تحديث',
            onPressed: _loading ? null : _refresh,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _showCreateFarm,
        icon: const Icon(Icons.add),
        label: const Text('إضافة مزرعة'),
      ),
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: _refresh,
          child: ListView(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 96),
            children: [
              _buildWelcomeCard(),
              const SizedBox(height: 20),
              const Text(
                'ملخص المزرعة',
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 12),
              if (_loading && _summary.isEmpty)
                const Padding(
                  padding: EdgeInsets.all(28),
                  child: Center(child: CircularProgressIndicator()),
                )
              else
                _buildSummaryGrid(),
              if (_error != null) ...[
                const SizedBox(height: 12),
                _buildErrorCard(),
              ],
              const SizedBox(height: 24),
              Row(
                children: [
                  const Expanded(
                    child: Text(
                      'المزارع',
                      style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                    ),
                  ),
                  Text('${_farms.length} مزرعة', style: const TextStyle(color: Colors.black54)),
                ],
              ),
              const SizedBox(height: 12),
              if (!_loading && _farms.isEmpty && _error == null)
                _buildEmptyState()
              else
                ..._farms.map(_buildFarmCard),
              if (_loading && _farms.isNotEmpty)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 8),
                  child: Center(child: LinearProgressIndicator()),
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildWelcomeCard() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        gradient: const LinearGradient(
          colors: [Color(0xFF246B45), Color(0xFF39835B)],
          begin: Alignment.topRight,
          end: Alignment.bottomLeft,
        ),
      ),
      child: const Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'مرحباً بك',
                  style: TextStyle(color: Colors.white70, fontSize: 14),
                ),
                SizedBox(height: 6),
                Text(
                  'إدارة زراعتك،\nبخطوات أذكى',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 23,
                    height: 1.3,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ),
          Icon(Icons.agriculture_outlined, color: Colors.white, size: 60),
        ],
      ),
    );
  }

  Widget _buildSummaryGrid() {
    final items = <({String label, String key, String unit, IconData icon})>[
      (label: 'المزارع', key: 'farms', unit: '', icon: Icons.agriculture_outlined),
      (label: 'الحقول', key: 'fields', unit: '', icon: Icons.landscape_outlined),
      (label: 'المساحة', key: 'area_ha', unit: 'هكتار', icon: Icons.square_foot_outlined),
      (label: 'المواسم', key: 'seasons', unit: '', icon: Icons.calendar_month_outlined),
    ];
    return GridView.count(
      crossAxisCount: 2,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      mainAxisSpacing: 10,
      crossAxisSpacing: 10,
      childAspectRatio: 1.65,
      children: items.map((item) {
        final value = _summary[item.key];
        final display = value is num && item.key == 'area_ha'
            ? value.toStringAsFixed(value % 1 == 0 ? 0 : 1)
            : (value ?? '—').toString();
        return Card(
          elevation: 0,
          color: Colors.white,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Icon(item.icon, color: const Color(0xFF39835B)),
                Row(
                  children: [
                    Text(display, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                    if (item.unit.isNotEmpty) ...[
                      const SizedBox(width: 4),
                      Text(item.unit, style: const TextStyle(fontSize: 11, color: Colors.black54)),
                    ],
                    const Spacer(),
                    Flexible(
                      child: Text(
                        item.label,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(color: Colors.black54),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      }).toList(),
    );
  }

  Widget _buildFarmCard(Map<String, dynamic> farm) {
    final subtitle = [farm['region'], farm['village']]
        .whereType<String>()
        .where((part) => part.isNotEmpty)
        .join(' • ');
    return Card(
      elevation: 0,
      color: Colors.white,
      margin: const EdgeInsets.only(bottom: 8),
      child: ListTile(
        leading: const CircleAvatar(
          backgroundColor: Color(0xFFE7F1E9),
          child: Icon(Icons.agriculture_outlined, color: Color(0xFF246B45)),
        ),
        title: Text(farm['name']?.toString() ?? 'مزرعة'),
        subtitle: Text(subtitle.isEmpty ? 'لا توجد تفاصيل للموقع' : subtitle),
        trailing: const Icon(Icons.chevron_left),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Card(
      elevation: 0,
      color: Colors.white,
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            const Icon(Icons.agriculture_outlined, size: 42, color: Color(0xFF78A887)),
            const SizedBox(height: 8),
            const Text('لا توجد مزارع مسجلة بعد'),
            const SizedBox(height: 4),
            Text(
              'أضف مزرعتك للبدء.',
              style: TextStyle(color: Colors.grey.shade600),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildErrorCard() {
    return Card(
      elevation: 0,
      color: const Color(0xFFFFF1EF),
      child: ListTile(
        leading: const Icon(Icons.wifi_off_outlined, color: Color(0xFFAD3F32)),
        title: Text(_error!, style: const TextStyle(color: Color(0xFF812D23))),
        trailing: IconButton(
          tooltip: 'إعادة المحاولة',
          onPressed: _refresh,
          icon: const Icon(Icons.refresh),
        ),
      ),
    );
  }
}
