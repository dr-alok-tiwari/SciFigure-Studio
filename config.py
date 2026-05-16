"""
SciFigure Studio v2 — Central Configuration
Author: Dr Alok Tiwari, Goa Institute of Management
"""

APP_NAME    = "SciFigure Studio"
APP_VERSION = "2.0"
APP_AUTHOR  = "Dr Alok Tiwari"
APP_AFFIL   = "Goa Institute of Management, Goa, India"
COPYRIGHT   = "© Dr Alok Tiwari. Educational and research-use prototype."

# Brand palette
C = {
    "primary":   "#1E6F9F",
    "teal":      "#2CBBB4",
    "purple":    "#8B5CF6",
    "green":     "#38A169",
    "amber":     "#D69E2E",
    "red":       "#E53E3E",
    "dark":      "#1A2332",
    "mid":       "#4A5568",
    "light":     "#9CA3AF",
    "bg":        "#F4F8FB",
    "bg_card":   "#FFFFFF",
    "border":    "#D1E4F0",
}

# Canvas size presets (width px, height px)
CANVAS_PRESETS = {
    "Manuscript Figure – Single Column (88 mm)":  (528, 396),
    "Manuscript Figure – Double Column (174 mm)": (760, 570),
    "Graphical Abstract (170×100 mm)":            (680, 400),
    "Poster Section A4":                          (794, 560),
    "Presentation Slide 16:9":                    (960, 540),
    "Square (Instagram / Social)":               (600, 600),
    "Custom":                                     None,
}

# Poster themes
POSTER_THEMES = {
    "Blue Scientific": {
        "bg": "#EFF6FF", "header": "#1E6F9F", "accent": "#2CBBB4",
        "text": "#1A2332", "card_bg": "#FFFFFF",
    },
    "Teal Medical": {
        "bg": "#F0FFFE", "header": "#0D9488", "accent": "#3B82F6",
        "text": "#134E4A", "card_bg": "#FFFFFF",
    },
    "Purple AI": {
        "bg": "#F5F3FF", "header": "#6B46C1", "accent": "#8B5CF6",
        "text": "#1E1B4B", "card_bg": "#FFFFFF",
    },
    "Minimal Grayscale": {
        "bg": "#F9FAFB", "header": "#1F2937", "accent": "#6B7280",
        "text": "#111827", "card_bg": "#FFFFFF",
    },
    "Warm Institutional": {
        "bg": "#FFF8F0", "header": "#B45309", "accent": "#D97706",
        "text": "#1C1917", "card_bg": "#FFFFFF",
    },
}

# Chart color sequences
PALETTE_MAIN = ["#1E6F9F", "#2CBBB4", "#8B5CF6", "#38A169", "#D69E2E", "#E53E3E", "#DD6B20"]
