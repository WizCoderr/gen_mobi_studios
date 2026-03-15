import 'package:flutter/material.dart';
import '../../../../core/constants/app_colors.dart';

class DesktopShell extends StatefulWidget {
  final Widget child;
  
  const DesktopShell({super.key, required this.child});

  @override
  State<DesktopShell> createState() => _DesktopShellState();
}

class _DesktopShellState extends State<DesktopShell> {
  int _selectedIndex = 0;

  void _onItemTapped(int index) {
    setState(() {
      _selectedIndex = index;
    });

    switch (index) {
      case 0:
        Navigator.pushReplacementNamed(context, '/');
        break;
      case 1:
        Navigator.pushReplacementNamed(context, '/new_project');
        break;
      case 2:
        Navigator.pushReplacementNamed(context, '/'); // Using dashboard for "My Projects" for now
        break;
    }
  }

  @override
  Widget build(BuildContext context) {
    // Determine active index based on route, though manual tracking could work
    final route = ModalRoute.of(context)?.settings.name;
    if (route == '/') _selectedIndex = 0;
    if (route == '/new_project') _selectedIndex = 1;

    return Scaffold(
      backgroundColor: AppColors.background,
      body: Row(
        children: [
          _buildSidebar(context),
          Expanded(
            child: Column(
              children: [
                _buildTopAppBar(context),
                Expanded(
                  child: widget.child,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSidebar(BuildContext context) {
    return Container(
      width: 80,
      decoration: const BoxDecoration(
        color: AppColors.background,
        border: Border(
          right: BorderSide(color: AppColors.border, width: 1),
        ),
      ),
      child: Column(
        children: [
          const SizedBox(height: 32),
          _sidebarIcon(Icons.grid_view_rounded, isSelected: _selectedIndex == 0, onTap: () => _onItemTapped(0)),
          const SizedBox(height: 24),
          _sidebarIcon(Icons.add_box, isSelected: _selectedIndex == 1, onTap: () => _onItemTapped(1)),
          const SizedBox(height: 24),
          _sidebarIcon(Icons.folder, isSelected: _selectedIndex == 2, onTap: () => _onItemTapped(2)),
          const SizedBox(height: 24),
          _sidebarIcon(Icons.ondemand_video, onTap: () => Navigator.pushNamed(context, '/preview')),
          const Spacer(),
          _sidebarIcon(Icons.settings),
          const SizedBox(height: 32),
        ],
      ),
    );
  }

  Widget _sidebarIcon(IconData icon, {bool isSelected = false, VoidCallback? onTap}) {
    return _HoverIcon(icon: icon, isSelected: isSelected, onTap: onTap);
  }

  Widget _buildTopAppBar(BuildContext context) {
    return Container(
      height: 72,
      padding: const EdgeInsets.symmetric(horizontal: 32),
      decoration: const BoxDecoration(
        color: AppColors.background,
        border: Border(
          bottom: BorderSide(color: AppColors.border, width: 1),
        ),
      ),
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: Row(
          children: [
            ShaderMask(
              shaderCallback: (bounds) => const LinearGradient(
                colors: [AppColors.textPrimary, AppColors.textSecondary],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ).createShader(bounds),
              child: const Text(
                "GenMobi.Studio",
                style: TextStyle(
                  fontSize: 22,
                  fontWeight: FontWeight.w800,
                  color: Colors.white,
                  letterSpacing: 0.5,
                ),
              ),
            ),
            const SizedBox(width: 24),
            _headerTextBtn("Project Selector", Icons.keyboard_arrow_down),
            const SizedBox(width: 8),
            // Search bar
            Container(
              width: 320, // Give it a fixed width in the scrolling row
              height: 40,
              decoration: BoxDecoration(
                color: AppColors.surface,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: AppColors.border.withOpacity(0.5)),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withOpacity(0.2),
                    blurRadius: 4,
                    offset: const Offset(0, 2),
                  ),
                ],
              ),
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Row(
                children: [
                  const Icon(Icons.search, size: 18, color: AppColors.textSecondary),
                  const SizedBox(width: 12),
                  const Expanded(
                    child: TextField(
                      decoration: InputDecoration(
                        hintText: "Search architecture, modules, or logs... (Cmd+K)",
                        hintStyle: TextStyle(color: AppColors.textSecondary, fontSize: 13),
                        border: InputBorder.none,
                        isDense: true,
                        contentPadding: EdgeInsets.zero,
                      ),
                      style: TextStyle(color: AppColors.textPrimary, fontSize: 13),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 16),
            _iconBtn(Icons.notifications_none_outlined),
            const SizedBox(width: 8),
            _iconBtn(Icons.help_outline),
            const SizedBox(width: 24),
            _buildGenerateAppBtn(context),
            const SizedBox(width: 32),
            Container(
              width: 36,
              height: 36,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: const LinearGradient(
                  colors: [AppColors.primary, AppColors.accent],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
                boxShadow: [
                  BoxShadow(
                    color: AppColors.accent.withOpacity(0.3),
                    blurRadius: 8,
                    offset: const Offset(0, 2),
                  ),
                ],
              ),
              child: const Center(
                child: Text(
                  "W", // Placeholder for user initials
                  style: TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _iconBtn(IconData icon) {
    return _HoverIconButton(icon: icon);
  }

  Widget _buildGenerateAppBtn(BuildContext context) {
    return MouseRegion(
      cursor: SystemMouseCursors.click,
      child: GestureDetector(
        onTap: () => Navigator.pushNamed(context, '/prompt_panel'),
        child: Container(
          height: 38,
          padding: const EdgeInsets.symmetric(horizontal: 24),
          decoration: BoxDecoration(
            gradient: const LinearGradient(
              colors: [AppColors.primary, AppColors.accent],
              begin: Alignment.centerLeft,
              end: Alignment.centerRight,
            ),
            borderRadius: BorderRadius.circular(19),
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
            children: [
              Icon(Icons.auto_awesome, color: Colors.white, size: 16),
              SizedBox(width: 8),
              Text(
                "Generate App",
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

  Widget _headerTextBtn(String text, IconData icon) {
    return _HoverHeaderBtn(text: text, icon: icon);
  }
}

class _HoverIcon extends StatefulWidget {
  final IconData icon;
  final bool isSelected;
  final VoidCallback? onTap;

  const _HoverIcon({required this.icon, required this.isSelected, this.onTap});

  @override
  State<_HoverIcon> createState() => _HoverIconState();
}

class _HoverIconState extends State<_HoverIcon> {
  bool _isHovered = false;

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      onEnter: (_) => setState(() => _isHovered = true),
      onExit: (_) => setState(() => _isHovered = false),
      cursor: SystemMouseCursors.click,
      child: GestureDetector(
        onTap: widget.onTap,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 200),
          curve: Curves.easeInOut,
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: widget.isSelected
                ? AppColors.surfaceLight
                : (_isHovered ? AppColors.surface : Colors.transparent),
            borderRadius: BorderRadius.circular(14),
            border: Border.all(
              color: widget.isSelected
                  ? AppColors.border
                  : Colors.transparent,
              width: 1,
            ),
          ),
          child: Icon(
            widget.icon,
            color: widget.isSelected
                ? AppColors.primary
                : (_isHovered ? AppColors.textPrimary : AppColors.textSecondary),
            size: 24,
          ),
        ),
      ),
    );
  }
}

class _HoverIconButton extends StatefulWidget {
  final IconData icon;

  const _HoverIconButton({required this.icon});

  @override
  State<_HoverIconButton> createState() => _HoverIconButtonState();
}

class _HoverIconButtonState extends State<_HoverIconButton> {
  bool _isHovered = false;

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      onEnter: (_) => setState(() => _isHovered = true),
      onExit: (_) => setState(() => _isHovered = false),
      cursor: SystemMouseCursors.click,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: const EdgeInsets.all(8),
        decoration: BoxDecoration(
          color: _isHovered ? AppColors.surfaceLight : Colors.transparent,
          borderRadius: BorderRadius.circular(8),
        ),
        child: Icon(
          widget.icon,
          color: _isHovered ? AppColors.textPrimary : AppColors.textSecondary,
          size: 22,
        ),
      ),
    );
  }
}

class _HoverHeaderBtn extends StatefulWidget {
  final String text;
  final IconData icon;

  const _HoverHeaderBtn({required this.text, required this.icon});

  @override
  State<_HoverHeaderBtn> createState() => _HoverHeaderBtnState();
}

class _HoverHeaderBtnState extends State<_HoverHeaderBtn> {
  bool _isHovered = false;

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      onEnter: (_) => setState(() => _isHovered = true),
      onExit: (_) => setState(() => _isHovered = false),
      cursor: SystemMouseCursors.click,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 12),
        decoration: BoxDecoration(
          color: _isHovered ? AppColors.surface : Colors.transparent,
          borderRadius: BorderRadius.circular(8),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              widget.text,
              style: TextStyle(
                color: _isHovered ? AppColors.textPrimary : AppColors.textSecondary,
                fontSize: 14,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(width: 4),
            Icon(
              widget.icon,
              size: 18,
              color: _isHovered ? AppColors.textPrimary : AppColors.textSecondary,
            ),
          ],
        ),
      ),
    );
  }
}
