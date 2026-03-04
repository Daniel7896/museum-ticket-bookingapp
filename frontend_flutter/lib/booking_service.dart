import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class BookingService {
  final storage = const FlutterSecureStorage();
  final String baseUrl = 'http://127.0.0.1:8000/api';

  Future<String?> getAccessToken() async {
    return await storage.read(key: 'access_token');
  }

  Future<Map<String, dynamic>> createBooking(Map<String, dynamic> bookingData) async {
    try {
      final token = await getAccessToken();
      if (token == null) {
        return {'success': false, 'message': 'Not logged in'};
      }

      final url = Uri.parse('$baseUrl/bookings/');
      final response = await http.post(
        url,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $token',
        },
        body: jsonEncode(bookingData),
      );

      if (response.statusCode == 201) {
        return {'success': true, 'message': 'Booking created successfully', 'data': jsonDecode(response.body)};
      } else {
        return {'success': false, 'message': 'Booking failed: ${response.statusCode}'};
      }
    } catch (e) {
      return {'success': false, 'message': 'Network error: ${e.toString()}'};
    }
  }

  Future<List<dynamic>> getBookings() async {
    try {
      final token = await getAccessToken();
      if (token == null) {
        return [];
      }

      final url = Uri.parse('$baseUrl/bookings/');
      final response = await http.get(
        url,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $token',
        },
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return [];
      }
    } catch (e) {
      return [];
    }
  }
}
