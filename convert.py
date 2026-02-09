import os
import sys
import time
from pathlib import Path
from pdf2image import convert_from_path, PDFInfoNotInstalledError
from PIL import Image

# ==========================================
# CONFIGURATION
# ==========================================
# 300 DPI is standard print quality. 
# 600 DPI is extremely high quality (archival).
# Going above 600 may consume massive RAM without visible benefit.
TARGET_DPI = 600 

# JPEG Quality: 1 to 100. 
# 100 is maximum quality (least compression).
JPEG_QUALITY = 100 

# JPEG Subsampling: 0 keeps all color data (4:4:4).
# Standard JPEGs use 1 or 2 (chroma subsampling) which loses color detail.
JPEG_SUBSAMPLING = 0

def convert_pdf_to_extreme_quality_jpg(pdf_path, output_folder):
    """
    Converts a PDF to a series of High-Quality JPEG images.
    """
    
    # 1. Validate Input
    if not os.path.exists(pdf_path):
        print(f"Error: The file '{pdf_path}' was not found.")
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
    print(f"Quality: {JPEG_QUALITY}%")
    
    start_time = time.time()

    try:
        # 3. Convert PDF to Image Objects (in memory)
        # Note: For very large PDFs (100+ pages), use 'convert_from_path' 
        # with a generic generator to avoid RAM overflow, but for high quality 
        # lists are usually fine for standard docs.
        print("Rendering PDF pages... (This may take a moment for high DPI)")
        
        # thread_count=4 utilizes multi-core CPUs for faster rendering
        images = convert_from_path(
            pdf_path, 
            dpi=TARGET_DPI,
            thread_count=4, 
            fmt='jpeg' 
        )

        print(f"PDF rendered. Saving {len(images)} pages to disk...")

        # 4. Save each page as a High-Fidelity JPEG
        pad_width = len(str(len(images))) # Calculate padding for 01, 001, etc.

        for i, image in enumerate(images):
            page_num = i + 1
            # Format filename: doc_name_page_01.jpg
            image_name = f"{filename}_page_{str(page_num).zfill(pad_width)}.jpg"
            save_path = output_dir / image_name

            # Save with maximum parameters
            image.save(
                save_path, 
                'JPEG', 
                quality=JPEG_QUALITY, 
                subsampling=JPEG_SUBSAMPLING, 
                optimize=True
            )
            
            print(f"Saved: {save_path} [{image.size[0]}x{image.size[1]} px]")

    except PDFInfoNotInstalledError:
        print("\nCRITICAL ERROR: Poppler is not installed or not in PATH.")
        print("Please install Poppler to use this script.")
        print("Windows: Download binary and add /bin to PATH.")
        print("Mac: brew install poppler")
        print("Linux: sudo apt install poppler-utils")
    except MemoryError:
        print("\nERROR: Out of Memory.")
        print("Try lowering the TARGET_DPI to 300 or 400.")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
    else:
        elapsed = time.time() - start_time
        print(f"\n--- Success! ---")
        print(f"Converted {len(images)} pages in {elapsed:.2f} seconds.")
        print(f"Output folder: {os.path.abspath(output_folder)}")

if __name__ == "__main__":
    # ==========================================
    # USER INPUT
    # ==========================================
    # You can change this path to your PDF file
    input_pdf = "Bflyer.pdf" 
    
    # You can change the output folder name
    output_location = "Jpeg Images"

    # Create a dummy file for testing if it doesn't exist
    if not os.path.exists(input_pdf):
        print(f"Note: '{input_pdf}' not found. Please edit the 'input_pdf' variable in the code.")
    else:
        convert_pdf_to_extreme_quality_jpg(input_pdf, output_location)
