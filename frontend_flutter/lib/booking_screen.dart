import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:museum_explorer/booking_service.dart';

class BookingScreen extends StatefulWidget {
  const BookingScreen({super.key});

  @override
  State<BookingScreen> createState() => _BookingScreenState();
}

class _BookingScreenState extends State<BookingScreen> {
  final BookingService _bookingService = BookingService();
  bool _isBooking = false;
  int adultCount = 1;
  int childCount = 0;
  bool cameraFee = false;
  bool isVip = false;
  bool hasParking = false;
  String selectedTimeSlot = "10:00 AM";
  DateTime selectedDate = DateTime.now();
  String promoCode = '';
  bool showPromoField = false;
  String selectedSeatType = "Standard";

  final List<String> timeSlots = [
    "10:00 AM",
    "12:30 PM",
    "3:00 PM",
    "5:30 PM",
    "8:00 PM"
  ];

  final List<String> seatTypes = [
    "Standard",
    "Premium",
    "VIP Box",
    "Balcony"
  ];

  final currencyFormatter = NumberFormat.currency(locale: 'en_IN', symbol: '₹');

  Future<void> _selectDate(BuildContext context) async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: selectedDate,
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 365)),
      builder: (context, child) {
        return Theme(
          data: Theme.of(context).copyWith(
            colorScheme: const ColorScheme.light(
              primary: Colors.deepPurple,
              onPrimary: Colors.white,
              onSurface: Colors.black,
            ),
            textButtonTheme: TextButtonThemeData(
              style: TextButton.styleFrom(
                foregroundColor: Colors.deepPurple,
              ),
            ),
          ),
          child: child!,
        );
      },
    );
    if (picked != null && picked != selectedDate) {
      setState(() {
        selectedDate = picked;
      });
    }
  }

  double calculateTotal() {
    double total = 0;
    total += adultCount * (isVip ? 2000 : 1200);
    total += childCount * (isVip ? 1200 : 800);
    if (cameraFee) total += 400;
    if (hasParking) total += 600;
    if (selectedSeatType == "Premium") total += adultCount * 400 + childCount * 200;
    if (selectedSeatType == "VIP Box") total += adultCount * 800 + childCount * 400;
    if (selectedSeatType == "Balcony") total += adultCount * 600 + childCount * 300;

    if (promoCode.toLowerCase() == "summer20") {
      total *= 0.8;
    }

    return total;
  }

  @override
  Widget build(BuildContext context) {
    final totalPrice = calculateTotal();
    final formattedDate = DateFormat('EEE, MMM d, y').format(selectedDate);

    return Scaffold(
      appBar: AppBar(
        title: const Text("Book Tickets"),
        centerTitle: true,
        elevation: 0,
        flexibleSpace: Container(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              colors: [Colors.deepPurple.shade500, Colors.purple.shade300],
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
            ),
          ),
        ),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _buildDateCard(formattedDate),
            const SizedBox(height: 20),
            _buildTimeSlotSelector(),
            const SizedBox(height: 20),
            _buildSeatTypeDropdown(),
            const SizedBox(height: 20),
            _buildTicketCounterCard(),
            const SizedBox(height: 20),
            _buildOptionsCard(),
            const SizedBox(height: 20),
            if (showPromoField) _buildPromoCard(),
            if (!showPromoField)
              TextButton(
                onPressed: () {
                  setState(() {
                    showPromoField = true;
                  });
                },
                child: const Text(
                  "+ Add Promo Code",
                  style: TextStyle(color: Colors.deepPurple),
                ),
              ),
            const SizedBox(height: 20),
            _buildTotalPriceBox(totalPrice),
            const SizedBox(height: 30),
            _buildBookNowButton(totalPrice, formattedDate),
          ],
        ),
      ),
    );
  }

  Widget _buildDateCard(String formattedDate) {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          const Text("Select Date", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.deepPurple)),
          const SizedBox(height: 10),
          InkWell(
            onTap: () => _selectDate(context),
            child: Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                border: Border.all(color: Colors.grey.shade300),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(formattedDate, style: const TextStyle(fontSize: 16)),
                  const Icon(Icons.calendar_today, color: Colors.deepPurple),
                ],
              ),
            ),
          ),
        ]),
      ),
    );
  }

  Widget _buildTimeSlotSelector() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text("Select Time Slot", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.deepPurple)),
        const SizedBox(height: 10),
        SizedBox(
          height: 50,
          child: ListView.builder(
            scrollDirection: Axis.horizontal,
            itemCount: timeSlots.length,
            itemBuilder: (context, index) {
              return Padding(
                padding: const EdgeInsets.only(right: 8.0),
                child: ChoiceChip(
                  label: Text(timeSlots[index]),
                  selected: selectedTimeSlot == timeSlots[index],
                  selectedColor: Colors.deepPurple,
                  labelStyle: TextStyle(
                    color: selectedTimeSlot == timeSlots[index] ? Colors.white : Colors.black,
                  ),
                  onSelected: (_) {
                    setState(() {
                      selectedTimeSlot = timeSlots[index];
                    });
                  },
                ),
              );
            },
          ),
        ),
      ],
    );
  }

  Widget _buildSeatTypeDropdown() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text("Seat Type", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.deepPurple)),
        const SizedBox(height: 10),
        DropdownButtonFormField<String>(
          value: selectedSeatType,
          decoration: InputDecoration(
            border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
            contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          ),
          items: seatTypes.map((value) {
            return DropdownMenuItem(value: value, child: Text(value));
          }).toList(),
          onChanged: (newValue) {
            setState(() {
              selectedSeatType = newValue!;
            });
          },
        ),
      ],
    );
  }

  Widget _buildTicketCounterCard() {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            _buildCounter("Adults (${currencyFormatter.format(isVip ? 2000 : 1200)})", adultCount, (val) {
              setState(() => adultCount = val);
            }),
            const Divider(),
            _buildCounter("Children (${currencyFormatter.format(isVip ? 1200 : 800)})", childCount, (val) {
              setState(() => childCount = val);
            }),
          ],
        ),
      ),
    );
  }

  Widget _buildOptionsCard() {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            SwitchListTile(
              title: const Text("VIP Experience"),
              subtitle: const Text("Priority seating and exclusive lounge access"),
              value: isVip,
              activeColor: Colors.deepPurple,
              onChanged: (value) => setState(() => isVip = value),
            ),
            const Divider(height: 1),
            SwitchListTile(
              title: const Text("Camera Fee"),
              subtitle: Text("${currencyFormatter.format(400)} for professional cameras"),
              value: cameraFee,
              activeColor: Colors.deepPurple,
              onChanged: (value) => setState(() => cameraFee = value),
            ),
            const Divider(height: 1),
            SwitchListTile(
              title: const Text("Parking Spot"),
              subtitle: Text("${currencyFormatter.format(600)} for reserved parking"),
              value: hasParking,
              activeColor: Colors.deepPurple,
              onChanged: (value) => setState(() => hasParking = value),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPromoCard() {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text("Promo Code", style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 8),
            TextField(
              decoration: InputDecoration(
                hintText: "Enter promo code",
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
                suffixIcon: IconButton(
                  icon: const Icon(Icons.check),
                  onPressed: () => setState(() {}),
                ),
              ),
              onChanged: (value) => setState(() => promoCode = value),
            ),
            if (promoCode.toLowerCase() == "summer20")
              Padding(
                padding: const EdgeInsets.only(top: 8.0),
                child: Text("20% discount applied!", style: TextStyle(color: Colors.green.shade700, fontWeight: FontWeight.bold)),
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildTotalPriceBox(double totalPrice) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.deepPurple.shade50,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          const Text("Total:", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          Text(currencyFormatter.format(totalPrice), style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.deepPurple)),
        ],
      ),
    );
  }

  Widget _buildBookNowButton(double totalPrice, String formattedDate) {
    return SizedBox(
      width: double.infinity,
      child: ElevatedButton(
        style: ElevatedButton.styleFrom(
          backgroundColor: Colors.deepPurple,
          padding: const EdgeInsets.symmetric(vertical: 16),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          elevation: 5,
        ),
        onPressed: _isBooking ? null : () async {
          setState(() {
            _isBooking = true;
          });

          // Call the booking service
          final Map<String, dynamic> bookingData = {
            'museum_name': 'Museum Explorer Center', // Replace if dynamic
            'ticket_type': selectedSeatType,
            'visit_date': DateFormat('yyyy-MM-dd').format(selectedDate),
            'amount': totalPrice,
          };

          final response = await _bookingService.createBooking(bookingData);

          setState(() {
            _isBooking = false;
          });

          if (response['success'] == true) {
            showDialog(
              context: context,
              builder: (_) => AlertDialog(
                title: const Text("Booking Confirmed"),
                content: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text("Date: $formattedDate"),
                    Text("Time: $selectedTimeSlot"),
                    Text("Seat Type: $selectedSeatType"),
                    Text("Adults: $adultCount"),
                    Text("Children: $childCount"),
                    Text("VIP: ${isVip ? 'Yes' : 'No'}"),
                    Text("Camera: ${cameraFee ? 'Yes' : 'No'}"),
                    Text("Parking: ${hasParking ? 'Yes' : 'No'}"),
                    if (promoCode.isNotEmpty) Text("Promo Code: $promoCode"),
                    const SizedBox(height: 10),
                    Divider(color: Colors.grey.shade300),
                    const SizedBox(height: 10),
                    Text("Total: ${currencyFormatter.format(totalPrice)}", style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
                  ],
                ),
                actions: [
                  TextButton(onPressed: () {
                     Navigator.pop(context); // close dialog
                     Navigator.pop(context); // close booking screen
                  }, child: const Text("OK"))
                ],
              ),
            );
          } else {
             ScaffoldMessenger.of(context).showSnackBar(
               SnackBar(content: Text('Failed to book: ${response['message']}')),
             );
          }
        },
        child: _isBooking 
          ? const CircularProgressIndicator(color: Colors.white)
          : const Text("BOOK NOW", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Colors.white)),
      ),
    );
  }

  Widget _buildCounter(String label, int value, Function(int) onChanged) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(label, style: const TextStyle(fontSize: 16)),
        Row(
          children: [
            IconButton(
              icon: const Icon(Icons.remove_circle_outline),
              color: Colors.deepPurple,
              onPressed: () => onChanged(value > 0 ? value - 1 : 0),
            ),
            Container(
              width: 30,
              alignment: Alignment.center,
              child: Text('$value', style: const TextStyle(fontSize: 16)),
            ),
            IconButton(
              icon: const Icon(Icons.add_circle_outline),
              color: Colors.deepPurple,
              onPressed: () => onChanged(value + 1),
            ),
          ],
        ),
      ],
    );
  }
}
