from rest_framework import serializers
from pdf.models import PdfAISummary

class PdfSerializerGet(serializers.ModelSerializer):
    class Meta:
        model = PdfAISummary
        fields = ["file", "ai_summary", "created_at", "session_id"]


class PdfSerializerPost(serializers.ModelSerializer):
    class Meta:
        model = PdfAISummary
        fields = ["file"]

    def validate_file(self, value):
        if value.size > 50 * 1024 * 1024:
            raise serializers.ValidationError("PDF size must be under 50 MB")
        return value

