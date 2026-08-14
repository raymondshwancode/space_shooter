"""Fix PNG iCCP warning by removing incorrect sRGB profiles."""

import os
import sys
from pathlib import Path

# Try to import Pillow, with installation instruction if not available
try:
    from PIL import Image
except ImportError:
    print("Pillow is required. Install with: pip install Pillow")
    sys.exit(1)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from settings import IMAGE_DIR


def fix_png_profile(image_path):
    """Remove iCCP chunk from PNG file to eliminate libpng warning."""
    try:
        img = Image.open(image_path)
        # Remove the iCCP profile data
        data = list(img.getdata())
        image_without_profile = Image.new(img.mode, img.size)
        image_without_profile.putdata(data)
        
        # Save without ICC profile
        image_without_profile.save(image_path, "PNG")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to fix {image_path}: {e}")
        return False


def main():
    """Fix all PNG files in the assets/images directory."""
    if not os.path.exists(IMAGE_DIR):
        print(f"[ERROR] Image directory not found: {IMAGE_DIR}")
        sys.exit(1)
    
    png_files = list(Path(IMAGE_DIR).glob("*.png"))
    
    if not png_files:
        print(f"No PNG files found in {IMAGE_DIR}")
        return
    
    print(f"Found {len(png_files)} PNG file(s). Fixing iCCP profiles...\n")
    
    fixed_count = 0
    for png_path in png_files:
        if fix_png_profile(str(png_path)):
            print(f"✓ Fixed: {png_path.name}")
            fixed_count += 1
        else:
            print(f"✗ Failed: {png_path.name}")
    
    print(f"\nCompleted: {fixed_count}/{len(png_files)} files fixed")


if __name__ == "__main__":
    main()
