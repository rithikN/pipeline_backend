from django.db import models
from django.contrib.postgres.fields import JSONField
from PIL import Image
from django.core.files import File
import os

# Create your models here.
class Project(models.Model):
    PROJECT_TYPES = [   
                        ('FILM', 'Film'),
                        ('EPISODIC', 'Episodic')
                    ]
    
    CONTENT_TYPES = [
                        ('VFX', 'VFX'), 
                        ('3D Animation', '3D Animation'), 
                        ('2D Animation', '2D Animation'), 
                        ('CG', 'CG'), 
                        ('Mixed', 'Mixed'),
                    ]

    STATUS_CHOICES = [
                        ('NOT_YET_STARTED', 'Not Yet Started'), 
                        ('IN_PROGRESS', 'In Progress'), 
                        ('COMPLETED', 'Completed'), 
                        ('ON_HOLD', 'On Hold'), 
                        ('CANCELED', 'Canceled'), 
                    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    project_type = models.CharField(max_length=10, choices=PROJECT_TYPES)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    client = models.CharField(max_length=255, blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=CONTENT_TYPES,default='NOT_YET_STARTED')
    thumbnail = models.ImageField(upload_to='project_thumbnails/', blank=True, null=True)  # New thumbnail field

    def generate_thumbnail(image_path, thumbnail_path, size=(300, 200)):
        """Generate a thumbnail of the image at image_path."""
        with Image.open(image_path) as img:
            img.thumbnail(size)
            img.save(thumbnail_path, format='JPEG')

    def __str__(self):
        return self.name        



class ProjectConfig(models.Model):
    project_id = models.OneToOneField(Project, on_delete=models.CASCADE, related_name="config")
    fps = models.IntegerField(default=24)  # Frames per second
    handle = models.IntegerField(default=8)  # Frame handles for lead-in and lead-out
    resolution_width = models.IntegerField(default=1920)
    resolution_height = models.IntegerField(default=1080)
    color_space = models.CharField(max_length=50, default="sRGB")
    render_resolution = models.CharField(max_length=50, default="Full HD")
    aspect_ratio = models.DecimalField(max_digits=4, decimal_places=2, default=1.78)  # e.g., 16:9
    # Store complex configuration details as JSON
    additional_settings = JSONField(blank=True, null=True)

    def __str__(self):
        return f"Config for {self.project.name}"        

# class ProjectConfig(models.Model):
#     project = models.OneToOneField(Project, on_delete=models.CASCADE, related_name="config") 
#     fps = models.IntegerField(default=24) #Frames per second
#     handle = models.IntegerField(default=8) #Frame handles, for lead-in and lead-out
#     resolution_width = models.IntegerField(default=1920)
#     resolution_height = models.IntegerField(default=1080)
#     color_space = models.CharFiled(max_length=50, default="sRGB")
#     render_resolution = models.CharField(max_length=50, default="FULL HD") #e.g, Full Hd, 4K
#     aspect_ration = models.DecimalField(max_digits=4, decimal_places=2, default=1.78) #e.g, 16:9

#     def __str__(self):
#         return f"Config for {self.project.name}"


class Episode(models.Model):
    project_id = models.ForeignKey(Project, on_delet=models.CASCADE, related_name="episodes")
    episode_number = models.CharField(max_length=10)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED')


    def __str__(self):
        return f"{self.project.name} - Episode {self.episode_number}"



class Sequence(models.Model):
    project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='sequences')
    episode_id = models.ForeignKey(Episode, on_delete=models.CASCADE, related_name='sequences', blank=True, null=True)
    sequence_number = models.CharField(max_length=10)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=CONTENT_TYPES,default='NOT_YET_STARTED')

    def __str__(self):
        return f"{self.project.name} - Sequence{self.sequence_number}"


class Shot(models.Model):
    sequence_id = models.ForeignKey(Sequence, on_delete=models.CASCADE, related_name ='shots')
    shot_number = model.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    duration = models.DecimalField(max_digits=5, decimal_places=2)
    start_frame = models.IntegerField(max_length=5)
    end_frame = models.IntegerField(max_length=5)
    status = models.CharField(max_length=20, choices=CONTENT_TYPES,default='NOT_YET_STARTED')
    assigned_team = models.ManyToManyField(Employee, related_name='assigned_shots', blank=True)

    def __str__(self):
        return f"{self.sequence.project.name} - Sequence {self.sequence.sequence_number} - Shot {self.shot_number}"
    pass


# class Task(models.Model):
#     shot = models.ForeignKey(Shot, on_delete=models.CASCADE, related_name='tasks')
#     task_type = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name='tasks')
#     assigned_to = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'user_type__type_name': 'Artist'})
#     status = models.CharField(max_length=20, default='pending')
#     start_date = models.DateField(blank=True, null=True)
#     end_date = models.DateField(blank=True, null=True)
#     dependencies = models.ManyToManyField('self', symmetrical=False, blank=True)
#     software = models.ForeignKey(DCCApp, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')  # Specific software for this task

#     def __str__(self):
#         return f"{self.task_type.name} - {self.shot}"



# class Task(models.Model):
#     shot_id = models.ForeignKey(Shot, on_delete=models.CASCADE, related_name='tasks')
#     task_type = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name='tasks')
#     assigned_to = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'user_type__type_name': 'Artist'})
#     status = models.CharField(max_length=20, default='pending')
#     start_date = models.DateField(blank=True, null=True)
#     end_date = models.DateField(blank=True, null=True)
#     dependencies = models.ManyToManyField('self', symmetrical=False, blank=True)
#     software_options = models.ManyToManyField(DCCApp, related_name='tasks')  # Multiple software options for the task
#     required_output_formats = models.CharField(max_length=50, default="FBX,OBJ")  # Allowed output formats, comma-separated
#     reference_files = models.ManyToManyField(ReferenceFile, related_name="tasks", blank=True)

#     def __str__(self):
#         return f"{self.task_type.name} - {self.shot}"

#     def add_reference_file(self, reference_file):
#         """Add a reference file to the task."""
#         if isinstance(reference_file, ReferenceFile):
#             self.reference_files.add(reference_file)

    # def __str__(self):
    #     return f"{self.task_type.name} - {self.shot}"
        


class Task(models.Model):
    shot = models.ForeignKey(Shot, on_delete=models.CASCADE, related_name="tasks")
    task_type = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name="tasks")
    name = models.CharField(max_length=100)  # Custom name for each task instance
    assigned_to = models.ForeignKey('Employee', on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, default="pending")
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    dependencies = models.ManyToManyField('self', symmetrical=False, blank=True)
    reference_files = models.ManyToManyField('ReferenceFile', related_name="tasks", blank=True)

    # Override default properties from TaskType if needed
    assigned_software = models.ManyToManyField(DCCApp, related_name="tasks", blank=True)  # Specific software for this task
    required_output_formats = models.CharField(max_length=10, blank=True, null=True)  # e.g., "FBX" for Modeling

    def save(self, *args, **kwargs):
        # If task_type exists, use its properties as defaults if no overrides are provided
        if self.task_type:
            if not self.assigned_software.exists():
                self.assigned_software.set(self.task_type.dcc_apps.all())  # Inherit software from TaskType
            if not self.output_format:
                self.output_format = self.task_type.default_output_format
        super(Task, self).save(*args, **kwargs)

    def __str__(self):
        return self.name




# class Task(models.Model):
#     shot_id = models.ForeignKey(Shot, on_delete=models.CASCADE, related_name='tasks')
#     task_type = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name='tasks')
#     assigned_to = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'user_type__type_name': 'Artist'})
#     status = models.CharField(max_length=20, default='pending')
#     start_date = models.DateField(blank=True, null=True)
#     end_date = models.DateField(blank=True, null=True)
#     dependencies = models.ManyToManyField('self', symmetrical=False, blank=True)
#     software_options = models.ManyToManyField(DCCApp, related_name='tasks')  # Multiple software options for the task
#     required_output_formats = models.CharField(max_length=50, default="FBX,OBJ")  # Allowed output formats, comma-separated
#     reference_files = models.ManyToManyField(ReferenceFile, related_name="tasks", blank=True)

#     def __str__(self):
#         return f"{self.task_type.name} - {self.shot}"

#     def add_reference_file(self, reference_file):
#         """Add a reference file to the task."""
#         if isinstance(reference_file, ReferenceFile):
#             self.reference_files.add(reference_file)


class TaskType(models.Model):
    name = models.CharField(max_length=100, unique=True)  # e.g., Modeling, Texturing, Animation
    description = models.TextField(blank=True, null=True)
    dcc_apps = models.ManyToManyField(DCCApp, related_name="task_types")  # Many-to-Many relationship with DCCApp
    default_output_format = models.CharField(max_length=10, blank=True, null=True)  # e.g., FBX, EXR

    def __str__(self):
        return self.name



# class TaskType(models.Model):
#     name = models.CharField(max_length=100)  # e.g., Modeling, Texturing, Animation, Rigging, Layout
#     description = models.TextField(blank=True, null=True)  # Optional description

#     def __str__(self):
#         return self.name



class Schedule(models.Model):
    project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='schedules')
    task_id = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='schedules')
    assigned_to_employee= models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True)  # Employee assigned to this schedule
    due_date = models.DateField()
    status = models.CharField(max_length=20, default='pending')
    notes = models.TextField(blank=True, null=True)  # Any notes about the schedule

    def __str__(self):
        return f"Schedule for {self.task} in {self.project.name}"


# class Review(models.Model):
    
#     REVIEW_STATUS_CHOICES = [
#                                 ('in_review', 'In Review'),               # The task is currently being reviewed
#                                 ('approved', 'Approved'),                 # The task has been approved without revisions
#                                 ('revisions_requested', 'Revisions Requested'),  # The reviewer has requested changes
#                                 ('revision_in_progress', 'Revision In Progress'),  # The artist is currently making revisions
#                                 ('final_review', 'Final Review'),         # Final review before sign-off
#                                 ('signed_off', 'Signed Off'),             # The task is complete and officially approved
#                                 ('rejected', 'Rejected'),                 # The task was not approved and may need significant changes
#                             ]

#     task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='reviews')
#     reviewer = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True)  # Any Employee can review
#     feedback = models.TextField()  # Reviewer's feedback on the task
#     status = models.CharField(max_length=20, choices=REVIEW_STATUS_CHOICES , default='in_review')  # Status of the review (e.g., in_review, approved)
#     date_submitted = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Review for {self.task} by {self.reviewer}"

class Review(models.Model):
    REVIEW_STATUS_CHOICES = [
                                ('in_review', 'In Review'),               # The task is currently being reviewed
                                ('approved', 'Approved'),                 # The task has been approved without revisions
                                ('revisions_requested', 'Revisions Requested'),  # The reviewer has requested changes
                                ('revision_in_progress', 'Revision In Progress'),  # The artist is currently making revisions
                                ('final_review', 'Final Review'),         # Final review before sign-off
                                ('signed_off', 'Signed Off'),             # The task is complete and officially approved
                                ('rejected', 'Rejected'),                 # The task was not approved and may need significant changes
                            ]
    task_id = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='reviews')
    file_record_id = models.ForeignKey(FileRecord, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, related_name="reviews")
    feedback = models.TextField()  # Reviewer's feedback on the file
    status = models.CharField(max_length=20, default="in_review")  # in_review, approved, revisions_requested
    version = models.PositiveIntegerField()  # Version of file under review
    date_submitted = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review for {self.file_record} by {self.reviewer} - {self.status}"

    def approve(self):
        self.status = "approved"
        self.file_record.update_status_and_notify_dependencies("published")
        self.save()



# class DCCApp(models.Model):

#     SOFTWARE_CATEGORIES = [
#         ('Modeling', 'Modeling'),
#         ('Texturing', 'Texturing'),
#         ('Animation', 'Animation'),
#         ('Compositing', 'Compositing'),
#         ('Lighting', 'Lighting'),
#         ('Rigging', 'Rigging'),
#         ('Layout', 'Layout'),
#         # Add more categories as needed
#     ]

#     name = models.CharField(max_length=100)  # e.g., Maya, Blender, Nuke
#     category = models.CharField(max_length=50, choices=SOFTWARE_CATEGORIES)
#     version = models.CharField(max_length=50, blank=True, null=True)  # Optional, e.g., "2022"
#     working_format = models.CharField(max_length=50)  # e.g., ".mb" for Maya Binary
#     output_format = models.CharField(max_length=50)  # e.g., ".obj" for 3D exports, ".exr" for compositing
#     render_engine = models.CharField(max_length=50, blank=True, null=True)  # e.g., "Cycles", "Arnold"
#     default_config = models.TextField(blank=True, null=True)  # JSON or YAML for configuration settings
#     task_types = models.ManyToManyField('TaskType', related_name="dcc_apps")  # Many-to-Many with TaskType

#     def __str__(self):
#         return f"{self.name} ({self.category}) - v{self.version or 'N/A'}"        


class DCCApp(models.Model):
    SOFTWARE_CATEGORIES = [
        ('Modeling', 'Modeling'),
        ('Texturing', 'Texturing'),
        ('Animation', 'Animation'),
        ('Compositing', 'Compositing'),
        ('Lighting', 'Lighting'),
        ('Rigging', 'Rigging'),
        ('Layout', 'Layout'),
        # Add more categories as needed
    ]
    name = models.CharField(max_length=100)  # e.g., Maya, Blender, Nuke
    category = models.CharField(max_length=50, choices=SOFTWARE_CATEGORIES)
    version = models.CharField(max_length=50, blank=True, null=True)  # Optional, e.g., "2022"
    working_format = models.CharField(max_length=50)  # e.g., ".mb" for Maya Binary
    output_format = models.CharField(max_length=50)  # Primary output format (e.g., ".obj" for OBJ export)
    render_engine = models.CharField(max_length=50, blank=True, null=True)  # Optional render engine
    default_config = models.TextField(blank=True, null=True)  # JSON or YAML for config settings
    supported_output_export_formats = models.CharField(max_length=50)  # e.g., "FBX,OBJ"

    def __str__(self):
        return f"{self.name} ({self.category}) - v{self.version or 'N/A'}"


# Compatibility Check Function
def is_compatible_software(task, dcc_app):
    required_formats = set(task.required_output_formats.split(","))
    supported_formats = set(dcc_app.supported_output_formats.split(","))
    return required_formats.issubset(supported_formats)

# Example Usage
if is_compatible_software(task_ep1_1_modeling, maya):
    print("Maya is compatible with the task requirements.")
else:
    print("Maya does not support the required output formats for this task.")

if is_compatible_software(task_ep1_1_modeling, blender):
    print("Blender is compatible with the task requirements.")
else:
    print("Blender does not support the required output formats for this task.")    




# class FileTemplate(models.Model):
#     project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="file_templates")
#     task_type = models.ForeignKey(TaskType, on_delete=models.SET_NULL, null=True, blank=True, related_name="file_templates")
#     department = models.CharField(max_length=50)  # e.g., Modeling, Animation, Texturing
#     template_path = models.CharField(max_length=255)  # Template path with placeholders
#     output_format = models.CharField(max_length=10, default="FBX")  # Default output format

#     def __str__(self):
#         return f"{self.department} - {self.task_type} - {self.project.name}"

#     def generate_path(self, artist_name, shot_number):
#         # Substitute placeholders in the template path
#         path = self.template_path.replace("{project}", self.project.name)
#         path = path.replace("{shot}", shot_number)
#         path = path.replace("{artist}", artist_name)
#         path = path.replace("{task}", self.task_type.name if self.task_type else "general")
#         return path


# class FileTemplate(models.Model):
#     project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="file_templates")
#     task_type_id = models.ForeignKey(TaskType, on_delete=models.SET_NULL, null=True, blank=True, related_name="file_templates")
#     department_id = models.CharField(max_length=50)  # e.g., Modeling, Animation, Texturing
#     template_path = models.CharField(max_length=255)  # Path template with placeholders
#     filename_template = models.CharField(max_length=100)  # Filename template, e.g., "shot_{shot}_{task}_{version}"
#     output_format = models.CharField(max_length=10, default="FBX")  # Output format extension

#     def __str__(self):
#         return f"{self.department} - {self.task_type} - {self.project.name}"

#     def generate_path(self, artist_name, shot_number, version=1):
#         # Substitute placeholders in template path
#         folder_path = self.template_path.replace("{project}", self.project.name)
#         folder_path = folder_path.replace("{department}", self.department)
#         folder_path = folder_path.replace("{shot}", shot_number)
#         folder_path = folder_path.replace("{artist}", artist_name)
        
#         # Substitute placeholders in filename template
#         filename = self.filename_template.replace("{shot}", shot_number)
#         filename = filename.replace("{task}", self.task_type.name if self.task_type else "general")
#         filename = filename.replace("{version}", f"{version:03}")  # Zero-padded version number
        
#         # Complete path with extension
#         return f"{folder_path}/{filename}.{self.output_format.lower()}"

class FileTemplate(models.Model):
    project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="file_templates")
    task_type = models.ForeignKey(TaskType, on_delete=models.SET_NULL, null=True, blank=True, related_name="file_templates")
    department_id = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="file_templates")  # Use ForeignKey to Department
    template_path = models.CharField(max_length=255)  # Path template with placeholders
    filename_template = models.CharField(max_length=100)  # Filename template, e.g., "shot_{shot}_{task}_{version}"
    output_format = models.CharField(max_length=10, default="FBX")  # Output format extension

    def __str__(self):
        return f"{self.department} - {self.task_type} - {self.project.name}"

    def generate_path(self, artist_name, shot_number, version=1):
        # Substitute placeholders in template path
        folder_path = self.template_path.replace("{project}", self.project.name)
        folder_path = folder_path.replace("{department}", self.department.dept_name)  # Use dept_name from Department model
        folder_path = folder_path.replace("{shot}", shot_number)
        folder_path = folder_path.replace("{artist}", artist_name)
        
        # Substitute placeholders in filename template
        filename = self.filename_template.replace("{shot}", shot_number)
        filename = filename.replace("{task}", self.task_type.name if self.task_type else "general")
        filename = filename.replace("{version}", f"{version:03}")  # Zero-padded version number
        
        # Complete path with extension
        return f"{folder_path}/{filename}.{self.output_format.lower()}"


# class FileRecord(models.Model):
#     task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="file_records")
#     file_template = models.ForeignKey(FileTemplate, on_delete=models.CASCADE, related_name="file_records")
#     file_path = models.CharField(max_length=255)
#     created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     status = models.CharField(max_length=50, default="in_progress")  # e.g., in_progress, ready_for_review, completed
#     version = models.PositiveIntegerField(default=1)  # Track file version
#     dependencies = models.ManyToManyField('self', symmetrical=False, related_name="dependent_files", blank=True)
    
#     def __str__(self):
#         return f"{self.file_template} - {self.file_path}"

#     def update_status(self, new_status):
#         self.status = new_status
#         self.save()
    
#     def add_dependency(self, dependency):
#         if isinstance(dependency, FileRecord):
#             self.dependencies.add(dependency)        


# class FileRecord(models.Model):
#     task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="file_records")
#     file_template = models.ForeignKey(FileTemplate, on_delete=models.CASCADE, related_name="file_records")
#     file_path = models.CharField(max_length=255)
#     created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
#     version = models.PositiveIntegerField(default=1)  # Tracks file version
#     status = models.CharField(max_length=50, default="in_progress")  # in_progress, ready_for_review, published, approved
#     checked_out_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="checked_out_files")
#     is_draft = models.BooleanField(default=True)  # True if this version is a draft
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     dependencies = models.ManyToManyField('self', symmetrical=False, related_name="dependent_files", blank=True)
#     access_level = models.CharField(max_length=50, choices=[
#                                                                 ('view', 'View Only'),        # Read-only access
#                                                                 ('edit', 'Editable'),         # Can check out and edit
#                                                                 ('review', 'Review Only'),    # Can view and review, but not edit
#                                                             ], default='edit')

#     is_archived = models.BooleanField(default=False)

#     def can_access(self, user):
#         """Method to check if a user has permission to access the file."""
#         if user.user_type.type_name == 'Artist' and self.access_level in ['edit', 'view']:
#             return True
#         elif user.user_type.type_name == 'Reviewer' and self.access_level in ['review', 'view']:
#             return True
#         return False

#     def check_out(self, artist):
#         """Method for an artist to check out the file"""
#         if self.checked_out_by:
#             raise ValueError("File is already checked out.")
#         self.checked_out_by = artist
#         self.save()

#     def check_in(self, new_status):
#         """Method to check in a file with a new status and increment version if needed"""
#         if not self.checked_out_by:
#             raise ValueError("File is not checked out.")
#         self.status = new_status
#         self.checked_out_by = None
#         self.version += 1 if self.is_draft else 0
#         self.is_draft = False
#         self.save()

#     def update_status_and_notify_dependencies(self, new_status):
#         """Update status and notify dependent tasks."""
#         self.status = new_status
#         self.save()
        
#         if new_status == "completed":
#             for dependent_file in self.dependent_files.all():
#                 if all(dep.status == "completed" for dep in dependent_file.dependencies.all()):
#                     dependent_file.update_status("ready_for_work")  

#     def __str__(self):
#         return f"{self.file_template} - {self.file_path}"

    

#     def archive(self):
#         self.is_archived = True
#         self.save()

#     def restore(self):
#         self.is_archived = False
#         self.save()    
                    

class FileRecord(models.Model):

    TASK_STATUS_CHOICES =   [
                                ('in_progress', 'In Progress'), # The file is currently being worked on
                                ('completed', 'Completed'),     # The file is finished being worked on
                                ('archived', 'Archived'),       # The file is archived and no longer actively worked on 
                                ('under_review', 'Under Review'), # The file is being reviewed, probably by a reviewer
                                ('ready_for_work', 'Ready for Work'), # The file is ready for further work after dependencies have been completed
                                ('on_hold', 'On Hold'), #The file is temporarily paused or on hold for some reason.
                            ]


    task_id = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="file_records")
    file_template_id = models.ForeignKey(FileTemplate, on_delete=models.CASCADE, related_name="file_records")
    file_path = models.CharField(max_length=255)
    created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=50, default="in_progress")
    checked_out_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="checked_out_files")
    is_draft = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    dependencies = models.ManyToManyField('self', symmetrical=False, related_name="dependent_files", blank=True)
    access_level = models.CharField(max_length=50, choices=[
                                                                ('view', 'View Only'),
                                                                ('edit', 'Editable'),
                                                                ('review', 'Review Only'),
                                                            ], default='edit')
    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.file_template} - {self.file_path}"

    def can_access(self, user):
        """Check if a user has permission to access the file."""
        if user.user_type.type_name == 'Artist' and self.access_level in ['edit', 'view']:
            return True
        elif user.user_type.type_name == 'Reviewer' and self.access_level in ['review', 'view']:
            return True
        return False

    def check_out(self, artist):
        """Check out the file for editing by an artist."""
        if self.checked_out_by:
            raise ValueError("File is already checked out.")
        self.checked_out_by = artist
        self.save()

    def check_in(self, new_status):
        """Check in the file with a new status, increment version if needed."""
        if not self.checked_out_by:
            raise ValueError("File is not checked out.")
        self.status = new_status
        self.checked_out_by = None
        self.version += 1 if self.is_draft else 0
        self.is_draft = False
        self.save()

    def update_status_and_notify_dependencies(self, new_status):
        """Update status and notify dependent files."""
        self.status = new_status
        self.save()
        
        if new_status == "completed":
            for dependent_file in self.dependent_files.all():
                if all(dep.status == "completed" for dep in dependent_file.dependencies.all()):
                    dependent_file.update_status("ready_for_work")

    def archive(self):
        """Archive the file."""
        self.is_archived = True
        self.save()

    def restore(self):
        """Restore the file from archived status."""
        self.is_archived = False
        self.save()




# class FileRecord(models.Model):
#     task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="file_records")
#     file_template = models.ForeignKey(FileTemplate, on_delete=models.CASCADE, related_name="file_records")
#     file_path = models.CharField(max_length=255)
#     created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     status = models.CharField(max_length=50, default="in_progress")  # e.g., in_progress, ready_for_review, completed
#     dependencies = models.ManyToManyField('self', symmetrical=False, related_name="dependent_files", blank=True)
    
#     def __str__(self):
#         return f"{self.file_template} - {self.file_path}"

#     def update_status(self, new_status):
#         self.status = new_status
#         self.save()


class ReferenceFile(models.Model):
    REFERENCE_TYPES = [
                            ('animatic', 'Animatic'),
                            ('plate', 'Plate'),
                            ('storyboard', 'Storyboard'),
                            ('moodboard', 'Moodboard'),
                      ]

    project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="reference_files")
    reference_type = models.CharField(max_length=50, choices=REFERENCE_TYPES)  # Type of reference, e.g., animatic
    file_path = models.CharField(max_length=255)  # Path to the file on the file system
    description = models.TextField(blank=True, null=True)  # Optional description of the file
    version = models.PositiveIntegerField(default=1)  # Track reference file versions if applicable
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_files")

    def __str__(self):
        return f"{self.project.name} - {self.reference_type} v{self.version}"



from project.models import Project, ProjectConfig, Episode, Sequence, Shot, Task, TaskType, DCCApp, Schedule, Review
from userauth.models import Employee, UserType
from django.contrib.auth.models import User

# ---- Setting up User Types and Employees ----

# Define user types
artist_type = UserType.objects.create(type_name="Artist")
reviewer_type = UserType.objects.create(type_name="Reviewer")

# Create users and employees
user1 = User.objects.create_user(username="john_artist", email="john.artist@example.com", password="password123")
user2 = User.objects.create_user(username="jane_reviewer", email="jane.reviewer@example.com", password="password123")

# Create Employee profiles
artist = Employee.objects.create(user=user1, user_type=artist_type, employee_name="John Artist")
reviewer = Employee.objects.create(user=user2, user_type=reviewer_type, employee_name="Jane Reviewer")

# ---- Setting up DCC Apps ----

# Create software applications with configurations
maya = DCCApp.objects.create(
    name="Maya", category="Modeling", version="2022", working_format=".mb", output_format=".obj", render_engine="Arnold",
    default_config="{'render_samples': 128}"
)
blender = DCCApp.objects.create(
    name="Blender", category="Modeling", version="2.93", working_format=".blend", output_format=".obj", render_engine="Cycles"
)
nuke = DCCApp.objects.create(
    name="Nuke", category="Compositing", version="13.0v4", working_format=".nk", output_format=".exr", render_engine="NukeX"
)

# ---- Setting up Task Types ----

# Define task types and associate with DCC apps
modeling = TaskType.objects.create(name="Modeling", description="3D modeling of assets and characters")
layout = TaskType.objects.create(name="Layout", description="Layout setup for scenes")
rigging = TaskType.objects.create(name="Rigging", description="Skeleton and control setup for animation")
compositing = TaskType.objects.create(name="Compositing", description="Final compositing of rendered assets")

# Link task types to software applications
modeling.dcc_apps.add(maya, blender)
layout.dcc_apps.add(maya)
rigging.dcc_apps.add(maya)
compositing.dcc_apps.add(nuke)

# ---- Setting up a Film Project ----

# 1. Create a Film project with a configuration
film_project = Project.objects.create(
    name="The Big Adventure",
    description="A feature-length animated film.",
    project_type="Film",
    content_type="3D Animation",
    client="Studio ABC",
    start_date="2024-01-01",
    end_date="2024-12-31",
    status="in_progress"
)

# 2. Set the project configuration for the Film project
ProjectConfig.objects.create(
    project=film_project,
    fps=24,
    handle=8,
    resolution_width=4096,
    resolution_height=2160,
    color_space="Rec.709",
    render_resolution="4K",
    aspect_ratio=2.39
)

# 3. Create sequences and shots for the Film project
sequence1 = Sequence.objects.create(project=film_project, sequence_number=1, title="Opening Scene")
sequence2 = Sequence.objects.create(project=film_project, sequence_number=2, title="Climax")

# Shots in Sequence 1
shot1 = Shot.objects.create(sequence=sequence1, shot_number="001", description="Hero enters the scene", duration=5.2)
shot2 = Shot.objects.create(sequence=sequence1, shot_number="002", description="Hero meets the villain", duration=3.8)

# Shots in Sequence 2
shot3 = Shot.objects.create(sequence=sequence2, shot_number="003", description="Final battle", duration=7.5)

# 4. Create tasks for each shot, specifying task type and software
task1 = Task.objects.create(shot=shot1, task_type=modeling, assigned_to=artist, status="in_progress", software=maya)
task2 = Task.objects.create(shot=shot2, task_type=layout, assigned_to=artist, status="pending", software=maya)
task3 = Task.objects.create(shot=shot3, task_type=compositing, assigned_to=artist, status="pending", software=nuke)

# ---- Setting up an Episodic Project ----

# 1. Create an Episodic project with a configuration
episodic_project = Project.objects.create(
    name="Hero's Journey",
    description="An episodic animated series with multiple episodes.",
    project_type="Episodic",
    content_type="2D Animation",
    client="Network XYZ",
    start_date="2024-02-15",
    end_date="2025-02-15",
    status="in_progress"
)

# 2. Set the project configuration for the Episodic project
ProjectConfig.objects.create(
    project=episodic_project,
    fps=30,
    handle=12,
    resolution_width=1920,
    resolution_height=1080,
    color_space="sRGB",
    render_resolution="Full HD",
    aspect_ratio=1.78
)

# 3. Create episodes for the Episodic project
episode1 = Episode.objects.create(project=episodic_project, episode_number=1, title="The Beginning")
episode2 = Episode.objects.create(project=episodic_project, episode_number=2, title="The Journey Continues")

# Sequences in Episode 1
sequence_ep1 = Sequence.objects.create(project=episodic_project, episode=episode1, sequence_number=1, title="Episode 1 - Intro")
sequence_ep2 = Sequence.objects.create(project=episodic_project, episode=episode1, sequence_number=2, title="Episode 1 - Challenge")

# Shots in Sequence_ep1
shot_ep1_1 = Shot.objects.create(sequence=sequence_ep1, shot_number="001", description="Hero's first challenge", duration=5.0)
shot_ep1_2 = Shot.objects.create(sequence=sequence_ep1, shot_number="002", description="Hero reflects", duration=4.2)

# Shots in Sequence_ep2
shot_ep2_1 = Shot.objects.create(sequence=sequence_ep2, shot_number="003", description="Villain's first appearance", duration=6.3)

# 4. Create tasks for each shot in the Episodic project
task_ep1_1 = Task.objects.create(shot=shot_ep1_1, task_type=modeling, assigned_to=artist, status="in_progress", software=blender)
task_ep1_2 = Task.objects.create(shot=shot_ep1_2, task_type=rigging, assigned_to=artist, status="pending", software=maya)
task_ep2_1 = Task.objects.create(shot=shot_ep2_1, task_type=compositing, assigned_to=artist, status="pending", software=nuke)

# ---- Setting up Schedules and Reviews ----

# Schedule tasks for both Film and Episodic projects
Schedule.objects.create(project=film_project, task=task1, assigned_to=artist, due_date="2024-05-01", status="pending")
Schedule.objects.create(project=episodic_project, task=task_ep1_1, assigned_to=artist, due_date="2024-03-15", status="pending")

# Create reviews for some tasks in both Film and Episodic projects
review1 = Review.objects.create(task=task1, reviewer=reviewer, feedback="Good start, but adjust lighting.", status="revisions_requested")
review2 = Review.objects.create(task=task_ep1_1, reviewer=reviewer, feedback="Add more detail to the character.", status="in_review")        