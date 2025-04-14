# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.utils.timezone import now
from .models import FileTemplate, FileRecord
from userauth.kitsu_service import login_kitsu, KitsuModule, logout_kitsu

from .serializers import (FileTemplateSerializer, FileRecordSerializer, FileCheckoutSerializer, 
                            FileRecordCheckoutSerializer, VersionUpSerializer)
from task.models import Task
from task.serializers import TaskSerializer
import os
import shutil
from pprint import pprint

class FileTemplateAPIView(APIView):
    """
    API for creating and retrieving FileTemplates.
    """

    def post(self, request, *args, **kwargs):
        serializer = FileTemplateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, *args, **kwargs):
        templates = FileTemplate.objects.all()
        serializer = FileTemplateSerializer(templates, many=True)
        return Response(serializer.data)


class FileRecordAPIView(APIView):
    """
    API for creating FileRecords based on FileTemplates.
    """

    def post(self, request, *args, **kwargs):
        template_id = request.data.get('template_id')
        folder_key = request.data.get('folder_key')
        platform_key = request.data.get('platform_key')
        context = request.data.get('context')
        task_id = request.data.get('task_id')

        # Validate input data
        if not template_id or not folder_key or not platform_key or not context or not task_id:
            return Response({"error": "template_id, folder_key, platform_key, context, and task_id are required"}, status=status.HTTP_400_BAD_REQUEST)

        # Fetch FileTemplate and Task
        template = get_object_or_404(FileTemplate, id=template_id)
        task     = get_object_or_404(Task, id=task_id)

        # Generate file path
        try:
            file_path = template.generate_path(context, folder_key, platform_key)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Create and save FileRecord
        file_record = FileRecord.objects.create(
            task=task,
            file_template=template,
            folder_key=folder_key,
            file_path=file_path,
            platform=platform_key
        )

        return Response(FileRecordSerializer(file_record).data, status=status.HTTP_201_CREATED)


class CreateFileRecordAPIView(APIView):
    """
    API to generate a FileRecord for a task.
    """

    def post(self, request, *args, **kwargs):
        # pprint(request.data)
        serializer = FileRecordSerializer(data=request.data)
        try:
            if serializer.is_valid():
                # print("line 81",serializer.is_valid())
                file_record     = serializer.save()
                gazu_token, client   = login_kitsu(file_record.task_id.assigned_to.employee.employee_mail)
                task_serializer = TaskSerializer(file_record.task_id, context= {"request": request, "client": client})
                # print("line 81")
                # pprint(task_serializer.data)
                return Response(task_serializer.data, status=status.HTTP_200_OK)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as error:
            
            print("line 104", str(error))
            return Response({"message": str(error)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class FileCheckoutAPIView(APIView):
    """
    API for checking out a file. Delegates logic to the serializer.
    """
    def post(self, request, *args, **kwargs):
        file_checkout_serializer = FileRecordCheckoutSerializer(data=request.data)
        if file_checkout_serializer.is_valid():
            try:
                file_record = file_checkout_serializer.checkout_file(serializer.validated_data)
                return Response(
                                FileRecordCheckoutSerializer(file_record).data,
                                status=status.HTTP_200_OK
                                )
            except Exception as e:
                print(str(e))
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class VersionUpAPIView(APIView):
    """
    API for Version Up the current working file.
    """
    def post(self, request):
        pprint(request.data)
        try:
            serializer = VersionUpSerializer(data=request.data)
            print("line 136", serializer.is_valid())
            if serializer.is_valid():
                print("Hello World")
                new_version_up_file_record = serializer.save()
                print("line 138 Record is Saved...........")
                
                # task_serializer = TaskSerializer(new_file_record.task_id, context= {"request": request})
                gazu_token, client   = login_kitsu(new_version_up_file_record.task_id.assigned_to.employee.employee_mail)
                task_serializer = TaskSerializer(new_version_up_file_record.task_id, context= {"request": request, "client": client})
                return Response(task_serializer.data, status=status.HTTP_200_OK)
            print(serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print(str(e))
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)        





class PublishFileRecordView(APIView):
    """
    API View to update the status of a FileRecord to 'published'.
    """

    def post(self, request):
        file_record_slug = request.data.get("file_record_slug")

        if not file_record_slug:
            return Response({"error": "file_record_slug is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Fetch the FileRecord
        file_record = get_object_or_404(FileRecord, slug=file_record_slug)

        # Ensure the file can be published
        if file_record.status != "approved":
            return Response({"error": "File must be approved before publishing."}, status=status.HTTP_400_BAD_REQUEST)

        # Update FileRecord status to published
        file_record.status     = "published"
        file_record.is_locked  = True  # Lock the file after publishing
        file_record.updated_at = now()
        file_record.save()

        gazu_token, client   = login_kitsu(file_record.task_id.assigned_to.employee.employee_mail)    
        task_serializer      = TaskSerializer(file_record.task_id, context= {"request": request, "client": client})
        return Response(task_serializer.data, status=status.HTTP_200_OK)    
       




# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from django.utils.timezone import now
# import os
# import shutil

# class FileCheckoutAPIView(APIView):
    """
    API to checkout a file from the server to the artist's local directory.
    """
    # def post(self, request, *args, **kwargs):
    #     serializer = FileCheckoutSerializer(data=request.data)
    #     serializer.is_valid(raise_exception=True)
    #     task = serializer.validated_data['task']
    #     artist = serializer.validated_data['artist']
    #     platform = serializer.validated_data['platform']

    #     print("line 113", task, artist, platform)
    #     # return
    #     try:
    #         # Get the latest file record for the task
    #         file_record = FileRecord.objects.filter(task_id=task).latest('version')
    #     except FileRecord.DoesNotExist:
    #         return Response(
    #             {"error": "No file record found for the specified task."},
    #             status=status.HTTP_404_NOT_FOUND
    #         )
        
    #     # Ensure the file is not locked or checked out
    #     if file_record.is_locked:
    #         return Response(
    #             {"error": "File is locked and cannot be checked out."},
    #             status=status.HTTP_403_FORBIDDEN
    #         )
    #     if file_record.is_checked_out and file_record.checked_out_by != artist:
    #         return Response(
    #             {"error": f"File is already checked out by another artist: {file_record.checked_out_by.employee.employee_name}."},
    #             status=status.HTTP_403_FORBIDDEN
    #         )

    #     # Determine the local path
    #     local_base_path = f"/local_data/{artist.employee.employee_name}/{platform}"
    #     local_path = os.path.join(local_base_path, os.path.basename(file_record.file_path))

    #     # If local path doesn't exist, copy the file from the server
    #     if not os.path.exists(local_path):
    #         server_path = file_record.file_path
    #         if not os.path.exists(server_path):
    #             return Response(
    #                 {"error": "Server file does not exist."},
    #                 status=status.HTTP_404_NOT_FOUND
    #             )
            
    #         os.makedirs(local_base_path, exist_ok=True)
    #         shutil.copy(server_path, local_path)

    #     # Update the file record with checkout details
    #     file_record.local_path = local_path
    #     file_record.is_checked_out = True
    #     file_record.checked_out_by = artist
    #     file_record.check_out_time = now()
    #     file_record.save()

    #     return Response(
    #         {
    #             "message": "File successfully checked out.",
    #             "local_path": local_path,
    #             "file_record": {
    #                 "task": file_record.task_id.name,
    #                 "version": file_record.version,
    #                 "file_path": file_record.file_path,
    #                 "local_path": file_record.local_path,
    #                 "status": file_record.status
    #             }
    #         },
    #         status=status.HTTP_200_OK
    #     )

    # def post(self, request, *args, **kwargs):
    #     # Extract parameters from the request
    #     # task_slug = request.data.get("task_slug")
    #     # user_slug = request.data.get("user_slug")
    #     # platform = request.data.get("platform")

    #     serializer = FileCheckoutSerializer(data=request.data)
    #     serializer.is_valid(raise_exception=True)
    #     task = serializer.validated_data['task']
    #     artist = serializer.validated_data['artist']
    #     platform = serializer.validated_data['platform']

        # if not task_slug or not user_slug or not platform:
        #     return Response(
        #         {"error": "task_slug, user_slug, and platform are required."},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )

        # try:
        #     # Fetch the task and file record
        #     # task = Task.objects.get(slug=task_slug)
        #     # file_record = FileRecord.objects.filter(task=task, folder_key="01_work").last()

        #     # if not file_record:
        #     #     return Response(
        #     #         {"error": "No FileRecord found for the specified task."},
        #     #         status=status.HTTP_404_NOT_FOUND,
        #     #     )

        #     try:
        #         # Get the latest file record for the task
        #         file_record = FileRecord.objects.filter(task_id=task, folder_key="01_work").latest('version')
                
        #     except FileRecord.DoesNotExist:
        #         return Response(
        #             {"error": "No file record found for the specified task."},
        #             status=status.HTTP_404_NOT_FOUND
        #         )

        #      # Ensure the file is not locked or checked out
        #     if file_record.is_locked:
        #         return Response({"error": "File is locked and cannot be checked out."},status=status.HTTP_403_FORBIDDEN)
        #     # Ensure the file is not already checked out
        #     # if file_record.is_checked_out:
        #     #     return Response({"error": f"File is already checked out by {file_record.checked_out_by}."},status=status.HTTP_400_BAD_REQUEST)

        #     if file_record.is_checked_out and file_record.checked_out_by != artist:
        #         return Response({"error": f"File is already checked out by another artist: {file_record.checked_out_by.employee.employee_name}."},status=status.HTTP_403_FORBIDDEN)    

        #     # Generate local path
        #     context = {
        #                 "project": task.shot.sequence_id.project_id.code,
        #                 "sequence": task.shot.sequence_id.sequence_number,
        #                 "shot": task.shot.shot_number,
        #                 "task": task.name,
        #                 "version": f"v{file_record.version:03}",
        #                 "extension" : task.preferred_format
        #                 # "extension": file_record.file_template.folder_structure["01_work"]["file_format_resolution"][0]
        #         # Example: "blend"
        #     }
        #     local_path = file_record.file_template.generate_path(context=context, folder_key="01_work", platform=platform, drive_type="local")

        #     # Copy file from server to local path
        #     server_path = file_record.file_path
        #     if not os.path.exists(server_path):
        #         return Response(
        #             {"error": f"Server file path {server_path} does not exist."},
        #             status=status.HTTP_404_NOT_FOUND,
        #         )

        #     if not os.path.exists(os.path.dirname(local_path)):
        #         os.makedirs(os.path.dirname(local_path))

        #     shutil.copy2(server_path, local_path)

        #     # Update the file record
        #     file_record.local_path = local_path
        #     file_record.is_checked_out = True
        #     file_record.checked_out_by = task.assigned_to  # Assuming assigned_to is the artist
        #     file_record.check_out_time = now()
        #     file_record.save()

        #     serializer = FileRecordSerializer(file_record)
        #     return Response(serializer.data, status=status.HTTP_200_OK)

        # except Task.DoesNotExist:
        #     return Response(
        #         {"error": f"Task with slug {task_slug} not found."},
        #         status=status.HTTP_404_NOT_FOUND,
        #     )
        # except Exception as e:
        #     return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


