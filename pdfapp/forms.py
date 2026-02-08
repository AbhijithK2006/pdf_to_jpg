from django import forms

class MultipleFileInput(forms.FileInput):
    allow_multiple_selected = True

class PDFUploadForm(forms.Form):
    pdf_file = forms.FileField(label="Select PDF File")

class PDFMergeForm(forms.Form):
    pdf_files = forms.FileField(
        widget=MultipleFileInput(attrs={'multiple': True}),
        label="Select PDF Files (Order matters)"
    )


class PDFRotateForm(forms.Form):
    pdf_file = forms.FileField(label="Select PDF File")
    rotation_angle = forms.ChoiceField(
        choices=[(90, '90 Degrees (Clockwise)'), (180, '180 Degrees'), (270, '270 Degrees (Counter-Clockwise)')],
        label="Rotation Angle"
    )

class ImageToPDFForm(forms.Form):
    images = forms.FileField(
        widget=MultipleFileInput(attrs={'multiple': True, 'accept': 'image/*'}),
        label="Select Images (JPG/PNG)"
    )
