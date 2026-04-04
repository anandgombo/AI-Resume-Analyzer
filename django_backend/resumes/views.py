"""
Views for resume management and FastAPI integration.
"""

import logging
import mimetypes
import os

import requests
from django.conf import settings
from django.contrib import messages
from django.db import models
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from .forms import ResumeUploadForm
from .models import Resume

logger = logging.getLogger(__name__)


def check_fastapi_status():
    """
    Check whether the FastAPI service is running.
    """
    try:
        response = requests.get(
            f"{settings.FASTAPI_SERVICE_URL}/health",
            timeout=3
        )
        return response.status_code == 200
    except Exception:
        return False


def get_mime_type(filename: str) -> str:
    """
    Detect the correct MIME type for a resume file.
    """
    mime_type, _ = mimetypes.guess_type(filename)

    if mime_type:
        return mime_type

    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        return "application/pdf"
    if ext == ".docx":
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    return "application/octet-stream"


def analyze_resume(resume_instance: Resume) -> bool:
    """
    Send resume file to FastAPI for analysis and store results in DB.
    Returns True on success, False on failure.
    """
    try:
        if not resume_instance.resume_file:
            resume_instance.analysis_error = "Resume file is missing."
            resume_instance.is_analyzed = False
            resume_instance.save(update_fields=["analysis_error", "is_analyzed"])
            return False

        resume_file_path = resume_instance.resume_file.path
        file_name = resume_instance.filename
        mime_type = get_mime_type(file_name)

        with open(resume_file_path, "rb") as file_obj:
            files = {
                "file": (file_name, file_obj, mime_type)
            }

            response = requests.post(
                f"{settings.FASTAPI_SERVICE_URL}/analyze",
                files=files,
                timeout=30
            )

        if response.status_code == 200:
            data = response.json()

            resume_instance.extracted_skills = data.get("skills", [])
            resume_instance.score = data.get("score", 0)
            resume_instance.is_analyzed = True
            resume_instance.analysis_error = None
            resume_instance.save()

            logger.info(
                "Resume analyzed successfully for %s. Skills=%s, Score=%s",
                resume_instance.name,
                len(resume_instance.extracted_skills),
                resume_instance.score
            )
            return True

        # Try to capture FastAPI error detail
        error_msg = f"FastAPI returned status {response.status_code}"
        try:
            error_detail = response.json().get("detail")
            if error_detail:
                error_msg = f"{error_msg}: {error_detail}"
        except Exception:
            pass

        resume_instance.analysis_error = error_msg
        resume_instance.is_analyzed = False
        resume_instance.save(update_fields=["analysis_error", "is_analyzed"])
        logger.error(error_msg)
        return False

    except requests.exceptions.ConnectionError:
        error_msg = (
            "Could not connect to analysis service. "
            f"Please ensure FastAPI service is running on {settings.FASTAPI_SERVICE_URL}"
        )
        resume_instance.analysis_error = error_msg
        resume_instance.is_analyzed = False
        resume_instance.save(update_fields=["analysis_error", "is_analyzed"])
        logger.error(error_msg)
        return False

    except requests.exceptions.Timeout:
        error_msg = "Analysis service request timed out."
        resume_instance.analysis_error = error_msg
        resume_instance.is_analyzed = False
        resume_instance.save(update_fields=["analysis_error", "is_analyzed"])
        logger.error(error_msg)
        return False

    except FileNotFoundError:
        error_msg = "Resume file not found on server."
        resume_instance.analysis_error = error_msg
        resume_instance.is_analyzed = False
        resume_instance.save(update_fields=["analysis_error", "is_analyzed"])
        logger.error(error_msg)
        return False

    except Exception as e:
        error_msg = f"Error analyzing resume: {str(e)}"
        resume_instance.analysis_error = error_msg
        resume_instance.is_analyzed = False
        resume_instance.save(update_fields=["analysis_error", "is_analyzed"])
        logger.exception(error_msg)
        return False


class ResumeUploadView(CreateView):
    """
    Upload resume and trigger FastAPI analysis.
    """
    model = Resume
    form_class = ResumeUploadForm
    template_name = "resumes/upload.html"
    success_url = reverse_lazy("resumes:dashboard")

    def form_valid(self, form):
        response = super().form_valid(form)

        success = analyze_resume(self.object)

        if success:
            messages.success(
                self.request,
                f"Resume uploaded and analyzed for {self.object.name}! "
                f"Score: {self.object.score}/100"
            )
        else:
            messages.warning(
                self.request,
                f"Resume uploaded for {self.object.name}, but analysis failed. "
                f"You can retry from the dashboard."
            )

        return response

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Error uploading resume. Please check the form and try again."
        )
        return super().form_invalid(form)


class ResumeDashboardView(ListView):
    """
    Dashboard showing all uploaded resumes.
    """
    model = Resume
    template_name = "resumes/dashboard.html"
    context_object_name = "resumes"
    paginate_by = 10

    def get_queryset(self):
        return Resume.objects.all().order_by("-uploaded_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        all_resumes = Resume.objects.all()
        analyzed_resumes = all_resumes.filter(is_analyzed=True)

        context["total_resumes"] = all_resumes.count()
        context["analyzed_resumes"] = analyzed_resumes.count()
        context["error_resumes"] = all_resumes.filter(
            is_analyzed=False,
            analysis_error__isnull=False
        ).exclude(analysis_error="").count()

        if analyzed_resumes.exists():
            avg_score = analyzed_resumes.aggregate(models.Avg("score"))["score__avg"]
            context["average_score"] = round(avg_score) if avg_score else 0
        else:
            context["average_score"] = 0

        context["fastapi_running"] = check_fastapi_status()
        return context


def reanalyze_resume_view(request, pk):
    """
    Re-analyze a single resume.
    """
    resume = get_object_or_404(Resume, pk=pk)

    if not check_fastapi_status():
        messages.error(
            request,
            "FastAPI service is not running! "
            "Start it with: cd fastapi_service && python -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload"
        )
        return redirect("resumes:dashboard")

    success = analyze_resume(resume)

    if success:
        messages.success(
            request,
            f"Resume re-analyzed for {resume.name}! Score: {resume.score}/100"
        )
    else:
        messages.error(
            request,
            f"Re-analysis failed for {resume.name}: {resume.analysis_error}"
        )

    return redirect("resumes:dashboard")


def reanalyze_all_view(request):
    """
    Re-analyze all failed/unanalyzed resumes.
    """
    if not check_fastapi_status():
        messages.error(
            request,
            "FastAPI service is not running! Start it first before re-analyzing."
        )
        return redirect("resumes:dashboard")

    failed_resumes = list(Resume.objects.filter(is_analyzed=False))
    success_count = 0
    fail_count = 0

    for resume in failed_resumes:
        if analyze_resume(resume):
            success_count += 1
        else:
            fail_count += 1

    if success_count > 0:
        messages.success(
            request,
            f"Successfully re-analyzed {success_count} resume(s)!"
        )

    if fail_count > 0:
        messages.warning(
            request,
            f"{fail_count} resume(s) still failed analysis."
        )

    return redirect("resumes:dashboard")


def delete_resume_view(request, pk):
    """
    Delete a resume and its file.
    """
    resume = get_object_or_404(Resume, pk=pk)
    candidate_name = resume.name

    try:
        if resume.resume_file:
            resume.resume_file.delete(save=False)
    except Exception:
        pass

    resume.delete()

    messages.success(
        request,
        f"Resume for {candidate_name} deleted successfully."
    )
    return redirect("resumes:dashboard")