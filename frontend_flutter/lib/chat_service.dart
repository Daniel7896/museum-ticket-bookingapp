import 'dart:convert';
import 'package:http/http.dart' as http;

class ChatService {
  // IMPORTANT: Replace with your actual FastAPI backend IP and port
  // Make sure this is the IP reachable by the client's browser, not necessarily
  // the server's internal IP if they are on different networks.
  static const String _baseUrl = 'http://192.168.153.246:8001';
  static const String _chatEndpoint = '/chat/send_message';
  static const String _healthEndpoint = '/health';

  /// Sends a message to the FastAPI chat endpoint.
  Future<Map<String, dynamic>> sendMessage(String message, {String language = 'English'}) async {
    final uri = Uri.parse('$_baseUrl$_chatEndpoint');
    try {
      final response = await http.post(
        uri,
        headers: <String, String>{
          'Content-Type': 'application/json; charset=UTF-8',
          // If you need authorization, add it here:
          // 'Authorization': 'Bearer YOUR_AUTH_TOKEN',
        },
        body: jsonEncode(<String, String>{
          'message': message,
          'language': language,
        }),
      ).timeout(const Duration(seconds: 15)); // Increased timeout slightly for web

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        // Log or throw a more specific error based on status code
        throw Exception('Failed to send message: HTTP ${response.statusCode} - ${response.body}');
      }
    } on http.ClientException catch (e) {
      // Network-level errors (connection refused, host not found, timeout)
      throw Exception('Network Error: Could not connect to $_baseUrl. '
                       'Details: ${e.message}. '
                       'Check if backend is running, correct IP, and firewall.');
    } on FormatException catch (e) {
      // JSON decoding errors
      throw Exception('Response format error: Could not decode JSON. Details: $e');
    } on Exception catch (e) {
      // General catch-all for other exceptions
      throw Exception('An unexpected error occurred: $e');
    }
  }

  /// Checks the health of the FastAPI backend.
  Future<Map<String, dynamic>> checkHealth() async {
    final uri = Uri.parse('$_baseUrl$_healthEndpoint');
    try {
      final response = await http.get(uri).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        throw Exception('Health check failed: HTTP ${response.statusCode} - ${response.body}');
      }
    } on http.ClientException catch (e) {
      throw Exception('Network Error during health check: Could not connect to $_baseUrl. Details: ${e.message}');
    } on Exception catch (e) {
      throw Exception('An unexpected error occurred during health check: $e');
    }
  }
}