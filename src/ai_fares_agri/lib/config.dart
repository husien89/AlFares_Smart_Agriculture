class Config {
  // محاكي أندرويد: 10.0.2.2 ، جهاز حقيقي: عنوان IP لحاسوبك مثل 192.168.1.10
  static const apiBase = String.fromEnvironment(
    'API_BASE',
    defaultValue: 'http://10.0.2.2:8000',
  );
}
