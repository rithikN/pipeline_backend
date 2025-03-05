from django.shortcuts import render
from .models import Project, Episode, Sequence, Shot

# Create your views here.

from philmcgiproject.views import BaseCreateAPIView, BaseViewModifyAPIView

from .serializers import ProjectSerializer, EpisodeSerializer, SequenceSerializer, ShotSerializer


class CreateProjectAPIView(BaseCreateAPIView):
    serializer_class = ProjectSerializer
    model_class = Project



class CreateEpisodeAPIView(BaseCreateAPIView):
    serializer_class = EpisodeSerializer
    model_class = Episode


class CreateSequenceAPIView(BaseCreateAPIView):
    serializer_class = SequenceSerializer
    model_class = Sequence


class CreateShotAPIView(BaseCreateAPIView):
    serializer_class = ShotSerializer
    model_class = Shot



class ProjectViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = ProjectSerializer
    model_class = Project


class EpisodeViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = EpisodeSerializer
    model_class = Episode


class SequenceViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = SequenceSerializer
    model_class = Sequence


class ShotViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = ShotSerializer
    model_class = Shot

