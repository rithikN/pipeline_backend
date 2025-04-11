from django.db import models
from project.models import Project
from task.models import Task, TaskType
from django.utils.text import slugify
from userauth.models import Artist
import os
from pathlib import Path
from pprint import pprint
import platform
import uuid
import re




# class FileTemplate(models.Model):
#     """
#     Working Model
#     """
#     name = models.CharField(max_length=100)  # E.g., Animation File
#     project = models.ForeignKey('project.Project', on_delete=models.CASCADE, related_name="file_template_defined_for_the_project")
#     task_type = models.ForeignKey('task.TaskType', on_delete=models.CASCADE, related_name="file_template_defined")
#     template_path = models.CharField(max_length=255)  # E.g., "/projects/{project}/shots/{shot}/{task}/"
#     filename_template = models.CharField(max_length=100)  # E.g., "{task}_v{version}"
#     output_format = models.CharField(max_length=10, default="FBX")  # E.g., FBX, EXR
#     description = models.TextField(blank=True, null=True)
#     created_at = models.DateTimeField(auto_now_add=True, editable=False)
#     updated_at = models.DateTimeField(auto_now=True, editable=False)

#     def generate_path(self, context):
#         """
#         Generates a resolved file path by replacing placeholders with actual values.
#         :param context: Dictionary of placeholders and their values.
#         """
#         try:
#             path      = self.template_path.format(**context)
#             filename  = self.filename_template.format(**context)
#             extention = self.output_format.lower()

#             print("line 82 file path generated")
#             print("path", path)
#             print("filename", filename)
#             # print(f"{path}/{filename}.{self.output_format.lower()}")
#             server_filepath = self.create_file_if_not_exists(path, filename, extention)
#             return server_filepath
#             # return f"{path}/{filename}.{self.output_format.lower()}"
#         except KeyError as e:
#             raise ValueError(f"Missing placeholder in context: {e}")

#     def create_file_if_not_exists(self, directory, filename, extension):
#         # Check if the directory exists, if not, create it
#         if not os.path.exists(directory):
#             os.makedirs(directory)
#             print(f"Directory '{directory}' created.")
        
#         # Create the full filename by adding the extension
#         print("filename", filename)
#         full_filename = f"{filename}.{extension}"
#         print("line 101 full_file_name", full_filename)
        
#         # Define the full path for the file
#         file_path = os.path.join(directory, full_filename)
        
#         # Check if the file already exists before creating it
#         if not os.path.exists(file_path):
#             # Create the file (open in 'x' mode to prevent overwriting)
#             try:
#                 with open(file_path, 'x') as file:
#                     # File is created as empty (since nothing is written)
#                     print(f"File '{file_path}' created.")
#             except FileExistsError:
#                 print(f"File '{file_path}' already exists.")
#         else:
#             print(f"File '{file_path}' already exists.")
        
#         return file_path




#     def __str__(self):
#         return f"{self.name} - {self.task_type.name}"
class FileTemplate(models.Model):
    """
    FileTemplate defines folder structures, file formats, and platform-specific drive mappings.
    """
    project             = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="file_templates", help_text="Project associated with the template")
    task_type           = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name="file_templates", help_text="Task type associated with the template")
    folder_structure    = models.JSONField(help_text="JSON configuration for folder structure and file formats. Example: { '00_input': {...}, '01_work': {...} }")
    # drive_mapping = models.JSONField(default=dict,help_text="Platform-specific drive mapping. Example: { 'windows': 'D:/', 'mac': '/Volumes/WorkDrive/' }")
    drive_mapping       = models.JSONField(default=dict, help_text=(
                                                                            "Drive mappings for server and local platforms. "
                                                                            "Example: { "
                                                                            "'server': {'windows': 'Z:/server_data'}, "
                                                                            "'local': {'windows': 'D:/local_data', 'mac': '/Volumes/WorkDrive'} "
                                                                            "}"
                                                                         ),)
    task_folder_mapping = models.JSONField(default=dict, help_text=(
                                                                        "Folder mappings for server and local platforms. "
                                                                        "{'BGL': '01_BGL', 'PEN': '02_PEN'}, "
                                                                        "}"
                                                                         ),)                                                         
    description      = models.TextField(blank=True, null=True, help_text="Description of the file template")
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    # def generate_path(self, context, folder_key, platform_key, *args, **kwargs):
    #     """
    #     Generate a file path using client-provided platform_key and context.
    #     """
    #     # Get platform-specific base path
    #     base_drive = self.drive_mapping.get(platform_key)
    #     if not base_drive:
    #         raise ValueError(f"No drive mapping found for platform: {platform_key}")

    #     # Get folder configuration for the given key
        
    #     # print("line 101", self.folder_structure)
    #     print("line 104")
    #     print(kwargs)
    #     print("inside generate_path", context)
    #     if "task_type" in kwargs:
    #         print("kwargs")
    #         template        = self.folder_structure.get(kwargs["task_type"])
    #         folder_config   = template.get(folder_key) 
    #         print("line 107", template)
    #         if not template:
    #             raise ValueError(f"Folder key '{folder_key}' not found in the template.")

    #         print("line 108", folder_config["file_name"])    
    #         print("line 109",folder_config["folder_path"])   

    #         # Substitute placeholders in folder and filename
    #         folder_path = folder_config['folder_path'].format(**context)
    #         file_name = folder_config['file_name'].format(**context)

    #         print("line 115", folder_path)
    #         print("line 116", file_name)

    #         # Return the full path
    #         print("line 119")
    #         path = Path(base_drive)
    #         print(os.path.join(path, folder_path, file_name))

    #         filepath = os.path.join(path, folder_path, file_name)   

    #         # self.normalize_path(platform_key, filepath)

    #         # print(os.path.join(base_drive, folder_path, file_name))
    #         return self.normalize_path(platform_key, filepath)
            # return os.path.join(base_drive, folder_path, file_name)

    def get_drive_path(self, platform, drive_type):
        """
        Get the drive path based on the platform (e.g., 'windows', 'mac')
        and drive type ('server' or 'local').
        """
        if drive_type not in ['server', 'local', 'ftp']:
            raise ValueError("Invalid drive type. Must be 'server' or 'local' or 'ftp'.")
        
        platform_drive = self.drive_mapping.get(drive_type, {}).get(platform)
        if not platform_drive:
            raise ValueError(f"No drive mapping found for {drive_type} on {platform} platform.")
        
        return platform_drive         

    def _get_folder_config(self, task_type, folder_key):
        """
        Helper function to fetch folder configuration for task_type and folder_key.
        Raises an exception if either is not found.
        :param task_type: The task type (e.g., "task1", "task2")
        :param folder_key: The folder key (e.g., "folder_key1")
        :return: Folder configuration for the given task and folder key
        """
        if task_type not in self.folder_structure:
            raise ValueError(f"No folder template found for task type: {task_type}")

        template = self.folder_structure[task_type]

        if folder_key not in template:
            raise ValueError(f"Folder key '{folder_key}' not found in the template.")

        # print("line 177", template[folder_key])    
        return template[folder_key]

    def generate_folder_path(self, context, folder_key, task_type):
        """
        Generate a folder path based on the context and the provided folder_key.
        :param context: A dictionary containing context variables (e.g., project_name, file_id, etc.)
        :param folder_key: The folder key (e.g., "folder_key1")
        :param task_type: The task type (e.g., "task1")
        :return: A string representing the folder path
        """
        # print(f" ------> DEBUG : generate_folder_path : 193")
        # pprint(context)
        # pprint(folder_key)
        # pprint(task_type)

        folder_config = self._get_folder_config(task_type, folder_key)
        # pprint(folder_config)

        # Substitute placeholders in the folder path using the provided context
        # print("line 190")
        # pprint(folder_config['folder_path'])
        folder_path = folder_config['folder_path'].format(**context)
        # pprint(folder_path)

        # print(folder_path)
        return folder_path

    def generate_file_path(self, context, folder_path, folder_key, task_type):
        """
        Generate a file path using the context, folder path, and file name.
        This method will handle the version if provided in the context.
        :param context: A dictionary containing context variables (e.g., version, file_id, etc.)
        :param folder_path: The folder path where the file should be saved
        :param folder_key: The folder key (e.g., "folder_key1")
        :param task_type: The task type (e.g., "task1")
        :return: A string representing the full file name (folder + file name)
        """
        # print(f" ------> DEBUG : generate_file_path : 220")
        # pprint(context)
        # pprint(folder_path)
        # pprint(folder_key)
        # pprint(task_type)

        # print("line 206 inside generate_file_path")
        folder_config = self._get_folder_config(task_type, folder_key)
        # pprint(folder_config)

        # Check if 'version' is in the context, otherwise use a default value like 'v000'
        version = context.get('version', 'v000')  # Default to 'v000' if not present
        # pprint(version)

        # Substitute placeholders in the file name using the provided context
        file_name = folder_config['file_name'].format(version=version, **context)
        # pprint(file_name)
        
        # Return the file name as we already have the folder path
        return file_name

    def generate_path(self, context, folder_key, platform_key, task_type, drive_type, return_folder_only=False, **kwargs):
        """
        Generate the complete path based on the return_folder_only flag:
        - If False (default), return the full path with the file name.
        - If True, return only the full path to the folder (without the file name).
        :param context: The context containing variables to format the paths (e.g., version, file_id, project_name, etc.)
        :param folder_key: The folder key (e.g., "folder_key1")
        :param platform_key: The platform key (e.g., "windows", "mac")
        :param task_type: The task type (e.g., "task1")
        :param return_folder_only: Boolean flag to determine if only the folder path should be returned
        :param kwargs: Additional keyword arguments
        :return: The full path (either folder path or file path) based on the flag
        """
        # Get platform-specific base path (drive mapping)
        # base_drive = self.drive_mapping.get(platform_key)

        # print(f" ------> DEBUG : generate_path : 249")
        # pprint(context)
        # pprint(folder_key)
        # pprint(platform_key)
        # pprint(task_type)
        # pprint(drive_type)
        # pprint(return_folder_only)

        base_drive = self.get_drive_path(platform_key, drive_type)

        if not base_drive:
            raise ValueError(f"No drive mapping found for platform: {platform_key}")
        
        # Generate the folder path using the provided context and task_type
        folder_path = self.generate_folder_path(context, folder_key, task_type)

        # Full folder path combines base drive and folder path
        full_folder_path = Path(base_drive) / folder_path

        # If we only want the folder path, return it directly (folder path includes base path)
        if return_folder_only:
            return self.normalize_path(platform_key, full_folder_path)

        # Generate the file name (relative to folder path)
        file_name = self.generate_file_path(context, folder_path, folder_key, task_type)

        # Full path: base drive + folder path + file name (file path is concatenated correctly)
        full_path = full_folder_path / file_name
        
        return self.normalize_path(platform_key, full_path)

    # def generate_path(self, context, folder_key, platform_key, task_type, return_folder_only=False, **kwargs):
    #     """
    #     Generate the complete path based on the return_folder_only flag:
    #     - If False (default), return the full path with the file name.
    #     - If True, return only the full path to the folder (without the file name).
    #     :param context: The context containing variables to format the paths (e.g., version, file_id, project_name, etc.)
    #     :param folder_key: The folder key (e.g., "folder_key1")
    #     :param platform_key: The platform key (e.g., "windows", "mac")
    #     :param task_type: The task type (e.g., "task1")
    #     :param return_folder_only: Boolean flag to determine if only the folder path should be returned
    #     :param kwargs: Additional keyword arguments
    #     :return: The full path (either folder path or file path) based on the flag
    #     """
    #     # Get platform-specific base path (drive mapping)
    #     base_drive = self.drive_mapping.get(platform_key)
    #     # base_drive = self.get_drive_path(platform, drive_type)

    #     if not base_drive:
    #         raise ValueError(f"No drive mapping found for platform: {platform_key}")
        
    #     # Generate the folder path using the provided context and task_type
    #     folder_path = self.generate_folder_path(context, folder_key, task_type)

    #     # Full folder path combines base drive and folder path
    #     full_folder_path = Path(base_drive) / folder_path

    #     # If we only want the folder path, return it directly (folder path includes base path)
    #     if return_folder_only:
    #         return self.normalize_path(platform_key, full_folder_path)

    #     # Generate the file name (relative to folder path)
    #     file_name = self.generate_file_path(context, folder_path, folder_key, task_type)

    #     # Full path: base drive + folder path + file name (file path is concatenated correctly)
    #     full_path = full_folder_path / file_name
        
    #     return self.normalize_path(platform_key, full_path)
    
    
    
    def normalize_path(self, platform_key, path):
        """
        Normalize the path according to the platform specifications.
        For example, converting path separators for Windows or Mac.
        :param platform_key: The platform key (e.g., "windows", "mac")
        :param path: The path to be normalized
        :return: The normalized path
        """
        # If the platform is Windows, convert to backslashes
        if platform_key == 'windows':
            return path.as_posix().replace("/", "\\")  # Convert all forward slashes to backslashes for Windows
        
        # For macOS/Linux, ensure the path uses forward slashes
        elif platform_key == 'mac' or platform_key == 'linux':
            return path.as_posix()  # Ensure path uses forward slashes (POSIX style)

        # For other platforms, just return the path as is
        return path    

    # def normalize_path(self, platform_key, file_path):
    #     """
    #     """
    #     if platform_key == "windows":
    #         return file_path.replace("/", "\\")
    #     elif platform_key == "mac":
    #         return file_path.replace("/", "/")    
    
    def __str__(self):
        return f"{self.project.code} | {self.task_type.name} | Template"


# class FileRecord(models.Model):
#     """
#     FileRecord tracks dynamically generated file paths for tasks.
#     """
#     STATUS_CHOICES = [
#         ('in_progress', 'In Progress'),
#         ('under_review', 'Under Review'),
#         ('approved', 'Approved'),
#         ('published', 'Published'),
#         ('archived', 'Archived'),
#     ]

#     slug            = models.SlugField(unique=True, blank=True, editable=False)
#     task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="file_records", help_text="Task associated with this file")
#     file_template = models.ForeignKey(FileTemplate, on_delete=models.CASCADE, related_name="file_records", help_text="Template used to generate this file")
#     folder_key = models.CharField(max_length=50, help_text="Folder key in the template (e.g., '00_input', '01_work')")
#     file_path = models.CharField(max_length=255, help_text="Generated file path")
    
#     is_sequence          = models.BooleanField(default=False, help_text="Indicates if this is a sequence of Files (e.g,EXR)")
#     sequence_start_frame = models.IntegerField(null=True, blank=True, help_text="Start frame of the Sequence.")
#     sequence_end_frame   = models.IntegerField(null=True, blank=True, help_text="End frame of the Sequence.")
#     frame_padding        = models.PositiveIntegerField(default=4, help_text="Number of digits in frame numbers, e.g. 4 for 0001.")
    
#     platform = models.CharField(max_length=20, help_text="Platform key (e.g., 'windows', 'mac')")
#     version = models.PositiveIntegerField(default=1, help_text="File version")
#     is_locked = models.BooleanField(default=False, help_text="Is the file locked for editing?")
#     is_checked_out = models.BooleanField(default=False, help_text="Is the file currently checked out?")
#     checked_out_by = models.ForeignKey(
#         Artist,
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name="checked_out_files",
#         help_text="Artist who checked out the file"
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.task.name} | {self.folder_key} | {self.file_path}"




class FileRecord(models.Model):
    STATUS_CHOICES = [
                        ('work_in_progress', 'Work In Progress'),
                        ('under_review', 'Under Review'),
                        ('approved', 'Approved'),
                        ('WFA', 'Waiting For Approval'),
                        ('published', 'Published'),
                        ('archived', 'Archived'),
                    ]

    slug                 = models.SlugField(unique=True, blank=True, editable=False)
    task_id              = models.ForeignKey(Task, null=True, on_delete=models.CASCADE, related_name="file_records")
    
    file_template        = models.ForeignKey(FileTemplate, on_delete=models.CASCADE, related_name="file_records", verbose_name="File Template Assigned")
    
    folder_key           = models.CharField(max_length=50, help_text="Folder key in the template (e.g., '00_input', '01_work')")
    
    is_sequence          = models.BooleanField(default=False, help_text="Indicates if this is a sequence of Files (e.g,EXR)")
    sequence_start_frame = models.IntegerField(null=True, blank=True, help_text="Start frame of the Sequence.")
    sequence_end_frame   = models.IntegerField(null=True, blank=True, help_text="End frame of the Sequence.")
    frame_padding        = models.PositiveIntegerField(default=4, help_text="Number of digits in frame numbers, e.g. 4 for 0001.")

    file_path            = models.CharField(max_length=255, null=True, blank=True, help_text="Updated file path on the server.")
    ftp_path             = models.CharField(max_length=255, null=True, blank=True, help_text="ftp file path utilized to copy file from server to client using Rclone.")
    platform             = models.CharField(max_length=20,  help_text="Platform key (e.g., 'windows', 'mac')")
    local_path           = models.CharField(max_length=255, null= True, blank=True, help_text="Artist's local file path.")
    preview_path         = models.CharField(max_length=255, null= True, blank=True, help_text="Artist's Work Submission preview path.")
    local_preview_path   = models.CharField(max_length=255, null= True, blank=True, help_text="Artist's Work Submission local preview path.")
    ftp_preview_path     = models.CharField(max_length=255, null= True, blank=True, help_text="Artist's Work Submission ftp preview path.")
    version              = models.PositiveIntegerField(default=1, verbose_name="File Version")
    
    # parent_record        = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name="child_records", help_text="The base or parent file record used as input for this file.")
    
    parent_record        = models.ManyToManyField('self', blank=True, symmetrical=False, related_name="child_records", help_text="The base or parent file record used as input for this file.")
    
    department_from_output = models.JSONField(max_length=100, null=True, blank=True, help_text="List of departments contributing to the input file")
    
    status               = models.CharField(max_length=50, choices=STATUS_CHOICES, default='NYC', help_text="Status of the file.")
    status_message       = models.TextField(null=True, blank=True, help_text="Status Message of the file while Creation/Publish/etc")
    
    app_name             = models.CharField(max_length=100, null=True, blank=True, help_text="Name of the DCC App used (e.g., 'Blender', 'Maya').")
    file_size            = models.IntegerField(null=True, blank=True, help_text="Size of the file in bytes.")
    is_locked            = models.BooleanField(default=False, help_text="Indicates if the file is locked for modifications.")
    is_checked_out       = models.BooleanField(default=False, help_text="Indicates if the file is currently checked out.")
    checked_out_by       = models.ForeignKey( 'userauth.Artist', 
                                               null=True, blank=True, 
                                               on_delete=models.SET_NULL, 
                                               related_name="checked_out_files")
    
    check_out_time      = models.DateTimeField(blank=True, null=True, help_text="Timestamp of when the file was checked out.")
    check_in_time       = models.DateTimeField(blank=True, null=True, help_text="Timestamp of the most recent check-in.")
    created_at          = models.DateTimeField(auto_now_add=True)
    updated_at          = models.DateTimeField(auto_now=True)

   
    # def version_up(self):
    #     """
    #     Create a new version of this file record.
    #     """
    #     # self.is_latest = False  # Mark current record as not latest
    #     # self.save()
    #     self.is_checked_out = False
    #     self.is_locked      = True
    #     self.save()

    #     # Create a new record for the next version
    #     new_record = FileRecord.objects.create(  task_id=self.task,
    #                                              file_template=self.file_template,
    #                                              parent_record=self,
    #                                              version=self.version + 1,
    #                                              status='in_progress',
    #                                            )



    #     return new_record

    def version_up(self, new_local_path):
        """Create a new version of this file record."""

        self.is_checked_out = False
        self.is_locked = True
        self.save()

        #create a new file path for the next version
        # new_local_path = self.local_path.replace(f"v{self.version:03}", f"v{self.version+1:03}" )

        # kitsu_data["preview_version"] = int(re.search(r'\d+', str(new_local_path.split("_")[-1:])).group())
        version = int(re.search(r'\d+', str(new_local_path.split("_")[-1:])).group())

        new_record  = FileRecord.objects.create(task_id                = self.task_id, 
                                                file_template          = self.file_template,
                                                folder_key             = self.folder_key,
                                                platform               = self.platform, 
                                                # version                = self.version + 1,
                                                version                = version,
                                                status                 = "work_in_progress",
                                                local_path             = new_local_path,
                                                app_name               = self.app_name,
                                                department_from_output = self.department_from_output
                                               )
        new_record.parent_record.set([self])
        new_record.save()                                  
        return new_record                                       


    
    def lock(self):
        """Lock the file to prevent modifications."""
        self.is_locked = True
        self.save()

    def unlock(self):
        """Unlock the file to allow modifications."""
        self.is_locked = False
        self.save()

    # def publish(self):
    #     """Publish the file after approval."""
    #     if self.status != "approved":
    #         raise ValueError("Only approved files can be published.")
    #     self.status = "published"
    #     self.is_locked = True  # Lock the file upon publishing
    #     self.published_time = timezone.now()
    #     self.save()

    def publish(self):
        """Publish the file after approval and update the file_path on the server."""
        
        if self.status != "approved":
            raise ValueError("Only approved files can be published.")

        #Todo generate server path on publish 
        file_path = self.local_path.replace("local")

        self.file_path = file_path
        self.status = "published"
        self.is_locked = True  # Lock the file upon publishing
        self.published_time = timezone.now()
        self.save()        

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.task_id.name}_{uuid.uuid4().hex[:4]}")
        
        # if not self.file_path:
        #     context = {
        #                 # 'project_code':         self.task_id.task_type_id.department_id.name,
        #                 'project_code'        : self.task_id.shot.sequence_id.project_id.code,
        #                 'task_name'           : self.task_id.name,
        #                 'scene_name'          : self.task_id.shot.sequence_id.sequence_number,
        #                 'task_type_short_name': self.task_id.task_type_id.short_name, 
        #                 'shot_name'           : self.task_id.shot.shot_number if self.task_id.shot else '',
        #                 'version'             : f"v{self.version:03}",
        #              }
            # print("data for the path------------")
            # print(context)
            # self.file         
        
        if self.file_path:
            try:
                self.file_size = os.path.getsize(self.file_path)/(1024*1024)
            except OSError:
                self.file_size = None
        
            # self.file_path = self.file_template.generate_path(context)
        super(FileRecord, self).save(*args, **kwargs)

    
    def check_out(self, artist):
        """
        Check out the file for editing by an artist.
        """
        if self.is_locked:
            raise ValueError("File is locked and cannot be checked out.")
        
        if self.is_checked_out:
            raise ValueError(f"File is already checked out by {self.checked_out_by.employee.employee_name}.")
        
        self.is_checked_out = True
        self.checked_out_by = artist
        self.check_out_time = timezone.now()
        self.save()

    
    def check_in(self, status=None):
        """
        Check in the file and optionally update its status.
        """
        if not self.is_checked_out:
            raise ValueError("File is not checked out.")
        
        self.is_checked_out = False
        self.checked_out_by = None
        self.check_in_time = timezone.now()
        if status:
            self.status = status
        self.save()         

    # def save(self, *args, **kwargs):
    #     if not self.slug:
    #         self.slug = slugify(f"{self.task.name}_{uuid.uuid4().hex[:4]}")
    #     if not self.file_path:
    #         self.file_path = self.generate_file_path()
    #     super(FileRecord, self).save(*args, **kwargs)

    # def __str__(self):
    #     if self.file_path:
    #         return f"{os.path.basename(self.file_path)} (v{self.version}) - {self.status}"
    #     return self.slug    

    def __str__(self):
        project_code  = self.task_id.shot.sequence_id.project_id.code
        if self.checked_out_by:
            if self.file_path:
                return f"SERVER | {project_code} | FileRecord: {os.path.basename(self.file_path)}  created | Task: {self.task_id.name} | USER: {self.checked_out_by.employee.employee_name} | STATUS: {self.status} | VERSION: {self.version} "
            elif self.local_path:
                return f"LOCAL  | {project_code} | FileRecord: {os.path.basename(self.local_path)} created | Task: {self.task_id.name} | USER: {self.checked_out_by.employee.employee_name} | STATUS: {self.status} | VERSION: {self.version}"
        return self.slug    