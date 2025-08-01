from rest_framework.serializers import ModelSerializer
from pdf.models import PdfAISummary

class PdfSerializerGet(ModelSerializer):
    class Meta:
        model = PdfAISummary
        fields = ["file", "ai_summary", "created_at", "session_id"]


class PdfSerializerPost(ModelSerializer):
    class Meta:
        model = PdfAISummary
        fields = ["file"]

