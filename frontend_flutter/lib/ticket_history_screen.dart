import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:google_fonts/google_fonts.dart';

class TicketHistoryScreen extends StatelessWidget {
  const TicketHistoryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Ticket History',
          style: GoogleFonts.playfairDisplay(
            fontSize: 24,
            fontWeight: FontWeight.bold,
          ),
        ),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Card(
              elevation: 4,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
              ),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    Icon(Icons.history, size: 60, color: Colors.amber[700]),
                    const SizedBox(height: 16),
                    Text(
                      'Your Museum Visits',
                      style: GoogleFonts.playfairDisplay(
                        fontSize: 22,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
              ),
            ).animate().fadeIn(delay: 100.ms).slideY(begin: -0.1),
            
            const SizedBox(height: 24),
            
            Expanded(
              child: ListView(
                children: [
                  _buildHistoryCard(
                    exhibition: 'Modern Science',
                    date: 'May 10, 2023',
                    rating: 4,
                  ).animate().fadeIn(delay: 200.ms).slideX(begin: -0.1),
                  
                  const SizedBox(height: 16),
                  
                  _buildHistoryCard(
                    exhibition: 'Ancient Civilizations',
                    date: 'April 22, 2023',
                    rating: 5,
                  ).animate().fadeIn(delay: 300.ms).slideX(begin: 0.1),
                  
                  const SizedBox(height: 16),
                  
                  _buildHistoryCard(
                    exhibition: 'Space Exploration',
                    date: 'March 15, 2023',
                    rating: 3,
                  ).animate().fadeIn(delay: 400.ms).slideX(begin: -0.1),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildHistoryCard({
    required String exhibition,
    required String date,
    required int rating,
  }) {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              exhibition,
              style: GoogleFonts.lato(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Icon(Icons.calendar_today, size: 20, color: Colors.amber[700]),
                const SizedBox(width: 8),
                Text(
                  date,
                  style: GoogleFonts.lato(
                    fontSize: 14,
                    color: Colors.grey[600],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                Icon(Icons.star, size: 20, color: Colors.amber[700]),
                const SizedBox(width: 8),
                Text(
                  'Rating: ',
                  style: GoogleFonts.lato(
                    fontSize: 14,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Row(
                  children: List.generate(5, (index) {
                    return Icon(
                      index < rating ? Icons.star : Icons.star_border,
                      size: 16,
                      color: Colors.amber[700],
                    );
                  }),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}