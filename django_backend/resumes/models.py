"""
Database models for Resume Analyzer
"""

from django.db import models
from django.core.validators import FileExtensionValidator, EmailValidator
from django.utils import timezone
import os


def resume_upload_path(instance, filename):
    """
    Generate upload path for resume files
    Format: resumes/YYYY/MM/DD/filename
    """
    return os.path.join(
        'resumes',
        timezone.now().strftime('%Y/%m/%d'),
        filename
    )


class Resume(models.Model):
    """
    Model to store resume information and analysis results
    """
    
    # Basic Information
    name = models.CharField(
        max_length=255,
        help_text="Candidate full name"
    )
    
    email = models.EmailField(
        validators=[EmailValidator()],
        help_text="Candidate email address"
    )
    
    # Resume File
    resume_file = models.FileField(
        upload_to=resume_upload_path,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'docx']
            )
        ],
        help_text="Upload resume in PDF or DOCX format"
    )
    
    # Analysis Results
    extracted_skills = models.JSONField(
        default=list,
        blank=True,
        help_text="List of skills extracted from resume"
    )
    
    score = models.IntegerField(
        default=0,
        help_text="Resume score (0-100)"
    )
    
    # Analysis Status
    is_analyzed = models.BooleanField(
        default=False,
        help_text="Whether resume has been analyzed"
    )
    
    analysis_error = models.TextField(
        blank=True,
        null=True,
        help_text="Error message if analysis failed"
    )
    
    # Metadata
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when resume was uploaded"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when record was last updated"
    )
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Resume'
        verbose_name_plural = 'Resumes'
        indexes = [
            models.Index(fields=['-uploaded_at']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.email}"
    
    @property
    def filename(self):
        """Return just the filename without path"""
        return os.path.basename(self.resume_file.name)
    
    @property
    def skill_count(self):
        """Return number of extracted skills"""
        return len(self.extracted_skills) if self.extracted_skills else 0
    
    @property
    def score_category(self):
        """Categorize score into levels"""
        if self.score >= 80:
            return "Excellent"
        elif self.score >= 60:
            return "Good"
        elif self.score >= 40:
            return "Average"
        else:
            return "Needs Improvement"
    
    @property
    def score_color(self):
        """Return Bootstrap color class based on score"""
        if self.score >= 80:
            return "success"
        elif self.score >= 60:
            return "info"
        elif self.score >= 40:
            return "warning"
        else:
            return "danger"