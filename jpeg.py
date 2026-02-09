import os
import sys
import time
from pathlib import Path
from pdf2image import convert_from_path

# FIX: Import the exception directly from the submodule to avoid ImportError
try:
    from pdf2image.exceptions import PDFInfoNotInstalledError
except ImportError:
    # Fallback: If the submodule import fails, define a dummy exception 
    # so the code doesn't crash on import.
    class PDFInfoNotInstalledError(Exception):
        pass

from PIL import Image

# ==========================================
# CONFIGURATION
# ==========================================
TARGET_DPI = 600 
JPEG_QUALITY = 100 
JPEG_SUBSAMPLING = 0

def convert_pdf_to_extreme_quality_jpg(pdf_path, output_folder):
    """
    Converts a PDF to a series of High-Quality JPEG images.
    """
    
    # 1. Validate Input
    if not os.path.exists(pdf_path):
        print(f"Error: The file '{pdf_path}' was not found.")
        print(f"Please place a PDF file named '{pdf_path}' in this folder.")
        return

    filename = Path(pdf_path).stem
    output_dir = Path(output_folder)
    
    # 2. Create Output Directory
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print(f"Error creating directory: {e}")
        return

    print(f"--- Starting Conversion ---")
    print(f"Input: {pdf_path}")
    print(f"Target DPI: {TARGET_DPI}")
    
    start_time = time.time()

    try:
        print("Rendering PDF pages... (This may take a moment)")
        
        # Reduced thread count to 2 for mobile/Termux stability
        images = convert_from_path(
            pdf_path, 
            dpi=TARGET_DPI,
            thread_count=2, 
            fmt='jpeg' 
        )

        print(f"PDF rendered. Saving {len(images)} pages to disk...")

        pad_width = len(str(len(images)))

        for i, image in enumerate(images):
            page_num = i + 1
            image_name = f"{filename}_page_{str(page_num).zfill(pad_width)}.jpg"
            save_path = output_dir / image_name

            image.save(
                save_path, 
                'JPEG', 
                quality=JPEG_QUALITY, 
                subsampling=JPEG_SUBSAMPLING, 
                optimize=True
            )
            
            print(f"Saved: {save_path}")

    except PDFInfoNotInstalledError:
        print("\nCRITICAL ERROR: Poppler is not installed.")
        print("Run this command in Termux to fix it:")
        print("pkg install poppler")
    except MemoryError:
        print("\nERROR: Out of Memory.")
        print("Termux has limited RAM. Try lowering TARGET_DPI to 300 in the code.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        # Check if it's the poppler error disguised as a generic exception
        if "poppler" in str(e).lower():
             print("Hint: This looks like a missing Poppler error. Run 'pkg install poppler'.")

    else:
        elapsed = time.time() - start_time
        print(f"\n--- Success! ---")
        print(f"Converted {len(images)} pages in {elapsed:.2f} seconds.")

if __name__ == "__main__":
    # ==========================================
    # USER INPUT
    # ==========================================
    # Make sure you have a file named 'sample.pdf' in your downloads folder
    # or change this name to your actual file name.
    input_pdf = "Beige and Pink Minimalist Hair Salon Price List.pdf" 
    
    output_location = "jpeg_images"

    convert_pdf_to_extreme_quality_jpg(input_pdf, output_location)
