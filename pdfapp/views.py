from django.shortcuts import render
from .forms import PDFUploadForm, PDFMergeForm, PDFRotateForm, ImageToPDFForm
from pdf2image import convert_from_path
from django.conf import settings
import os
import uuid
import shutil
import zipfile
from pypdf import PdfWriter, PdfReader
from PIL import Image
from django.http import HttpResponse

from pdf2image.exceptions import PDFInfoNotInstalledError

def home(request):
    return render(request, 'home.html')

def pdf_to_jpg_view(request):
    images = []
    error_message = None
    
    if request.method == "POST":
        form = PDFUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pdf = request.FILES['pdf_file']
            
            # Setup directories
            upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
            output_dir = os.path.join(settings.MEDIA_ROOT, 'output')
            os.makedirs(upload_dir, exist_ok=True)
            os.makedirs(output_dir, exist_ok=True)

            # Save uploaded PDF
            file_name = f"{uuid.uuid4()}.pdf"
            pdf_path = os.path.join(upload_dir, file_name)
            
            try:
                with open(pdf_path, 'wb+') as f:
                    for chunk in pdf.chunks():
                        f.write(chunk)

                # Convert
                pages = convert_from_path(pdf_path)
                
                # Save Images
                job_id = str(uuid.uuid4())
                job_dir = os.path.join(output_dir, job_id)
                os.makedirs(job_dir, exist_ok=True)
                
                for i, page in enumerate(pages):
                    img_name = f"page_{i+1}.jpg"
                    img_path = os.path.join(job_dir, img_name)
                    page.save(img_path, "JPEG")
                    images.append(os.path.join(settings.MEDIA_URL, 'output', job_id, img_name))

                # Create ZIP
                zip_path = os.path.join(output_dir, f"{job_id}.zip")
                with zipfile.ZipFile(zip_path, 'w') as zipf:
                    for root, dirs, files in os.walk(job_dir):
                        for file in files:
                            zipf.write(os.path.join(root, file), file)
                
                zip_url = os.path.join(settings.MEDIA_URL, 'output', f"{job_id}.zip")

            except PDFInfoNotInstalledError:
                error_message = "Error: Poppler is not installed."
            except Exception as e:
                error_message = str(e)
    else:
        form = PDFUploadForm()

    return render(request, "upload.html", {
        "form": form,
        "images": images,
        "zip_url": locals().get('zip_url'),
        "error_message": error_message
    })

def merge_pdf_view(request):
    output_pdf_url = None
    error_message = None

    if request.method == "POST":
        form = PDFMergeForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_files = request.FILES.getlist('pdf_files')
            merger = PdfWriter()
            
            try:
                for pdf in pdf_files:
                    merger.append(pdf)
                
                output_dir = os.path.join(settings.MEDIA_ROOT, 'merged')
                os.makedirs(output_dir, exist_ok=True)
                
                filename = f"merged_{uuid.uuid4()}.pdf"
                output_path = os.path.join(output_dir, filename)
                
                merger.write(output_path)
                merger.close()
                
                output_pdf_url = os.path.join(settings.MEDIA_URL, 'merged', filename)
            except Exception as e:
                error_message = f"Error merging PDF: {e}"
    else:
        form = PDFMergeForm()

    return render(request, 'merge.html', {'form': form, 'output_pdf': output_pdf_url, 'error_message': error_message})

def split_pdf_view(request):
    output_zip_url = None
    error_message = None

    if request.method == "POST":
        form = PDFUploadForm(request.POST, request.FILES) # Reusing UploadForm as it's just 1 file
        if form.is_valid():
            pdf_file = request.FILES['pdf_file']
            
            try:
                reader = PdfReader(pdf_file)
                
                # Setup output
                job_id = str(uuid.uuid4())
                split_dir = os.path.join(settings.MEDIA_ROOT, 'splitted', job_id)
                os.makedirs(split_dir, exist_ok=True)
                
                # Split pages
                for i, page in enumerate(reader.pages):
                    writer = PdfWriter()
                    writer.add_page(page)
                    output_filename = f"page_{i+1}.pdf"
                    with open(os.path.join(split_dir, output_filename), "wb") as f:
                        writer.write(f)
                
                # Zip it
                zip_filename = f"split_{job_id}.zip"
                zip_path = os.path.join(settings.MEDIA_ROOT, 'splitted', zip_filename)
                
                with zipfile.ZipFile(zip_path, 'w') as zipf:
                    for root, dirs, files in os.walk(split_dir):
                        for file in files:
                            zipf.write(os.path.join(root, file), file)
                            
                output_zip_url = os.path.join(settings.MEDIA_URL, 'splitted', zip_filename)
                
            except Exception as e:
                error_message = f"Error separating PDF: {e}"
                
    else:
        form = PDFUploadForm()

    return render(request, 'split.html', {'form': form, 'output_zip': output_zip_url, 'error_message': error_message})

def rotate_pdf_view(request):
    output_pdf_url = None
    error_message = None

    if request.method == "POST":
        form = PDFRotateForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_file = request.FILES['pdf_file']
            angle = int(form.cleaned_data['rotation_angle'])
            
            try:
                reader = PdfReader(pdf_file)
                writer = PdfWriter()
                
                for page in reader.pages:
                    page.rotate(angle)
                    writer.add_page(page)
                
                output_dir = os.path.join(settings.MEDIA_ROOT, 'rotated')
                os.makedirs(output_dir, exist_ok=True)
                
                filename = f"rotated_{uuid.uuid4()}.pdf"
                output_path = os.path.join(output_dir, filename)
                
                with open(output_path, "wb") as f:
                    writer.write(f)
                    
                output_pdf_url = os.path.join(settings.MEDIA_URL, 'rotated', filename)
                
            except Exception as e:
                error_message = f"Error rotating PDF: {e}"
    else:
        form = PDFRotateForm()

    return render(request, 'rotate.html', {'form': form, 'output_pdf': output_pdf_url, 'error_message': error_message})

def img_to_pdf_view(request):
    output_pdf_url = None
    error_message = None

    if request.method == "POST":
        form = ImageToPDFForm(request.POST, request.FILES)
        if form.is_valid():
            images = request.FILES.getlist('images')
            
            if not images:
                error_message = "No images selected."
            else:
                try:
                    pil_images = []
                    for img_file in images:
                        img = Image.open(img_file)
                        if img.mode == 'RGBA':
                            img = img.convert('RGB')
                        pil_images.append(img)
                    
                    if pil_images:
                        output_dir = os.path.join(settings.MEDIA_ROOT, 'img2pdf')
                        os.makedirs(output_dir, exist_ok=True)
                        
                        filename = f"images_{uuid.uuid4()}.pdf"
                        output_path = os.path.join(output_dir, filename)
                        
                        pil_images[0].save(
                            output_path, "PDF", resolution=100.0, save_all=True, append_images=pil_images[1:]
                        )
                        
                        output_pdf_url = os.path.join(settings.MEDIA_URL, 'img2pdf', filename)
                        
                except Exception as e:
                    error_message = f"Error converting images: {e}"
    else:
        form = ImageToPDFForm()

    return render(request, 'img_to_pdf.html', {'form': form, 'output_pdf': output_pdf_url, 'error_message': error_message})
