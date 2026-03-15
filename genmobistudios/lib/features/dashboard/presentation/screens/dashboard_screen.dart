import 'package:flutter/material.dart';
import '../../../../core/constants/app_colors.dart';

class _DummyProject {
  final String title;
  final String description;
  final IconData icon;
  final String status;
  final String lastEdited;
  final List<Color> gradient;

  _DummyProject({
    required this.title,
    required this.description,
    required this.icon,
    required this.status,
    required this.lastEdited,
    required this.gradient,
  });
}

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final List<_DummyProject> dummyProjects = [
      _DummyProject(
        title: "E-Commerce App",
        description: "A complete shopping platform template.",
        icon: Icons.shopping_bag_outlined,
        status: "Deployed",
        lastEdited: "2 hours ago",
        gradient: [const Color(0xFF6366F1), const Color(0xFF4F46E5)],
      ),
      _DummyProject(
        title: "Health Tracker SDK",
        description: "Wearable health metric ingestion service.",
        icon: Icons.monitor_heart_outlined,
        status: "In Progress",
        lastEdited: "1 day ago",
        gradient: [const Color(0xFF10B981), const Color(0xFF059669)],
      ),
      _DummyProject(
        title: "Banking Dashboard",
        description: "Enterprise finance management dashboard.",
        icon: Icons.account_balance_wallet_outlined,
        status: "Draft",
        lastEdited: "3 days ago",
        gradient: [const Color(0xFFF59E0B), const Color(0xFFD97706)],
      ),
      _DummyProject(
        title: "Social Media Clone",
        description: "Real-time chat, feed, and video sharing.",
        icon: Icons.people_alt_outlined,
        status: "Failed",
        lastEdited: "1 week ago",
        gradient: [const Color(0xFFEF4444), const Color(0xFFDC2626)],
      ),
    ];

    return Padding(
      padding: const EdgeInsets.all(40.0),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            "Overview",
            style: TextStyle(
              fontSize: 32,
              fontWeight: FontWeight.bold,
              color: AppColors.textPrimary,
              letterSpacing: -0.5,
            ),
          ),
          const SizedBox(height: 32),
          const Text(
            "Recent Projects",
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.w600,
              color: AppColors.textPrimary,
            ),
          ),
          const SizedBox(height: 24),
          Expanded(
            child: GridView.builder(
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 3,
                crossAxisSpacing: 20,
                mainAxisSpacing: 20,
                mainAxisExtent: 200,
              ),
              itemCount: dummyProjects.length,
              itemBuilder: (context, index) {
                return _PremiumProjectCard(project: dummyProjects[index]);
              },
            ),
          ),
        ],
      ),
    );
  }
}

class _PremiumProjectCard extends StatefulWidget {
  final _DummyProject project;
  const _PremiumProjectCard({required this.project});

  @override
  State<_PremiumProjectCard> createState() => _PremiumProjectCardState();
}

class _PremiumProjectCardState extends State<_PremiumProjectCard> {
  bool _isHovered = false;

  Color _getStatusColor(String status) {
    switch (status) {
      case "Deployed":
        return const Color(0xFF10B981);
      case "In Progress":
        return const Color(0xFF3B82F6);
      case "Failed":
        return const Color(0xFFEF4444);
      default:
        return AppColors.textSecondary;
    }
  }

  @override
  Widget build(BuildContext context) {
    final statusColor = _getStatusColor(widget.project.status);
    return MouseRegion(
      onEnter: (_) => setState(() => _isHovered = true),
      onExit: (_) => setState(() => _isHovered = false),
      cursor: SystemMouseCursors.click,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        curve: Curves.easeOutCubic,
        decoration: BoxDecoration(
          color: _isHovered ? AppColors.surfaceLight : AppColors.surface,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: _isHovered
                ? AppColors.border.withOpacity(0.8)
                : AppColors.border.withOpacity(0.4),
            width: 1,
          ),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(_isHovered ? 0.3 : 0.1),
              blurRadius: _isHovered ? 20 : 10,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header Row
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      colors: widget.project.gradient,
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                    ),
                    borderRadius: BorderRadius.circular(10),
                    boxShadow: [
                      BoxShadow(
                        color: widget.project.gradient[0].withOpacity(0.4),
                        blurRadius: 8,
                        offset: const Offset(0, 3),
                      ),
                    ],
                  ),
                  child: Icon(widget.project.icon, color: Colors.white, size: 20),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: statusColor.withOpacity(0.15),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(color: statusColor.withOpacity(0.3)),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Container(
                        width: 5,
                        height: 5,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          color: statusColor,
                        ),
                      ),
                      const SizedBox(width: 5),
                      Text(
                        widget.project.status,
                        style: TextStyle(
                          color: statusColor,
                          fontSize: 11,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            // Title
            Text(
              widget.project.title,
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: AppColors.textPrimary,
                letterSpacing: -0.2,
              ),
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
            const SizedBox(height: 4),
            // Description
            Text(
              widget.project.description,
              style: const TextStyle(
                fontSize: 12,
                color: AppColors.textSecondary,
                height: 1.4,
              ),
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
            ),
            const Spacer(),
            // Footer
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Flexible(
                  child: Text(
                    "Edited ${widget.project.lastEdited}",
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      fontSize: 11,
                      color: AppColors.textSecondary,
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                // Avatar stack
                SizedBox(
                  width: 52,
                  height: 24,
                  child: Stack(
                    children: [
                      Positioned(right: 0, child: _buildAvatar("T", const Color(0xFFF43F5E))),
                      Positioned(right: 12, child: _buildAvatar("J", const Color(0xFF8B5CF6))),
                      Positioned(right: 24, child: _buildAvatar("A", const Color(0xFF3B82F6))),
                    ],
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildAvatar(String letter, Color color) {
    return Container(
      width: 24,
      height: 24,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: color,
        border: Border.all(
          color: _isHovered ? AppColors.surfaceLight : AppColors.surface,
          width: 2,
        ),
      ),
      child: Center(
        child: Text(
          letter,
          style: const TextStyle(
            color: Colors.white,
            fontSize: 9,
            fontWeight: FontWeight.bold,
          ),
        ),
      ),
    );
  }
}
