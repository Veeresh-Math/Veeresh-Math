#!/usr/bin/env python3
import os
import re

# Apple palette mapping
PALETTE = {
    "#0c0a08": "#0f1218",
    "#13110e": "#1a1d23",
    "#1b1814": "#242933",
    "#2b2620": "#3a3f48",
    "#efe6d6": "#f5f5f7",
    "#f4eee4": "#f5f5f7",
    "#9a9080": "#a1a1aa",
    "#8f897d": "#86868b",
    "#9db87a": "#30d158",
    "#d0b070": "#ffd60a",
    "#d29a6e": "#ff9f0a",
    "#b8c4a0": "#63e6be",
    "#c09080": "#ff6b6b",
    "#c9a06e": "#ffd60a",
    "#6f8f5a": "#30d158",
    "#ff6b5e": "#ff453a",
    "#c08070": "#ff9f0a",
    "#3a342c": "#3a3f48",
}

LIGHT_PALETTE = {
    "#0c0a08": "#ffffff",
    "#13110e": "#f5f5f7",
    "#1b1814": "#e8e8ed",
    "#2b2620": "#d2d2d7",
    "#efe6d6": "#1d1d1f",
    "#f4eee4": "#1d1d1f",
    "#9a9080": "#6e6e73",
    "#8f897d": "#86868b",
    "#9db87a": "#248a3d",
    "#d0b070": "#b8860b",
    "#d29a6e": "#c25600",
    "#b8c4a0": "#00a88e",
    "#c09080": "#c41e3a",
    "#c9a06e": "#b8860b",
    "#6f8f5a": "#248a3d",
    "#ff6b5e": "#ff3b30",
    "#c08070": "#ff9500",
    "#3a342c": "#d2d2d7",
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

def process_directory(base_dir, palette, subfolder=''):
    count = 0
    target_dir = os.path.join(base_dir, subfolder) if subfolder else base_dir
    if os.path.exists(target_dir):
        for filename in os.listdir(target_dir):
            if filename.endswith('.svg'):
                filepath = os.path.join(target_dir, filename)
                if process_file(filepath, palette):
                    count += 1
                    print(f"✓ {os.path.join(subfolder, filename) if subfolder else filename}")
    return count

def main():
    base_dir = os.path.dirname(__file__)
    
    total_dark = 0
    total_light = 0
    
    # Main assets folder
    total_dark += process_directory(os.path.join(base_dir, 'assets'), PALETTE)
    total_light += process_directory(os.path.join(base_dir, 'assets'), LIGHT_PALETTE, 'light')
    
    # Veeresh-Math assets folder
    total_dark += process_directory(os.path.join(base_dir, 'Veeresh-Math', 'assets'), PALETTE)
    total_light += process_directory(os.path.join(base_dir, 'Veeresh-Math', 'assets'), LIGHT_PALETTE, 'light')
    
    print(f"\n✅ Complete! Updated {total_dark} dark mode SVGs and {total_light} light mode SVGs")

if __name__ == '__main__':
    main()