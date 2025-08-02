from rest_framework.viewsets import ModelViewSet
from pdf.models import PdfAISummary
from pdf.serializers import PdfSerializerGet, PdfSerializerPost
from pdf.services import PdfProcess

class PdfViewset(ModelViewSet):
    http_method_names = ["get", "post", "delete"]

    def get_queryset(self):
        session_key = self.request.session.session_key
        if not session_key:
            return PdfAISummary.objects.none()
        return PdfAISummary.objects.filter(session_id=session_key)[:5]
    
    def get_serializer_class(self):
        if self.action == "list" or self.action == "retrieve":
            return PdfSerializerGet
        
        return PdfSerializerPost
    
    def perform_create(self, serializer):
        session_key = self.request.session.session_key
        if not session_key:
            self.request.session.create()
            session_key = self.request.session.session_key
            

        instance = serializer.save(session_id=session_key)
        process_pdf = PdfProcess(instance.file.path)
        instance.ai_summary=process_pdf.process()
        instance.save()