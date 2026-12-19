import 'dart:io';
import 'package:image_picker/image_picker.dart';
import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';

class PhotoService {
  static final _picker = ImagePicker();

  static Future<File?> pick(ImageSource source) async {
    final x = await _picker.pickImage(
      source: source,
      maxWidth: 1600,
      imageQuality: 85,
    );
    if (x == null) return null;
    final dir = Directory(p.join((await getApplicationDocumentsDirectory()).path, 'photos'));
    await dir.create(recursive: true);
    final name = 'img_${DateTime.now().millisecondsSinceEpoch}.jpg';
    return File(x.path).copy(p.join(dir.path, name));
  }

  static Future<List<File>> all() async {
    final dir = Directory(p.join((await getApplicationDocumentsDirectory()).path, 'photos'));
    if (!await dir.exists()) return [];
    final files = dir.listSync().whereType<File>().toList()
      ..sort((a, b) => b.path.compareTo(a.path));
    return files;
  }

  static Future<void> delete(File f) async {
    await f.delete();
  }
}
