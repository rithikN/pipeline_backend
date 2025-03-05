from django.db import models
# from userauth.models import Department
import os



# Create your models here.
# class TaskType(models.Model):
#     name = models.CharField(max_length=100, unique=True)  # e.g., Modeling, Texturing, Animation
#     description = models.TextField(blank=True, null=True)
#     # dcc_apps = models.ManyToManyField('DCCApp.DCCApp', related_name="task_type_supported_by_dccapp")  # Many-to-Many relationship with DCCApp
#     dcc_apps = models.ManyToManyField('DCCApp', related_name="task_type_supported_by_dccapp")  # Many-to-Many relationship with DCCApp
#     default_output_format = models.CharField(max_length=10, blank=True, null=True)  # e.g., FBX, EXR

#     def __str__(self):
#         return self.name


# Create your models here.
class DCCApp(models.Model):
    SOFTWARE_CATEGORIES = [
                            ('Modeling', 'Modeling'),
                            ('Texturing', 'Texturing'),
                            ('Animation', 'Animation'),
                            ('Compositing', 'Compositing'),
                            ('Lighting', 'Lighting'),
                            ('Rigging', 'Rigging'),
                            ('Layout', 'Layout'),
                        ]
    
    name = models.CharField(max_length=100, help_text="Dcc App name e.g., Maya, Blender, Nuke")  # e.g., Maya, Blender, Nuke
    category = models.CharField(max_length=50, choices=SOFTWARE_CATEGORIES, help_text="Dcc App Primary Category")  # Primary category
    version = models.CharField(max_length=50, blank=True, null=True, help_text='e.g., "2022", "4.3", "15"')  # Optional version, e.g., "2022"
    working_format = models.CharField(max_length=50, help_text='# e.g., ".mb" for Maya Binary')  # e.g., ".mb" for Maya Binary
    output_format = models.CharField(max_length=50, help_text='# Primary output format (e.g., ".obj" for OBJ export)')  # Primary output format (e.g., ".obj" for OBJ export)
    render_engine = models.CharField(max_length=50, blank=True, null=True,verbose_name="Render Engine")  # Optional render engine
    default_config = models.TextField(blank=True, null=True, verbose_name="JSON or YAML for config settings")  # JSON or YAML for config settings
    executable_path = models.CharField(max_length=250, blank=True, null=True, help_text='Excecutable path or the app') 
    # Link DCCApp to multiple departments
    departments = models.ManyToManyField("userauth.Department", blank=True, related_name="dcc_apps_used_in_department", verbose_name="Departments related to the DCCApp")
    
    # Link DCCApp to multiple task types
    task_types = models.ManyToManyField('task.TaskType', blank=True, related_name="dcc_apps_used_for_given_tasktype", verbose_name="TaskType related to the DCCApp")
    
    # List supported output formats as comma-separated values (e.g., "FBX,OBJ")
    supported_output_formats = models.CharField(max_length=255, blank=True, null=True, verbose_name="Suported Output Formats")
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)

    def __str__(self):
        return f"{self.name} ({self.category}) | v{self.version or 'N/A'}"

    def supports_format(self, file_format):
        """Check if the DCC app supports a given output format."""
        if not self.supported_output_formats:
            return False
        supported_formats = [fmt.strip().lower() for fmt in self.supported_output_formats.split(",")]
        return file_format.lower() in supported_formats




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


# from django.db import models
# from project.models import Project
# from task.models import TaskType

# class FileTemplate(models.Model):
#     """
#     FileTemplate model for managing folder structures and drive mappings for tasks.
#     """
#     project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="file_templates", help_text="Project associated with the template")
#     task_type = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name="file_templates", help_text="Task type associated with the template")
#     folder_structure = models.JSONField(
#         help_text="JSON configuration for folder structure and file formats. Example: { '00_input': {...}, '01_work': {...} }"
#     )
#     drive_mapping = models.JSONField(
#         default=dict,
#         help_text="Drive mappings for platforms. Example: { 'windows': 'D:/', 'mac': '/Volumes/WorkDrive/' }"
#     )
#     description = models.TextField(blank=True, null=True, help_text="Description of the file template")
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def generate_path(self, context, folder_key, platform_key):
#         """
#         Generate a file path using client-provided platform_key and context.
#         """
#         # Get platform-specific base path
#         base_drive = self.drive_mapping.get(platform_key)
#         if not base_drive:
#             raise ValueError(f"No drive mapping found for platform: {platform_key}")

#         # Get folder configuration for the given key
#         folder_config = self.folder_structure.get(folder_key)
#         if not folder_config:
#             raise ValueError(f"Folder key '{folder_key}' not found in the template.")

#         # Substitute placeholders in folder and filename
#         folder_path = folder_config['folder_path'].format(**context)
#         file_name = folder_config['file_name'].format(**context)

#         # Return the full path
#         return f"{base_drive}/{folder_path}/{file_name}"

#     def __str__(self):
#         return f"{self.project.code} | {self.task_type.name} | Template"


# class FileTemplate(models.Model):
#     project_id = models.ForeignKey('project.Project', on_delete=models.CASCADE, related_name="file_template_defined_for_the_project", verbose_name="File Template related to the Project")
#     task_type_id = models.ForeignKey('task.TaskType', on_delete=models.SET_NULL, null=True, blank=True, related_name="file_template_defined_for_the_tasktype")
#     department_id = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="department")  # Use ForeignKey to Department
#     template_path = models.CharField(max_length=255, help_text="Path template with placeholders")  # Path template with placeholders
#     filename_template = models.CharField(max_length=100, help_text='# Filename template: e.g., "shot_{shot}_{task}_{version}"')  # Filename template, e.g., "shot_{shot}_{task}_{version}"
#     output_format = models.CharField(max_length=10, default="FBX", verbose_name="Output format extension")  # Output format extension

#     def __str__(self):
#         return f"{self.project_id.code}|{self.department_id.name}|{self.task_type_id.name}"

#     def generate_path(self, artist_name, shot_number, version=1):
#         # Substitute placeholders in template path
#         folder_path = self.template_path.replace("{project}", self.project.name)
#         folder_path = folder_path.replace("{department}", self.department.dept_name)  # Use dept_name from Department model
#         folder_path = folder_path.replace("{shot}", shot_number)
#         folder_path = folder_path.replace("{artist}", artist_name)
        
#         # Substitute placeholders in filename template
#         filename = self.filename_template.replace("{shot}", shot_number)
#         filename = filename.replace("{task}", self.task_type.name if self.task_type else "general")
#         filename = filename.replace("{version}", f"{version:03}")  # Zero-padded version number
        
#         # Complete path with extension
#         return f"{folder_path}/{filename}.{self.output_format.lower()}"        