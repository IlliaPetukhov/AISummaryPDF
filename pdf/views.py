from rest_framework.viewsets import ModelViewSet
from pdf.models import PdfAISummary
from pdf.serializers import PdfSerializerGet, PdfSerializerPost

class PdfViewset(ModelViewSet):
    http_method_names = ["get", "post"]

    def get_queryset(self):
        session_key = self.request.session.session_key
        if not session_key:
            return PdfAISummary.objects.none()
        return PdfAISummary.objects.filter(session_id=session_key)
    
    def get_serializer_class(self):
        if self.action == "list":
            return PdfSerializerGet
        
        return PdfSerializerPost
    
    def perform_create(self, serializer):
        session_key = self.request.session.session_key
        if not session_key:
            self.request.session.create()
            session_key = self.request.session.session_key
            
        serializer.save(session_id=session_key)