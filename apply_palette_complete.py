#!/usr/bin/env python3
import os
import re

# Apple Dark Mode Palette
DARK_PALETTE = {
    # Backgrounds
    "#0c0a08": "#0f1218",
    "#13110e": "#1a1d23",
    "#1b1814": "#242933",
    "#2b2620": "#3a3f48",
    "#3a342c": "#3a3f48",
    
    # Text
    "#efe6d6": "#f5f5f7",
    "#f4eee4": "#f5f5f7",
    "#9a9080": "#a1a1aa",
    "#8f897d": "#86868b",
    
    # Accents - Apple System Colors
    "#9db87a": "#30d158",
    "#d0b070": "#ffd60a",
    "#d29a6e": "#ff9f0a",
    "#b8c4a0": "#63e6be",
    "#c09080": "#ff6b6b",
    "#c9a06e": "#ffd60a",
    "#6f8f5a": "#30d158",
    
    # Window controls
    "#ff6b5e": "#ff453a",
    "#c08070": "#ff9f0a",
    
    # Gradient stops
    "#9db87a": "#30d158",
}

# Apple Light Mode Palette
LIGHT_PALETTE = {
    # Backgrounds - warm sepia → clean Apple light
    "#dad7cc": "#f5f5f7",
    "#ece9e0": "#ffffff",
    "#e4e1d7": "#f5f5f7",
    "#0b0b0a": "#1d1d1f",
    
    # Borders
    "#d3cec1": "#d2d2d7",
    "#131110": "#1d1d1f",
    
    # Text
    "#5f5c54": "#6e6e73",
    
    # Accents - darker for contrast in light
    "#1f6244": "#248a3d",
    "#b3261e": "#ff3b30",
}

def replace_colors(content, palette):
    hex_pattern = re.compile(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
    def replace_match(match):
        hex_color = match.group(0).lower()
        if len(hex_color) == 4:
            hex_color = '#' + ''.join(c * 2 for c in hex_color[1:])
        return palette.get(hex_color, match.group(0))
    return hex_pattern.sub(replace_match, content)

def process_file(filepath, palette):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        new_content = replace_colors(content, palette)
        if content != new_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"Error {filepath}: {e}")
        return False

def main():
    base_dir = os.path.dirname(__file__)
    total = 0
    
    # Process all dark mode SVGs
    for root, dirs, files in os.walk(os.path.join(base_dir, 'assets')):
        for filename in files:
            if filename.endswith('.svg'):
                filepath = os.path.join(root, filename)
                is_light = 'light' in root
                palette = LIGHT_PALETTE if is_light else DARK_PALETTE
                if process_file(filepath, palette):
                    total += 1
                    rel_path = os.path.relpath(filepath, base_dir)
                    print(f"✓ Updated: {rel_path}")
    
    # Process Veeresh-Math folder
    for root, dirs, files in os.walk(os.path.join(base_dir, 'Veeresh-Math', 'assets')):
        for filename in files:
            if filename.endswith('.svg'):
                filepath = os.path.join(root, filename)
                is_light = 'light' in root
                palette = LIGHT_PALETTE if is_light else DARK_PALETTE
                if process_file(filepath, palette):
                    total += 1
                    rel_path = os.path.relpath(filepath, base_dir)
                    print(f"✓ Updated: {rel_path}")
    
    print(f"\n✅ Complete! Applied Apple palette to {total} SVG files.")

if __name__ == '__main__':
    main()