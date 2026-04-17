import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:figgy_app/config/api_base_url.dart' show figgyApiBaseUrl;
import 'package:shared_preferences/shared_preferences.dart';

/// Enhanced Insurance Screen with ML-powered Claim Analytics
class InsuranceScreenWithML extends StatefulWidget {
  const InsuranceScreenWithML({super.key});

  @override
  State<InsuranceScreenWithML> createState() => _InsuranceScreenWithMLState();
}

class _InsuranceScreenWithMLState extends State<InsuranceScreenWithML> {
  late Future<dynamic> _claimsData;
  String? _workerId;
  bool _showMLAnalytics = true;
  
  @override
  void initState() {
    super.initState();
    _loadWorkerData();
  }

  Future<void> _loadWorkerData() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final workerId = prefs.getString('worker_id') ?? 'w_demo_worker';
      setState(() {
        _workerId = workerId;
        _claimsData = _fetchClaimsWithMLScores(workerId);
      });
    } catch (e) {
      debugPrint('Failed to load worker data: $e');
    }
  }

  Future<dynamic> _fetchClaimsWithMLScores(String workerId) async {
    try {
      final baseUrl = figgyApiBaseUrl;
      final claimsRes = await http.get(
        Uri.parse('$baseUrl/api/claim/list/$workerId'),
      );

      if (claimsRes.statusCode == 200) {
        final claimsData = jsonDecode(claimsRes.body);
        final claims = claimsData['claims'] as List<dynamic>? ?? [];

        // Enrich each claim with ML predictions
        final enrichedClaims = await Future.wait(
          claims.map((claim) => _enrichClaimWithMLScore(claim)),
        );

        return {
          'worker_id': workerId,
          'total_claims': enrichedClaims.length,
          'claims': enrichedClaims,
        };
      } else {
        return {'worker_id': workerId, 'total_claims': 0, 'claims': []};
      }
    } catch (e) {
      debugPrint('Error fetching claims: $e');
      return {'worker_id': workerId, 'total_claims': 0, 'claims': []};
    }
  }

  Future<Map<String, dynamic>> _enrichClaimWithMLScore(
      Map<String, dynamic> claim) async {
    try {
      final baseUrl = figgyApiBaseUrl;

      // Get ML prediction for this claim
      final mlRes = await http.post(
        Uri.parse('$baseUrl/api/ml/mock_prediction'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'worker_id': _workerId ?? 'w_demo_worker',
          'claim_id': claim['claim_id'] ?? 'CLM-2026-04-17-TEST',
          'income_loss': (claim['estimated_loss'] is num ? claim['estimated_loss'] : 500) as int,
          'claim_type': claim['type'] ?? 'heavy_rain',
        }),
      );

      if (mlRes.statusCode == 200) {
        try {
          final mlData = jsonDecode(mlRes.body);
          return {
            ...claim,
            'ml_scores': mlData,
            'has_ml_data': true,
          };
        } catch (decodeError) {
          debugPrint('Failed to decode ML response: $decodeError');
          return {...claim, 'has_ml_data': false};
        }
      }
    } catch (e) {
      debugPrint('Failed to get ML score for claim: $e');
    }

    return {
      ...claim,
      'has_ml_data': false,
    };
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      appBar: AppBar(
        backgroundColor: const Color(0xFFFF5722),
        elevation: 0,
        title: const Text(
          'My Insurance',
          style: TextStyle(
            fontWeight: FontWeight.w800,
            color: Colors.white,
            fontSize: 20,
          ),
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.analytics_outlined, color: Colors.white),
            onPressed: () {
              setState(() {
                _showMLAnalytics = !_showMLAnalytics;
              });
            },
            tooltip: 'Toggle ML Analytics',
          ),
        ],
      ),
      body: FutureBuilder<dynamic>(
        future: _claimsData,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }

          if (snapshot.hasError) {
            return Center(
              child: Text('Error: ${snapshot.error}'),
            );
          }

          final data = snapshot.data ?? {'claims': []};
          final claims = data['claims'] as List<dynamic>? ?? [];

          return SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Header: Active Policy Card
                _buildPolicyCard(),
                const SizedBox(height: 24),

                // ML Analytics Summary (if enabled)
                if (_showMLAnalytics) ...[
                  _buildMLAnalyticsSummary(claims),
                  const SizedBox(height: 24),
                ],

                // Payout History Header
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text(
                      'Claim History',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.w800,
                        color: Colors.black87,
                      ),
                    ),
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: const Color(0xFFF0F0F0),
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Text(
                        '${claims.length} claims',
                        style: const TextStyle(
                          fontSize: 12,
                          color: Color(0xFF9E9E9E),
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),

                // Claims List
                if (claims.isEmpty)
                  Center(
                    child: Padding(
                      padding: const EdgeInsets.symmetric(vertical: 32),
                      child: Column(
                        children: [
                          Icon(
                            Icons.shield_outlined,
                            size: 48,
                            color: Colors.grey.shade300,
                          ),
                          const SizedBox(height: 12),
                          Text(
                            'No claims yet',
                            style: TextStyle(
                              fontSize: 14,
                              color: Colors.grey.shade600,
                            ),
                          ),
                        ],
                      ),
                    ),
                  )
                else
                  ...claims.map((claim) => Padding(
                    padding: const EdgeInsets.only(bottom: 12),
                    child: _buildClaimCardWithML(claim),
                  )),
              ],
            ),
          );
        },
      ),
    );
  }

  // ─────────────────────────────────────────────────────────────────────────────
  // SECTION 1: POLICY CARD
  // ─────────────────────────────────────────────────────────────────────────────
  Widget _buildPolicyCard() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          colors: [Color(0xFFFF5722), Color(0xFFFF7043)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: const Color(0xFFFF5722).withOpacity(0.2),
            blurRadius: 8,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text(
                'Active Plan',
                style: TextStyle(
                  color: Colors.white70,
                  fontSize: 12,
                  fontWeight: FontWeight.w500,
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                decoration: BoxDecoration(
                  color: Colors.white24,
                  borderRadius: BorderRadius.circular(4),
                ),
                child: const Text(
                  'ACTIVE',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 10,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          const Text(
            'Smart Shield',
            style: TextStyle(
              color: Colors.white,
              fontSize: 24,
              fontWeight: FontWeight.w800,
            ),
          ),
          const SizedBox(height: 4),
          const Text(
            'Coverage up to ₹500 per disruption',
            style: TextStyle(
              color: Colors.white70,
              fontSize: 12,
            ),
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Premium',
                      style: TextStyle(
                        color: Colors.white70,
                        fontSize: 11,
                      ),
                    ),
                    const Text(
                      '₹20/week',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 16,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ],
                ),
              ),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Valid Until',
                      style: TextStyle(
                        color: Colors.white70,
                        fontSize: 11,
                      ),
                    ),
                    const Text(
                      'Apr 20, 2026',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 16,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  // ─────────────────────────────────────────────────────────────────────────────
  // SECTION 2: ML ANALYTICS SUMMARY
  // ─────────────────────────────────────────────────────────────────────────────
  Widget _buildMLAnalyticsSummary(List<dynamic> claims) {
    if (claims.isEmpty) {
      return const SizedBox.shrink();
    }

    // Calculate ML metrics
    int totalClaimsWithML = claims
        .where((c) => c is Map && c['has_ml_data'] == true)
        .length;
    
    int autoPayout = 0;
    int softVerify = 0;
    int manualFlag = 0;
    double avgCompositeScore = 0;

    for (var claim in claims) {
      if (claim is Map && claim['has_ml_data'] == true) {
        final mlScores = claim['ml_scores'] ?? {};
        final compositeScore = mlScores['composite_score'] ?? {};
        final decision = compositeScore['routing_decision'] ?? '';

        if (decision == 'auto_payout') autoPayout++;
        if (decision == 'soft_verify') softVerify++;
        if (decision == 'manual_flag') manualFlag++;

        final score = compositeScore['composite_claim_score'] ?? 0;
        avgCompositeScore += score;
      }
    }

    if (totalClaimsWithML > 0) {
      avgCompositeScore /= totalClaimsWithML;
    }

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFFF5F5F5),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFFE0E0E0)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.trending_up, size: 20, color: Color(0xFF1976D2)),
              SizedBox(width: 8),
              Text(
                'ML Scoring Analysis',
                style: TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.w700,
                  color: Colors.black87,
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Row(
            children: [
              Expanded(
                child: _buildMetricTile(
                  'Auto Payout',
                  '$autoPayout',
                  const Color(0xFF4CAF50),
                  Icons.check_circle,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: _buildMetricTile(
                  'Soft Verify',
                  '$softVerify',
                  const Color(0xFFFFA726),
                  Icons.schedule,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: _buildMetricTile(
                  'Manual Flag',
                  '$manualFlag',
                  const Color(0xFFEF5350),
                  Icons.flag,
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(8),
            ),
            child: Row(
              children: [
                const Icon(Icons.info_outline,
                    size: 18, color: Color(0xFF1976D2)),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'Avg Claim Score: ${(avgCompositeScore * 100).toStringAsFixed(0)}%',
                    style: const TextStyle(
                      fontSize: 12,
                      color: Colors.black54,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMetricTile(
    String label,
    String value,
    Color color,
    IconData icon,
  ) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color.withOpacity(0.2)),
      ),
      child: Column(
        children: [
          Icon(icon, size: 20, color: color),
          const SizedBox(height: 6),
          Text(
            value,
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.w700,
              color: color,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            textAlign: TextAlign.center,
            style: const TextStyle(
              fontSize: 10,
              color: Colors.black54,
            ),
          ),
        ],
      ),
    );
  }

  // ─────────────────────────────────────────────────────────────────────────────
  // SECTION 3: ENHANCED CLAIM CARD WITH ML
  // ─────────────────────────────────────────────────────────────────────────────
  Widget _buildClaimCardWithML(Map<String, dynamic> claim) {
    final claimId = claim['claim_id'] ?? 'N/A';
    final status = claim['status'] ?? 'Pending';
    final estimatedLoss = claim['estimated_loss'] ?? 0;
    final compensation = claim['compensation'] ?? 0;
    final hasMLData = claim['has_ml_data'] == true;
    final mlScores = claim['ml_scores'] ?? {};

    Color statusColor;
    IconData statusIcon;

    if (status == 'Paid') {
      statusColor = const Color(0xFF4CAF50);
      statusIcon = Icons.check_circle;
    } else if (status == 'Rejected') {
      statusColor = const Color(0xFFEF5350);
      statusIcon = Icons.cancel;
    } else {
      statusColor = const Color(0xFF1976D2);
      statusIcon = Icons.hourglass_top;
    }

    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        border: Border.all(color: const Color(0xFFE0E0E0)),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        children: [
          // Main claim info
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(
                      claimId,
                      style: const TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                        color: Colors.black87,
                      ),
                    ),
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 10,
                        vertical: 4,
                      ),
                      decoration: BoxDecoration(
                        color: statusColor.withOpacity(0.1),
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Row(
                        children: [
                          Icon(statusIcon, size: 14, color: statusColor),
                          const SizedBox(width: 4),
                          Text(
                            status,
                            style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w600,
                              color: statusColor,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Reported Loss',
                            style: TextStyle(
                              fontSize: 11,
                              color: Colors.grey.shade600,
                            ),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            '₹$estimatedLoss',
                            style: const TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w700,
                              color: Colors.black87,
                            ),
                          ),
                        ],
                      ),
                    ),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Compensation',
                            style: TextStyle(
                              fontSize: 11,
                              color: Colors.grey.shade600,
                            ),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            '₹$compensation',
                            style: const TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w700,
                              color: Color(0xFF4CAF50),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),

          // ML Scoring Section (if available)
          if (hasMLData) ...[
            Container(
              color: const Color(0xFFFAFAFA),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: _buildMLScoresPreview(mlScores),
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildMLScoresPreview(Map<String, dynamic> mlScores) {
    final compositeScore = mlScores['composite_score'] ?? {};
    final lstmScore = mlScores['lstm_score'] ?? {};
    final ifScore = mlScores['if_score'] ?? {};
    final gbmScore = mlScores['gbm_score'] ?? {};

    final claimScore = (compositeScore['composite_claim_score'] ?? 0) as num;
    final confidence = compositeScore['confidence_level'] ?? 'low';
    final routing = compositeScore['routing_decision'] ?? 'unknown';

    Color routingColor = const Color(0xFF4CAF50);
    if (routing == 'soft_verify') {
      routingColor = const Color(0xFFFFA726);
    } else if (routing == 'manual_flag') {
      routingColor = const Color(0xFFEF5350);
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Row(
          children: [
            Icon(Icons.smart_toy, size: 16, color: Color(0xFF1976D2)),
            SizedBox(width: 6),
            Text(
              'ML Analysis',
              style: TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w700,
                color: Colors.black87,
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        // Composite Score Bar
        Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    'Composite Score',
                    style: TextStyle(
                      fontSize: 11,
                      color: Colors.grey.shade600,
                    ),
                  ),
                  const SizedBox(height: 6),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(4),
                    child: LinearProgressIndicator(
                      value: claimScore.toDouble(),
                      minHeight: 8,
                      backgroundColor: const Color(0xFFE0E0E0),
                      valueColor: AlwaysStoppedAnimation<Color>(
                        claimScore > 0.75
                            ? const Color(0xFF4CAF50)
                            : (claimScore > 0.5
                                ? const Color(0xFFFFA726)
                                : const Color(0xFFEF5350)),
                      ),
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    '${(claimScore * 100).toStringAsFixed(0)}%',
                    style: const TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w600,
                      color: Colors.black87,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 16),
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: routingColor.withOpacity(0.1),
                borderRadius: BorderRadius.circular(6),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.center,
                children: [
                  Text(
                    routing.replaceAll('_', ' ').toUpperCase(),
                    style: TextStyle(
                      fontSize: 10,
                      fontWeight: FontWeight.w700,
                      color: routingColor,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    confidence.toUpperCase(),
                    style: TextStyle(
                      fontSize: 9,
                      color: routingColor.withOpacity(0.8),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        // Individual Model Scores
        Text(
          'Model Scores:',
          style: TextStyle(
            fontSize: 10,
            fontWeight: FontWeight.w600,
            color: Colors.grey.shade600,
          ),
        ),
        const SizedBox(height: 6),
        Row(
          children: [
            Expanded(
              child: _buildModelTag(
                'LSTM',
                ((lstmScore['lstm_pow_confidence'] ?? 0) as num) * 100,
                const Color(0xFF1976D2),
              ),
            ),
            const SizedBox(width: 6),
            Expanded(
              child: _buildModelTag(
                'IF',
                (1 - ((ifScore['if_fraud_risk_score'] ?? 0) as num)) * 100,
                const Color(0xFF7E57C2),
              ),
            ),
            const SizedBox(width: 6),
            Expanded(
              child: _buildModelTag(
                'GBM',
                (1 - ((gbmScore['gbm_fraud_probability'] ?? 0) as num)) * 100,
                const Color(0xFFF57C00),
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildModelTag(String name, double percentage, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(4),
      ),
      child: Column(
        children: [
          Text(
            name,
            style: TextStyle(
              fontSize: 9,
              fontWeight: FontWeight.w700,
              color: color,
            ),
          ),
          Text(
            '${percentage.toStringAsFixed(0)}%',
            style: TextStyle(
              fontSize: 10,
              fontWeight: FontWeight.w600,
              color: color,
            ),
          ),
        ],
      ),
    );
  }
}
