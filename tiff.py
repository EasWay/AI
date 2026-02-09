import os
import sys
import time
from pathlib import Path
from pdf2image import convert_from_path

# FIX: specific to Termux/Mobile environments to handle import errors
try:
    from pdf2image.exceptions import PDFInfoNotInstalledError
except ImportError:
    class PDFInfoNotInstalledError(Exception):
        pass

from PIL import Image

# ==========================================
# CONFIGURATION
# ==========================================
# 300 DPI is standard print. 600 is archival/extreme.
TARGET_DPI = 600 

def convert_pdf_to_tiff(pdf_path, output_folder):
    """
    Converts a PDF to a series of High-Quality TIFF images.
    """
    
    # 1. Validate Input
    if not os.path.exists(pdf_path):
        print(f"Error: The file '{pdf_path}' was not found.")
        print(f"Please ensure the filename matches the 'input_pdf' variable below.")
        return

    filename = Path(pdf_path).stem
    output_dir = Path(output_folder)
    
    # 2. Create Output Directory
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print(f"Error creating directory: {e}")
        return

    print(f"--- Starting TIFF Conversion ---")
    print(f"Input: {pdf_path}")
    print(f"Target DPI: {TARGET_DPI} (High Quality)")
    print(f"Format: TIFF (Lossless LZW Compression)")
    
    start_time = time.time()

    try:
        print("Rendering PDF pages... (This may take longer than JPEG)")
        
        # We use fmt='tiff' here to tell the underlying engine to optimize for tiff
        images = convert_from_path(
            pdf_path, 
            dpi=TARGET_DPI,
            thread_count=2, 
            fmt='tiff' 
        )

        print(f"PDF rendered. Saving {len(images)} pages to disk...")

        pad_width = len(str(len(images)))

        for i, image in enumerate(images):
            page_num = i + 1
            # Change extension to .tiff
            image_name = f"{filename}_page_{str(page_num).zfill(pad_width)}.tiff"
            save_path = output_dir / image_name

            # SAVE AS TIFF
            # compression='tiff_lzw' is standard lossless compression.
            # It significantly reduces file size without losing quality.
            image.save(
                save_path, 
                format='TIFF', 
                compression='tiff_lzw'
            )
            
            # Get file size in MB for display
            size_mb = os.path.getsize(save_path) / (1024 * 1024)
            print(f"Saved: {image_name} [{size_mb:.2f} MB]")

    except PDFInfoNotInstalledError:
        print("\nCRITICAL ERROR: Poppler is not installed.")
        print("Run command: pkg install poppler")
    except MemoryError:
        print("\nERROR: Out of Memory.")
        print("TIFFs at 600 DPI are huge. Try lowering TARGET_DPI to 300.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        if "poppler" in str(e).lower():
             print("Hint: Run 'pkg install poppler'.")

    else:
        elapsed = time.time() - start_time
        print(f"\n--- Success! ---")
        print(f"Converted {len(images)} pages in {elapsed:.2f} seconds.")
        print(f"Output folder: {os.path.abspath(output_folder)}")

if __name__ == "__main__":
    # ==========================================
    # USER INPUT
    # ==========================================
    input_pdf = "Bflyer.pdf" 
    output_location = "tiff_output_images"

    convert_pdf_to_tiff(input_pdf, output_location)
