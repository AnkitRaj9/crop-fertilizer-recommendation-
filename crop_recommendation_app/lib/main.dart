import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

void main() {
  runApp(const CropRecommendationApp());
}

const String BASE_URL = 'http://192.168.29.227:5000';

class CropRecommendationApp extends StatelessWidget {
  const CropRecommendationApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Crop & Fertilizer Advisor',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF2E7D32),
          primary: const Color(0xFF2E7D32),
        ),
        useMaterial3: true,
      ),
      home: const SplashScreen(),
    );
  }
}

class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});
  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  @override
  void initState() {
    super.initState();
    Future.delayed(const Duration(seconds: 2), () {
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (_) => const HomeScreen()),
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF2E7D32),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.grass, size: 100, color: Colors.white),
            const SizedBox(height: 24),
            const Text(
              'Crop & Fertilizer\nAdvisor',
              textAlign: TextAlign.center,
              style: TextStyle(
                fontSize: 28,
                fontWeight: FontWeight.bold,
                color: Colors.white,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Uttarakhand Farming Assistant',
              style: TextStyle(
                fontSize: 16,
                color: Colors.white.withOpacity(0.8),
              ),
            ),
            const SizedBox(height: 48),
            const CircularProgressIndicator(color: Colors.white),
          ],
        ),
      ),
    );
  }
}

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF1F8E9),
      appBar: AppBar(
        backgroundColor: const Color(0xFF2E7D32),
        title: const Text(
          'Crop & Fertilizer Advisor',
          style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold),
        ),
        centerTitle: true,
      ),
      body: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.agriculture, size: 80, color: Color(0xFF2E7D32)),
            const SizedBox(height: 24),
            const Text(
              'Choose Input Mode',
              style: TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
                color: Color(0xFF1B5E20),
              ),
            ),
            const SizedBox(height: 8),
            const Text(
              'Get crop and fertilizer recommendations\nfor your farm in Uttarakhand',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 14, color: Colors.grey),
            ),
            const SizedBox(height: 48),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: () => Navigator.push(
                  context,
                  MaterialPageRoute(builder: (_) => const ManualInputScreen()),
                ),
                icon: const Icon(Icons.edit, color: Colors.white),
                label: const Text(
                  'Manual Input',
                  style: TextStyle(
                    fontSize: 18,
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFF2E7D32),
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: () => Navigator.push(
                  context,
                  MaterialPageRoute(builder: (_) => const AutoInputScreen()),
                ),
                icon: const Icon(Icons.location_on, color: Color(0xFF2E7D32)),
                label: const Text(
                  'Auto Mode (Use Location)',
                  style: TextStyle(
                    fontSize: 18,
                    color: Color(0xFF2E7D32),
                    fontWeight: FontWeight.bold,
                  ),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                    side: const BorderSide(color: Color(0xFF2E7D32), width: 2),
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

class ManualInputScreen extends StatefulWidget {
  const ManualInputScreen({super.key});
  @override
  State<ManualInputScreen> createState() => _ManualInputScreenState();
}

class _ManualInputScreenState extends State<ManualInputScreen> {
  final _formKey  = GlobalKey<FormState>();
  final _nCtrl    = TextEditingController();
  final _pCtrl    = TextEditingController();
  final _kCtrl    = TextEditingController();
  final _tempCtrl = TextEditingController();
  final _humCtrl  = TextEditingController();
  final _phCtrl   = TextEditingController();
  final _rainCtrl = TextEditingController();
  final _moistCtrl= TextEditingController();
  String _soilType = 'Loamy';
  bool _isLoading  = false;
  final List<String> _soilTypes = ['Black','Clayey','Loamy','Red','Sandy'];

  Future<void> _predict() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _isLoading = true);
    try {
      final response = await http.post(
        Uri.parse('$BASE_URL/predict-manual'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'N':           double.parse(_nCtrl.text),
          'P':           double.parse(_pCtrl.text),
          'K':           double.parse(_kCtrl.text),
          'temperature': double.parse(_tempCtrl.text),
          'humidity':    double.parse(_humCtrl.text),
          'ph':          double.parse(_phCtrl.text),
          'rainfall':    double.parse(_rainCtrl.text),
          'moisture':    double.parse(_moistCtrl.text),
          'soil_type':   _soilType,
        }),
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        Navigator.push(
          context,
          MaterialPageRoute(builder: (_) => ResultScreen(data: data)),
        );
      } else {
        _showError('Server error: ${response.statusCode}');
      }
    } catch (e) {
      _showError('Connection failed. Is Flask running?\n$e');
    } finally {
      setState(() => _isLoading = false);
    }
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.red),
    );
  }

  Widget _buildField(String label, TextEditingController ctrl, String hint) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: TextFormField(
        controller: ctrl,
        keyboardType: const TextInputType.numberWithOptions(decimal: true),
        decoration: InputDecoration(
          labelText: label,
          hintText: hint,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
          filled: true,
          fillColor: Colors.white,
        ),
        validator: (v) {
          if (v == null || v.isEmpty) return 'Required';
          if (double.tryParse(v) == null) return 'Enter a valid number';
          return null;
        },
      ),
    );
  }

  Widget _sectionCard(String title, IconData icon, List<Widget> children) {
    return Card(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(children: [
              Icon(icon, color: const Color(0xFF2E7D32)),
              const SizedBox(width: 8),
              Text(title, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            ]),
            const SizedBox(height: 12),
            ...children,
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF1F8E9),
      appBar: AppBar(
        backgroundColor: const Color(0xFF2E7D32),
        title: const Text('Manual Input',
            style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
        iconTheme: const IconThemeData(color: Colors.white),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _sectionCard('Soil Nutrients', Icons.science, [
                _buildField('Nitrogen (N)', _nCtrl, 'e.g. 50'),
                _buildField('Phosphorus (P)', _pCtrl, 'e.g. 40'),
                _buildField('Potassium (K)', _kCtrl, 'e.g. 50'),
                _buildField('pH', _phCtrl, 'e.g. 6.5'),
                _buildField('Moisture', _moistCtrl, 'e.g. 35'),
              ]),
              const SizedBox(height: 16),
              _sectionCard('Weather Conditions', Icons.wb_sunny, [
                _buildField('Temperature (°C)', _tempCtrl, 'e.g. 28.5'),
                _buildField('Humidity (%)', _humCtrl, 'e.g. 65'),
                _buildField('Rainfall (mm)', _rainCtrl, 'e.g. 120'),
              ]),
              const SizedBox(height: 16),
              Card(
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(children: [
                        const Icon(Icons.landscape, color: Color(0xFF2E7D32)),
                        const SizedBox(width: 8),
                        const Text('Soil Type',
                            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                      ]),
                      const SizedBox(height: 12),
                      DropdownButtonFormField<String>(
                        value: _soilType,
                        decoration: InputDecoration(
                          border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
                          filled: true,
                          fillColor: Colors.white,
                        ),
                        items: _soilTypes.map((s) =>
                            DropdownMenuItem(value: s, child: Text(s))).toList(),
                        onChanged: (v) => setState(() => _soilType = v!),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 24),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: _isLoading ? null : _predict,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF2E7D32),
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                  ),
                  child: _isLoading
                      ? const CircularProgressIndicator(color: Colors.white)
                      : const Text('Get Recommendation',
                          style: TextStyle(fontSize: 18, color: Colors.white, fontWeight: FontWeight.bold)),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class AutoInputScreen extends StatefulWidget {
  const AutoInputScreen({super.key});
  @override
  State<AutoInputScreen> createState() => _AutoInputScreenState();
}

class _AutoInputScreenState extends State<AutoInputScreen> {
  final _pCtrl     = TextEditingController();
  final _kCtrl     = TextEditingController();
  final _moistCtrl = TextEditingController();
  String _soilType = 'Loamy';
  String _location = 'Haridwar';
  bool _isLoading  = false;

  final Map<String, Map<String, double>> _locations = {
    'Haridwar':  {'lat': 29.9457, 'lon': 78.1642},
    'Dehradun':  {'lat': 30.3165, 'lon': 78.0322},
    'Roorkee':   {'lat': 29.8543, 'lon': 77.8880},
    'Rishikesh': {'lat': 30.0869, 'lon': 78.2676},
    'Nainital':  {'lat': 29.3919, 'lon': 79.4542},
    'Mussoorie': {'lat': 30.4598, 'lon': 78.0664},
    'Almora':    {'lat': 29.5971, 'lon': 79.6591},
    'Haldwani':  {'lat': 29.2183, 'lon': 79.5130},
  };

  final List<String> _soilTypes = ['Black','Clayey','Loamy','Red','Sandy'];

  Future<void> _predict() async {
    if (_pCtrl.text.isEmpty || _kCtrl.text.isEmpty || _moistCtrl.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Please fill P, K and Moisture fields'),
          backgroundColor: Colors.red,
        ),
      );
      return;
    }
    setState(() => _isLoading = true);
    try {
      final coords = _locations[_location]!;
      final response = await http.post(
        Uri.parse('$BASE_URL/predict-auto'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'location':  _location,
          'latitude':  coords['lat'],
          'longitude': coords['lon'],
          'P':         double.parse(_pCtrl.text),
          'K':         double.parse(_kCtrl.text),
          'moisture':  double.parse(_moistCtrl.text),
          'soil_type': _soilType,
        }),
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        Navigator.push(
          context,
          MaterialPageRoute(builder: (_) => ResultScreen(data: data)),
        );
      } else {
        _showError('Server error: ${response.statusCode}');
      }
    } catch (e) {
      _showError('Connection failed. Is Flask running?\n$e');
    } finally {
      setState(() => _isLoading = false);
    }
  }

  void _showError(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(msg), backgroundColor: Colors.red),
    );
  }

  Widget _buildField(String label, TextEditingController ctrl, String hint) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: TextFormField(
        controller: ctrl,
        keyboardType: const TextInputType.numberWithOptions(decimal: true),
        decoration: InputDecoration(
          labelText: label,
          hintText: hint,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
          filled: true,
          fillColor: Colors.white,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF1F8E9),
      appBar: AppBar(
        backgroundColor: const Color(0xFF2E7D32),
        title: const Text('Auto Mode',
            style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
        iconTheme: const IconThemeData(color: Colors.white),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: const Color(0xFFE8F5E9),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: const Color(0xFF2E7D32)),
              ),
              child: const Row(
                children: [
                  Icon(Icons.info_outline, color: Color(0xFF2E7D32)),
                  SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      'Temperature, Humidity and Rainfall fetched automatically from WeatherAPI.',
                      style: TextStyle(fontSize: 13, color: Color(0xFF1B5E20)),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            Card(
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(children: [
                      Icon(Icons.location_on, color: Color(0xFF2E7D32)),
                      SizedBox(width: 8),
                      Text('Select Location',
                          style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                    ]),
                    const SizedBox(height: 12),
                    DropdownButtonFormField<String>(
                      value: _location,
                      decoration: InputDecoration(
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
                        filled: true,
                        fillColor: Colors.white,
                      ),
                      items: _locations.keys.map((loc) =>
                          DropdownMenuItem(value: loc, child: Text(loc))).toList(),
                      onChanged: (v) => setState(() => _location = v!),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Card(
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Row(children: [
                      Icon(Icons.edit, color: Color(0xFF2E7D32)),
                      SizedBox(width: 8),
                      Text('Enter Manually',
                          style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                    ]),
                    const SizedBox(height: 4),
                    const Text('These cannot be fetched automatically',
                        style: TextStyle(fontSize: 12, color: Colors.grey)),
                    const SizedBox(height: 12),
                    _buildField('Phosphorus (P)', _pCtrl, 'e.g. 40'),
                    _buildField('Potassium (K)', _kCtrl, 'e.g. 50'),
                    _buildField('Moisture', _moistCtrl, 'e.g. 35'),
                    const SizedBox(height: 8),
                    DropdownButtonFormField<String>(
                      value: _soilType,
                      decoration: InputDecoration(
                        labelText: 'Soil Type',
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
                        filled: true,
                        fillColor: Colors.white,
                      ),
                      items: _soilTypes.map((s) =>
                          DropdownMenuItem(value: s, child: Text(s))).toList(),
                      onChanged: (v) => setState(() => _soilType = v!),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 24),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _isLoading ? null : _predict,
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFF2E7D32),
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                ),
                child: _isLoading
                    ? const CircularProgressIndicator(color: Colors.white)
                    : const Text('Get Recommendation',
                        style: TextStyle(fontSize: 18, color: Colors.white, fontWeight: FontWeight.bold)),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class ResultScreen extends StatelessWidget {
  final Map<String, dynamic> data;
  const ResultScreen({super.key, required this.data});

  Widget _detailRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(fontSize: 14, color: Colors.grey)),
          Text(value, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final crop       = data['crop']        ?? 'Unknown';
    final fertilizer = data['fertilizer']  ?? 'Unknown';
    final mode       = data['mode']        ?? 'manual';
    final soilSource = data['soil_source'] ?? '';

    return Scaffold(
      backgroundColor: const Color(0xFFF1F8E9),
      appBar: AppBar(
        backgroundColor: const Color(0xFF2E7D32),
        title: const Text('Recommendation Result',
            style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
        iconTheme: const IconThemeData(color: Colors.white),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Card(
              color: const Color(0xFF2E7D32),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  children: [
                    const Icon(Icons.grass, size: 60, color: Colors.white),
                    const SizedBox(height: 12),
                    const Text('Recommended Crop',
                        style: TextStyle(fontSize: 14, color: Colors.white70)),
                    const SizedBox(height: 4),
                    Text(
                      crop.toString().toUpperCase(),
                      style: const TextStyle(
                        fontSize: 32, fontWeight: FontWeight.bold, color: Colors.white,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Card(
              color: const Color(0xFF558B2F),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  children: [
                    const Icon(Icons.science, size: 60, color: Colors.white),
                    const SizedBox(height: 12),
                    const Text('Recommended Fertilizer',
                        style: TextStyle(fontSize: 14, color: Colors.white70)),
                    const SizedBox(height: 4),
                    Text(
                      fertilizer.toString(),
                      style: const TextStyle(
                        fontSize: 32, fontWeight: FontWeight.bold, color: Colors.white,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Card(
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Input Details',
                        style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                    const Divider(),
                    if (mode == 'auto') ...[
                      _detailRow('Location', data['location']?.toString() ?? '-'),
                      _detailRow('Temperature', '${data['temperature'] ?? '-'} °C'),
                      _detailRow('Humidity', '${data['humidity'] ?? '-'} %'),
                      _detailRow('Rainfall', '${data['rainfall'] ?? '-'} mm'),
                      _detailRow('Soil Source', soilSource == 'live' ? 'Live API' : 'Regional Default'),
                    ],
                    _detailRow('N', '${data['N'] ?? '-'}'),
                    _detailRow('P', '${data['P'] ?? '-'}'),
                    _detailRow('K', '${data['K'] ?? '-'}'),
                    _detailRow('pH', '${data['ph'] ?? '-'}'),
                    if (mode == 'manual') ...[
                      _detailRow('Temperature', '${data['temperature'] ?? '-'} °C'),
                      _detailRow('Humidity', '${data['humidity'] ?? '-'} %'),
                      _detailRow('Rainfall', '${data['rainfall'] ?? '-'} mm'),
                    ],
                  ],
                ),
              ),
            ),
            const SizedBox(height: 24),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () => Navigator.popUntil(context, (route) => route.isFirst),
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFF2E7D32),
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                ),
                child: const Text('Try Another',
                    style: TextStyle(fontSize: 18, color: Colors.white, fontWeight: FontWeight.bold)),
              ),
            ),
          ],
        ),
      ),
    );
  }
}