// Winnux 0.1 classic bottom panel.
// Menu/search on the left, icons-only tasks, system tray and clock on the right.
// Virtual desktop pager is intentionally omitted from the first-run layout.

var panel = new Panel
var panelScreen = panel.screen

panel.location = "bottom"
panel.height = 2 * Math.ceil(gridUnit * 2.5 / 2)

// Keep the panel full-width (no floating centered dock) for Windows-familiar users.
if (panel.formFactor === "horizontal") {
    panel.alignment = "left"
    panel.minimumLength = 0
    panel.maximumLength = Infinity
}

// Left: application menu (Kickoff is branded separately where possible).
panel.addWidget("org.kde.plasma.kickoff")

// Center-left: icons-only task manager with room for pinned apps.
panel.addWidget("org.kde.plasma.icontasks")
panel.addWidget("org.kde.plasma.marginsseparator")

// Right: tray (network, sound, battery, notifications) and clock.
panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
