import os
import io
import boto3
from PIL import Image

# Inisialisasi client S3
# LocalStack otomatis mengarahkan s3 client ke dirinya sendiri di dalam lingkungan Lambda
s3_client = boto3.client('s3')

# Tentukan ukuran thumbnail yang diinginkan (Lebar, Tinggi)
SIZES = {
    'small': (128, 128),
    'medium': (256, 256),
    'large': (512, 512)
}

def lambda_handler(event, context):
    # 1. Ambil informasi bucket dan nama file dari event S3
    source_bucket = event['Records'][0]['s3']['bucket']['name']
    image_key = event['Records'][0]['s3']['object']['key']
    
    destination_bucket = "destination-bucket"
    
    print(self_logging := f"Memproses file {image_key} dari bucket {source_bucket}")

    try:
        # 2. Download gambar dari source-bucket ke dalam memori
        response = s3_client.get_object(Bucket=source_bucket, Key=image_key)
        image_content = response['Body'].read()
        
        # 3. Buka gambar menggunakan library Pillow (PIL)
        image = Image.open(io.BytesIO(image_content))
        
        # Ambil ekstensi format asli gambar (JPEG, PNG, dll)
        image_format = image.format if image.format else 'JPEG'
        
        # 4. Loop untuk membuat 3 ukuran thumbnail
        for size_name, dimensions in SIZES.items():
            # Copy gambar asli agar tidak merusak objek utama
            img_copy = image.copy()
            
            # Ubah ukuran gambar dengan mempertahankan aspek rasio (thumbnail)
            img_copy.thumbnail(dimensions)
            
            # Simpan hasil resize ke buffer memori (bukan harddisk)
            buffer = io.BytesIO()
            img_copy.save(buffer, format=image_format)
            buffer.seek(0)
            
            # Tentukan nama file baru (contoh: small/nama_gambar.jpg)
            new_key = f"{size_name}/{image_key}"
            
            # 5. Upload hasil resize ke destination-bucket
            s3_client.put_object(
                Bucket=destination_bucket,
                Key=new_key,
                Body=buffer,
                ContentType=response.get('ContentType', 'image/jpeg')
            )
            print(f"Berhasil membuat dan mengupload thumbnail: {new_key}")
            
        return {
            'statusCode': 200,
            'body': f"Sukses memproses gambar {image_key}"
        }
        
    except Exception as e:
        print(f"Error saat memproses gambar: {str(e)}")
        raise e