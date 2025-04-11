from django.shortcuts import render, get_object_or_404
from pprint import pprint
import json

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from philmcgiproject.views import BaseCreateAPIView, BaseViewModifyAPIView

from project.models import Project
from userauth.models import Artist
from userauth.kitsu_service import login_kitsu, KitsuModule, logout_kitsu
from .models import Task, TaskType
from .serializers import TaskSerializer, TaskTypeSerializer,  TaskFilterSerializer, FileRecordSerializer
from filemanager.models import FileRecord


class CreateTaskTypeAPIView(BaseCreateAPIView):
    serializer_class = TaskTypeSerializer
    model_class = TaskType

class CreateFileRecordAPIView(BaseCreateAPIView):
    serializer_class = FileRecordSerializer
    model_class = FileRecord


class TaskInfoAPIView(APIView):
    
    # permission_classes = [IsAuthenticated]

    def get(self, request, slug):
        """
        Retrieve task details, including work files and references.
        """
        try:
            task = Task.objects.get(slug=slug)
            serializer = TaskSerializer(task)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Task.DoesNotExist:
            return Response({"error": "Task not found."}, status=status.HTTP_404_NOT_FOUND)

    def patch(self, request, slug):
        """
        Update task details (e.g., status, start_date, end_date).
        """
        try:
            task = Task.objects.get(slug=slug)
            serializer = TaskSerializer(task, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Task.DoesNotExist:
            return Response({"error": "Task not found."}, status=status.HTTP_404_NOT_FOUND)

class TaskTypeViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = TaskTypeSerializer
    model_class = TaskType


class FileRecordViewModifyAPIView(BaseViewModifyAPIView):
    serializer_class = FileRecordSerializer
    model_class = FileRecord



# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from django.shortcuts import get_object_or_404
# from project.models import Project
# from userauth.models import Artist
# from task.models import Task
# from .serializers import TaskFilterSerializer, TaskSerializer

class TaskByProjectAndArtistAPIView(APIView):
    
    """
    API View to retrieve all tasks based on project_slug and artist_slug.
    """

    def post(self, request, *args, **kwargs):
        # Validate input data
        # print("line 82", request.user)
        # print(dir(request))
        # print(request.auth)
        # print(request.successful_authenticator)
        # print(request._request.headers)
        serializer = TaskFilterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Extract validated data
        project_slug = serializer.validated_data['project_slug']
        artist_slug =  serializer.validated_data['artist_slug']

        # Retrieve Project and Artist instances
        project = get_object_or_404(Project, slug=project_slug)
        artist  = get_object_or_404(Artist,  employee__slug=artist_slug)

        # Fetch tasks related to the project and assigned to the artist
        # tasks = Task.objects.filter(shot__sequence_id__project_id=project, assigned_to=artist).exclude(status__short_name="PUB")
        tasks = Task.objects.filter(shot__sequence_id__project_id=project, assigned_to=artist).order_by("name")
        
        # Serialize and return tasks
        gazu_token, client   = login_kitsu(artist.employee.employee_mail)
        # print("line 108", gazu_token, client)
        task_serializer = TaskSerializer(tasks, many=True, context= {"request": request, "client": client})
        # logout_kitsu(client)

        return Response(task_serializer.data, status=status.HTTP_200_OK)

class UploadToKitsuAPIView(APIView):

    def post(self, request, *args, **kwargs):
        request_data = dict(request.data)
        pprint(request_data)

        gazu_token, client = login_kitsu()
        kp = KitsuModule()

        kp.client = client

        kp.project          = request_data.get("project", None).lower()
        kp.sequence         = request_data.get("sequence", None)
        kp.shot             = request_data.get("shot", None)
        kp.task_type        = request_data.get("task_type", None)
        kp.task_status      = request_data.get("task_status", None)
        kp.comment          = request_data.get("comment", None)
        if "preview" in request_data.keys():
            kp.preview_version  = request_data.get("preview_version", None)
            kp.preview          = request_data.get("preview", None)
        # kp.set_preview_version()
        # kp.preview_version  = request_data.get("preview_version", None)
        # print(kp)
        return Response({"message": "Kitsu Data Uploaded Successfully", "status": kp._is_preview}, status=status.HTTP_200_OK)

class FetchDataFromKitsuAPIView(APIView):

    def post(self, request, *args, **kwargs):
        request_data = dict(request.data)
        pprint(f" ------ >>> DEBUG > views.py 139 > : {request_data}")

        gazu_token, client = login_kitsu()
        kp = KitsuModule()

        kp.client = client

        kp.project          = request_data.get("project", None).lower()
        kp.sequence         = request_data.get("sequence", None)
        kp.shot             = request_data.get("shot", None)

        return_data = {}
        return_data["project_data"]     = kp.project
        return_data["sequence_data"]    = kp.sequence
        return_data["shot_data"]        = kp.shot

        if "shot_breakdown" in request_data.keys():
            kp.shot_breakdown               = request_data.get("shot_breakdown", None)
            return_data["shot_breakdown"]   = kp.shot_breakdown

        if "task_type" in request_data.keys():
            kp.task_type                    = request_data.get("task_type", None)
            return_data["task_type"]        = kp.task_type

        if "task_status" in request_data.keys():
            kp.task_status                  = request_data.get("task_status", None)
            return_data["task_status"]      = kp.task_status

        if "comment" in request_data.keys():
            kp.comment                      = request_data.get("comment", None)
            return_data["comment"]          = kp.comment

        if "preview" in request_data.keys():
            kp.preview_version              = request_data.get("preview_version", None)
            kp.preview                      = request_data.get("preview", None)
            return_data["preview"]          = kp.preview

        return Response({"message": "Kitsu Data Returned Successfully", "data": return_data}, status=status.HTTP_200_OK)
