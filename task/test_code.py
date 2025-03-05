from django.db import models
from project.models import Project
from task.models import TaskType

class FileTemplate(models.Model):
    """
    FileTemplate defines folder structures, file formats, and platform-specific drive mappings.
    """
    project = models.ForeignKey(Project,on_delete=models.CASCADE,related_name="file_templates",help_text="Project associated with the template")
    task_type = models.ForeignKey(TaskType,on_delete=models.CASCADE,related_name="file_templates",help_text="Task type associated with the template")
    folder_structure = models.JSONField(help_text="JSON configuration for folder structure and file formats. Example: { '00_input': {...}, '01_work': {...} }")
    drive_mapping = models.JSONField(default=dict, help_text=(
                                                                "Drive mappings for server and local platforms. "
                                                                "Example: { "
                                                                "'server': {'windows': 'Z:/server_data'}, "
                                                                "'local': {'windows': 'D:/local_data', 'mac': '/Volumes/WorkDrive'} "
                                                                "}"
                                                             ),
                                                            )
    description = models.TextField(blank=True, null=True, help_text="Description of the file template")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_drive_path(self, platform: str, drive_type: str) -> str:
        """
        Get the drive path based on the platform (e.g., 'windows', 'mac')
        and drive type ('server' or 'local').
        """
        if drive_type not in ['server', 'local']:
            raise ValueError("Invalid drive type. Must be 'server' or 'local'.")
        
        platform_drive = self.drive_mapping.get(drive_type, {}).get(platform)
        if not platform_drive:
            raise ValueError(f"No drive mapping found for {drive_type} on {platform} platform.")
        
        return platform_drive

    def generate_path(self, context: dict, folder_key: str, platform: str, drive_type: str = 'local') -> str:
        """
        Generate a file path using client-provided platform_key and context.

        Args:
            context (dict): Context for substituting placeholders.
            folder_key (str): The folder key (e.g., '00_input', '01_work').
            platform (str): The platform key (e.g., 'windows', 'mac').
            drive_type (str): Type of drive ('server' or 'local').

        Returns:
            str: The fully generated path.
        """
        # Get platform-specific base path
        base_drive = self.get_drive_path(platform, drive_type)

        # Get folder configuration for the given key
        folder_config = self.folder_structure.get(folder_key)
        if not folder_config:
            raise ValueError(f"Folder key '{folder_key}' not found in the template.")

        # Substitute placeholders in folder and filename
        folder_path = folder_config['folder_path'].format(**context)
        file_name = folder_config['file_name'].format(**context)

        # Return the full path
        return os.path.join(base_drive, folder_path, file_name)

    def __str__(self):
        return f"FileTemplate: {self.task_type.name} ({self.project.name})"



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import shutil
import os
from django.utils.timezone import now
from .models import FileRecord, Task
from .serializers import FileRecordSerializer
from .utils import copy_file_to_local

class FileCheckoutAPIView(APIView):
    """
    API for checking out a file. Generates a local path for the artist,
    copies the file from the server to the local path, and returns the file record.
    """
    def post(self, request, *args, **kwargs):
        # Extract parameters from the request
        task_slug = request.data.get("task_slug")
        user_slug = request.data.get("user_slug")
        platform = request.data.get("platform")

        if not task_slug or not user_slug or not platform:
            return Response(
                {"error": "task_slug, user_slug, and platform are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Fetch the task and file record
            task = Task.objects.get(slug=task_slug)
            file_record = FileRecord.objects.filter(task=task, folder_key="01_work").last()

            if not file_record:
                return Response(
                    {"error": "No FileRecord found for the specified task."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # Ensure the file is not already checked out
            if file_record.is_checked_out:
                return Response(
                    {"error": f"File is already checked out by {file_record.checked_out_by}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Generate local path
            context = {
                "project": task.shot.sequence_id.project_id.code,
                "sequence": task.shot.sequence_id.sequence_number,
                "shot": task.shot.shot_number,
                "task": task.name,
                "version": f"v{file_record.version:03}",
                "extension": file_record.file_template.folder_structure["01_work"]["file_format_resolution"][0]
                # Example: "blend"
            }
            local_path = file_record.file_template.generate_path(
                context=context, folder_key="01_work", platform=platform, drive_type="local"
            )

            # Copy file from server to local path
            server_path = file_record.file_path
            if not os.path.exists(server_path):
                return Response(
                    {"error": f"Server file path {server_path} does not exist."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if not os.path.exists(os.path.dirname(local_path)):
                os.makedirs(os.path.dirname(local_path))

            shutil.copy2(server_path, local_path)

            # Update the file record
            file_record.local_path = local_path
            file_record.is_checked_out = True
            file_record.checked_out_by = task.assigned_to  # Assuming assigned_to is the artist
            file_record.check_out_time = now()
            file_record.save()

            serializer = FileRecordSerializer(file_record)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Task.DoesNotExist:
            return Response(
                {"error": f"Task with slug {task_slug} not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)