import 'package:flutter/material.dart';
import '../../../../core/constants/app_colors.dart';

class PromptPanelScreen extends StatefulWidget {
  const PromptPanelScreen({super.key});

  @override
  State<PromptPanelScreen> createState() => _PromptPanelScreenState();
}

class _PromptPanelScreenState extends State<PromptPanelScreen> {
  final TextEditingController _promptController = TextEditingController();

  @override
  void dispose() {
    _promptController.dispose();
    super.dispose();
  }

  void _onGenerate(BuildContext context) {
    if (_promptController.text.trim().isNotEmpty) {
      Navigator.pushNamed(context, '/agent_activity');
    }
  }

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final isSmall = constraints.maxWidth < 500;
        final isMedium = constraints.maxWidth < 800;

        // Card width: full width with padding on small, max 640 on larger
        final cardWidth = isSmall
            ? constraints.maxWidth
            : isMedium
                ? constraints.maxWidth * 0.85
                : 640.0;

        final cardPadding = isSmall ? 20.0 : 32.0;
        final titleFontSize = isSmall ? 14.0 : 16.0;
        final textFieldLines = isSmall ? 6 : 8;

        return SingleChildScrollView(
          padding: EdgeInsets.symmetric(
            horizontal: isSmall ? 16 : 24,
            vertical: isSmall ? 24 : 40,
          ),
          child: Center(
            child: Container(
              width: cardWidth,
              padding: EdgeInsets.all(cardPadding),
              decoration: BoxDecoration(
                color: AppColors.surface,
                borderRadius: BorderRadius.circular(isSmall ? 12 : 16),
                border: Border.all(color: AppColors.border),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withOpacity(0.4),
                    blurRadius: 24,
                    offset: const Offset(0, 8),
                  ),
                ],
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Header
                  Text(
                    'Describe your mobile app features, UI style, and backend requirements...',
                    style: TextStyle(
                      fontSize: titleFontSize,
                      fontWeight: FontWeight.w500,
                      color: AppColors.textPrimary,
                    ),
                  ),
                  const SizedBox(height: 16),

                  // Text field
                  TextField(
                    controller: _promptController,
                    maxLines: textFieldLines,
                    style: const TextStyle(
                      color: AppColors.textPrimary,
                      fontSize: 14,
                    ),
                    decoration: InputDecoration(
                      hintText: 'E.g. A crypto tracking app with dark mode...',
                      hintStyle: const TextStyle(
                        color: AppColors.textSecondary,
                        fontSize: 14,
                      ),
                      filled: true,
                      fillColor: AppColors.background,
                      contentPadding: const EdgeInsets.all(16),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(10),
                        borderSide: const BorderSide(color: AppColors.border),
                      ),
                      enabledBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(10),
                        borderSide: const BorderSide(color: AppColors.border),
                      ),
                      focusedBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(10),
                        borderSide: const BorderSide(
                          color: AppColors.primary,
                          width: 1.5,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),

                  // Footer row
                  if (isSmall)
                    _buildSmallFooter(context)
                  else
                    _buildLargeFooter(context),
                ],
              ),
            ),
          ),
        );
      },
    );
  }

  Widget _buildLargeFooter(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        const Text(
          '2,400 tokens left',
          style: TextStyle(color: AppColors.textSecondary, fontSize: 13),
        ),
        _buildGenerateButton(context),
      ],
    );
  }

  Widget _buildSmallFooter(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Text(
          '2,400 tokens left',
          style: TextStyle(color: AppColors.textSecondary, fontSize: 12),
          textAlign: TextAlign.center,
        ),
        const SizedBox(height: 12),
        _buildGenerateButton(context, fullWidth: true),
      ],
    );
  }

  Widget _buildGenerateButton(BuildContext context, {bool fullWidth = false}) {
    return MouseRegion(
      cursor: SystemMouseCursors.click,
      child: GestureDetector(
        onTap: () => _onGenerate(context),
        child: Container(
          height: 42,
          width: fullWidth ? double.infinity : null,
          padding: const EdgeInsets.symmetric(horizontal: 24),
          decoration: BoxDecoration(
            gradient: const LinearGradient(
              colors: [AppColors.primary, AppColors.accent],
              begin: Alignment.centerLeft,
              end: Alignment.centerRight,
            ),
            borderRadius: BorderRadius.circular(21),
            boxShadow: [
              BoxShadow(
                color: AppColors.accent.withOpacity(0.4),
                blurRadius: 12,
                offset: const Offset(0, 4),
              ),
            ],
          ),
          child: const Row(
            mainAxisSize: MainAxisSize.min,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(Icons.auto_awesome, color: Colors.white, size: 16),
              SizedBox(width: 8),
              Text(
                'Generate Application',
                style: TextStyle(
                  color: Colors.white,
                  fontWeight: FontWeight.bold,
                  fontSize: 14,
                  letterSpacing: 0.5,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
