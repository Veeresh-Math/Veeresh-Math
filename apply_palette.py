#!/usr/bin/env python3
import os
import re

# Apple palette mapping
PALETTE = {
    # Dark mode base colors
    "#0c0a08": "#0f1218",  # warm charcoal → Apple dark background
    "#13110e": "#1a1d23",  # card → Apple secondary background
    "#1b1814": "#242933",  # raised → Apple tertiary background
    "#2b2620": "#3a3f48",  # borders → Apple border
    "#efe6d6": "#f5f5f7",  # cream → Apple text primary
    "#f4eee4": "#f5f5f7",  # light cream → Apple text primary
    "#9a9080": "#a1a1aa",  # muted → Apple text secondary
    "#8f897d": "#86868b",  # dim → Apple text tertiary
    
    # Accent colors - Apple system colors
    "#9db87a": "#30d158",  # sage → Apple green
    "#d0b070": "#ffd60a",  # gold → Apple yellow
    "#d29a6e": "#ff9f0a",  # copper → Apple orange
    "#b8c4a0": "#63e6be",  # moss → Apple mint
    "#c09080": "#ff6b6b",  # clay → Apple red
    "#c9a06e": "#ffd60a",  # mustard → Apple yellow
    "#6f8f5a": "#30d158",  # dark sage → Apple green
    
    # Terminal window controls
    "#ff6b5e": "#ff453a",  # red button → Apple system red
    "#c08070": "#ff9f0a",  # orange button → Apple system orange
}

# Light mode palette
LIGHT_PALETTE = {
    "#0c0a08": "#ffffff",  # dark bg → light bg
    "#13110e": "#f5f5f7",  # card → light card
    "#1b1814": "#e8e8ed",  # raised → light raised
    "#2b2620": "#d2d2d7",  # borders → light border
    "#efe6d6": "#1d1d1f",  # cream → dark text
    "#f4eee4": "#1d1d1f",  # light cream → dark text
    "#9a9080": "#6e6e73",  # muted → dark muted
    "#8f897d": "#86868b",  # dim → dark dim
    
    # Accents stay vibrant in light mode
    "#9db87a": "#248a3d",  # sage → darker green for light
    "#d0b070": "#b8860b",  # gold → darker yellow
    "#d29a6e": "#c25600",  # copper → darker orange
    "#b8c4a0": "#00a88e",  # moss → darker mint
    "#c09080": "#c41e3a",  # clay → darker red
    "#c9a06e": "#b8860b",  # mustard → darker yellow
    "#6f8f5a": "#248a3d",  # dark sage → darker green
    
    "#ff6b5e": "#ff3b30",
    "#c08070": "#ff9500",
}

def replace_colors(content, palette):
    """Replace all hex colors in content using palette mapping."""
    # Find all hex color patterns
    hex_pattern = re.compile(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
    
    def replace_match(match):
        hex_color = match.group(0).lower()
        # Expand 3-digit hex to 6-digit
        if len(hex_color) == 4:
            hex_color = '#' + ''.join(c * 2 for c in hex_color[1:])
        return palette.get(hex_color, match.group(0))
    
    return hex_pattern.sub(replace_match, content)

def process_file(filepath, palette, dry_run=False):
    """Process a single SVG file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = replace_colors(content, palette)
        
        if content != new_content:
            if not dry_run:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
            print(f"✓ Updated: {os.path.basename(filepath)}")
            return True
        return False
    except Exception as e:
        print(f"✗ Error processing {filepath}: {e}")
        return False

def main():
    assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
    light_dir = os.path.join(assets_dir, 'light')
    
    # Process dark mode SVGs
    dark_count = 0
    if os.path.exists(assets_dir):
        for filename in os.listdir(assets_dir):
            if filename.endswith('.svg'):
                filepath = os.path.join(assets_dir, filename)
                if process_file(filepath, PALETTE):
                    dark_count += 1
    
    # Process light mode SVGs
    light_count = 0
    if os.path.exists(light_dir):
        for filename in os.listdir(light_dir):
            if filename.endswith('.svg'):
                filepath = os.path.join(light_dir, filename)
                if process_file(filepath, LIGHT_PALETTE):
                    light_count += 1
    
    print(f"\n✅ Done! Updated {dark_count} dark mode SVGs and {light_count} light mode SVGs")

if __name__ == '__main__':
    main()