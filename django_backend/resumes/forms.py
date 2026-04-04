"""
Forms for resume upload and validation
"""

from django import forms
from django.core.exceptions import ValidationError
from .models import Resume
import os


class ResumeUploadForm(forms.ModelForm):
    """
    Form for uploading and validating resume files
    """
    
    class Meta:
        model = Resume
        fields = ['name', 'email', 'resume_file']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter full name',
                'required': True
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address',
                'required': True
            }),
            'resume_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.docx',
                'required': True
            })
        }
        labels = {
            'name': 'Full Name',
            'email': 'Email Address',
            'resume_file': 'Upload Resume (PDF or DOCX)'
        }
        help_texts = {
            'resume_file': 'Maximum file size: 5MB. Supported formats: PDF, DOCX'
        }
    
    def clean_resume_file(self):
        """
        Validate uploaded resume file
        """
        resume_file = self.cleaned_data.get('resume_file')
        
        if resume_file:
            # Check file size (5MB limit)
            if resume_file.size > 5 * 1024 * 1024:
                raise ValidationError('File size must not exceed 5MB.')
            
            # Check file extension
            ext = os.path.splitext(resume_file.name)[1].lower()
            if ext not in ['.pdf', '.docx']:
                raise ValidationError('Only PDF and DOCX files are allowed.')
            
            # Check content type
            content_type = resume_file.content_type
            allowed_types = [
                'application/pdf',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            ]
            if content_type not in allowed_types:
                raise ValidationError('Invalid file type.')
        
        return resume_file
    
    def clean_email(self):
        """
        Validate email format
        """
        email = self.cleaned_data.get('email')
        if email:
            email = email.lower().strip()
        return email
    
    def clean_name(self):
        """
        Clean and validate name
        """
        name = self.cleaned_data.get('name')
        if name:
            name = name.strip()
            if len(name) < 2:
                raise ValidationError('Name must be at least 2 characters long.')
        return name