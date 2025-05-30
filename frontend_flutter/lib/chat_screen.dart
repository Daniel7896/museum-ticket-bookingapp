import 'package:flutter/material.dart';
import 'chat_service.dart'; // Adjust path if your chat_service.dart is in lib/services/
class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key, required String userId});

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final TextEditingController _messageController = TextEditingController();
  String _response = 'No response yet.';
  bool _isLoading = false;

  final ChatService _chatService = ChatService(); // Instantiate your service

  @override
  void dispose() {
    _messageController.dispose();
    super.dispose();
  }

  Future<void> _sendMessage() async {
    setState(() {
      _isLoading = true;
      _response = 'Sending message...';
    });

    final String message = _messageController.text.trim();
    if (message.isEmpty) {
      setState(() {
        _response = 'Please enter a message.';
        _isLoading = false;
      });
      return;
    }

    try {
      final responseData = await _chatService.sendMessage(message);
      setState(() {
        _response = 'Backend Response: ${responseData['response']}';
      });
      _messageController.clear(); // Clear input on success
    } catch (e) {
      setState(() {
        _response = 'Error: $e';
      });
      print('Error sending message: $e');
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  Future<void> _checkBackendHealth() async {
    setState(() {
      _isLoading = true;
      _response = 'Checking backend health...';
    });

    try {
      final healthStatus = await _chatService.checkHealth();
      setState(() {
        _response = 'Health Status: ${healthStatus['status']} (at ${healthStatus['timestamp']})';
      });
    } catch (e) {
      setState(() {
        _response = 'Health Check Error: $e';
      });
      print('Error checking health: $e');
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Flutter Chatbot Client'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(
              controller: _messageController,
              decoration: InputDecoration(
                labelText: 'Enter your message',
                border: const OutlineInputBorder(),
                suffixIcon: IconButton(
                  icon: const Icon(Icons.clear),
                  onPressed: () => _messageController.clear(),
                ),
              ),
              maxLines: null,
            ),
            const SizedBox(height: 20),
            Row(
              children: [
                Expanded(
                  child: ElevatedButton(
                    onPressed: _isLoading ? null : _sendMessage,
                    child: _isLoading
                        ? const CircularProgressIndicator(color: Colors.white)
                        : const Text('Send Message'),
                  ),
                ),
                const SizedBox(width: 10),
                ElevatedButton(
                  onPressed: _isLoading ? null : _checkBackendHealth,
                  child: const Text('Check Health'),
                ),
              ],
            ),
            const SizedBox(height: 20),
            Expanded(
              child: Card(
                elevation: 4,
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(12.0),
                  child: Text(
                    _response,
                    style: const TextStyle(fontSize: 16),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}