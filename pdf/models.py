from django.db import models

class PdfAISummary(models.Model):
    file = models.FileField(upload_to="pdf_summary/")
    ai_summary = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=255)

    class Meta:
        ordering = ["-created_at"]