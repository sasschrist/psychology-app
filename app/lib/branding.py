import os

APP_NAME = os.getenv("APP_NAME", "Psychology Sessions")

PALETTE = {
    "primary": "#4F46E5",
    "secondary": "#10B981",
    "accent": "#F59E0B",
    "bg": "#FFFFFF",
    "bg_alt": "#F5F7FB",
    "text": "#0F172A",
    "muted": "#64748B",
    "danger": "#EF4444",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "card": "#FFFFFF",
    "border": "#E5E7EB",
}

FONTS = {"heading": "Inter", "body": "Merriweather"}

THEMES = {
    "light": {"background": "#FFFFFF", "text": "#0F172A", "card": "#FFFFFF", "border": "#E5E7EB"},
    "dark": {"background": "#0B1220", "text": "#E5E7EB", "card": "#111827", "border": "#1F2937"},
}
