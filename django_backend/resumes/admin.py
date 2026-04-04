"""
Admin configuration for Resume model
"""

from django.contrib import admin
from .models import Resume


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    """
    Custom admin interface for Resume model
    """
    
    list_display = [
        'name',
        'email',
        'score',
        'skill_count',
        'is_analyzed',
        'uploaded_at'
    ]
    
    list_filter = [
        'is_analyzed',
        'uploaded_at',
        'score'
    ]
    
    search_fields = [
        'name',
        'email',
        'extracted_skills'
    ]
    
    readonly_fields = [
        'uploaded_at',
        'updated_at',
        'filename'
    ]
    
    fieldsets = (
        ('Candidate Information', {
            'fields': ('name', 'email')
        }),
        ('Resume File', {
            'fields': ('resume_file', 'filename')
        }),
        ('Analysis Results', {
            'fields': ('is_analyzed', 'extracted_skills', 'score', 'analysis_error')
        }),
        ('Metadata', {
            'fields': ('uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def skill_count(self, obj):
        return obj.skill_count
    skill_count.short_description = 'Skills Found'