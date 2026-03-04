import 'dart:convert';
import 'package:http/http.dart' as http;

class ChatService {
  // ✅ Fast API bot through Django Proxy
  final String _baseUrl = 'http://127.0.0.1:8000/api/chatbot/';

  // Send message to FastAPI backend
  Future<Map<String, dynamic>> sendMessage(String message, {String? userId}) async {
    try {
      final response = await http.post(
        Uri.parse(_baseUrl),
        headers: {
          'Content-Type': 'application/json',
        },
        body: jsonEncode({
          'message': message,
          'user_id': userId ?? 1, // optional user_id
        }),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        throw Exception(
            'Failed: ${response.statusCode} ${response.body}');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }
}
