from rest_framework import serializers
from pdf.models import PdfAISummary
import fitz

class PdfSerializerGet(serializers.ModelSerializer):
    class Meta:
        model = PdfAISummary
        fields = ["id", "file", "ai_summary", "created_at", "session_id"]


class PdfSerializerPost(serializers.ModelSerializer):
    class Meta:
        model = PdfAISummary
        fields = ["file"]

    def validate_file(self, value):
        if value.size > 50 * 1024 * 1024:
            raise serializers.ValidationError("PDF size must be under 50 MB")
        try:
            with fitz.open(stream=value.read(), filetype="pdf") as file:
                if not file.is_pdf:
                    raise serializers.ValidationError("File must be in PDF format")
        except:
            raise serializers.ValidationError("file does not open")
        
        value.seek(0)

        return value

