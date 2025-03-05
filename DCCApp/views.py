from django.shortcuts import render

# Create your views here.
from philmcgiproject.views import BaseCreateAPIView, BaseViewModifyAPIView 


from .serializers import DCCAppSerializer, FileTemplateSerializer

class CreateDCCAppAPIView(BaseCreateAPIView):
    serializer_class = DCCAppSerializer
    model_class = DCCApp



class CreateFileTemplateAPIView(BaseCreateAPIView):
    serializer_class = FileTemplateSerializer
    model_class = FileTemplate


class DCCAppViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = DCCAppSerializer
    model_class = DCCApp


class FileTemplateViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = FileTemplateSerializer
    model_class = FileTemplate