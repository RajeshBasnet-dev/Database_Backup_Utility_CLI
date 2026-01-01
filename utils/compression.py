"""
Compression utility for BackupForge
"""
import zipfile
import gzip
import shutil
import os
from pathlib import Path

def compress_file(file_path, compress_format):
    """Compress a file using the specified format"""
    try:
        original_file = Path(file_path)
        compressed_file = None
        
        if compress_format == 'zip':
            compressed_file = f"{file_path}.zip"
            with zipfile.ZipFile(compressed_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(file_path, original_file.name)
        elif compress_format == 'gzip':
            compressed_file = f"{file_path}.gz"
            with open(file_path, 'rb') as f_in:
                with gzip.open(compressed_file, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        else:
            raise ValueError(f"Unsupported compression format: {compress_format}")
        
        return compressed_file
    except Exception as e:
        print(f"Error compressing file: {str(e)}")
        return None

def decompress_file(file_path):
    """Decompress a file based on its extension"""
    try:
        file_path = Path(file_path)
        decompressed_file = None
        
        if file_path.suffix == '.gz':
            decompressed_file = file_path.with_suffix('')
            with gzip.open(file_path, 'rb') as f_in:
                with open(decompressed_file, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
        elif file_path.suffix == '.zip':
            # For zip files, extract to the same directory
            extract_dir = file_path.parent
            with zipfile.ZipFile(file_path, 'r') as zipf:
                # Get the first file in the archive (assuming single file)
                file_list = zipf.namelist()
                if file_list:
                    # Extract the first file
                    extracted_name = file_list[0]
                    zipf.extract(extracted_name, extract_dir)
                    decompressed_file = extract_dir / extracted_name
        else:
            raise ValueError(f"Unsupported compression format for decompression: {file_path.suffix}")
        
        return str(decompressed_file)
    except Exception as e:
        print(f"Error decompressing file: {str(e)}")
        return None