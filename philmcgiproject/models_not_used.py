from django.db import models
from django.contrib.postgres.fields import JSONField
from PIL import Image
from django.core.files import File
import os
from userauth.models import Artist, Department, Tech


# class DCCApp(models.Model):
#     SOFTWARE_CATEGORIES = [
#         ('Modeling', 'Modeling'),
#         ('Texturing', 'Texturing'),
#         ('Animation', 'Animation'),
#         ('Compositing', 'Compositing'),
#         ('Lighting', 'Lighting'),
#         ('Rigging', 'Rigging'),
#         ('Layout', 'Layout'),
#     ]
    
#     name = models.CharField(max_length=100)  # e.g., Maya, Blender, Nuke
#     category = models.CharField(max_length=50, choices=SOFTWARE_CATEGORIES)  # Primary category
#     version = models.CharField(max_length=50, blank=True, null=True)  # Optional version, e.g., "2022"
#     working_format = models.CharField(max_length=50)  # e.g., ".mb" for Maya Binary
#     output_format = models.CharField(max_length=50)  # Primary output format (e.g., ".obj" for OBJ export)
#     render_engine = models.CharField(max_length=50, blank=True, null=True)  # Optional render engine
#     default_config = models.TextField(blank=True, null=True)  # JSON or YAML for config settings
    
#     # Link DCCApp to multiple departments
#     departments = models.ManyToManyField(Department, related_name="dcc_apps")
    
#     # Link DCCApp to multiple task types
#     task_types = models.ManyToManyField('TaskType', related_name="dcc_apps")
    
#     # List supported output formats as comma-separated values (e.g., "FBX,OBJ")
#     supported_output_formats = models.CharField(max_length=255, blank=True, null=True)
    
#     def __str__(self):
#         return f"{self.name} ({self.category}) - v{self.version or 'N/A'}"

#     def supports_format(self, file_format):
#         """Check if the DCC app supports a given output format."""
#         if not self.supported_output_formats:
#             return False
#         supported_formats = [fmt.strip().lower() for fmt in self.supported_output_formats.split(",")]
#         return file_format.lower() in supported_formats 


# class TaskType(models.Model):
#     name = models.CharField(max_length=100, unique=True)  # e.g., Modeling, Texturing, Animation
#     description = models.TextField(blank=True, null=True)
#     dcc_apps = models.ManyToManyField('DCCApp', related_name="task_types")  # Many-to-Many relationship with DCCApp
#     default_output_format = models.CharField(max_length=10, blank=True, null=True)  # e.g., FBX, EXR

#     def __str__(self):
#         return self.name


  
# Create your models here.
class Project(models.Model):
    """
    The Project Model
    
    This will define high-level project information such as 
    title, description, client details, start and end dates, and status (e.g., in progress, completed, on hold).

    The Project model will include project-lvel meta data and a choice field for project_type(Film or Episodic).
    
    Along with content_type (e.g., VFX, CG, 2D Animation, Mixed).
    """
    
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
    """
    The ProjectConfig model will store technical specifications for each project.
    This configuration will linked to the Project model via a one to one relationship.
    """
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


class Episode(models.Model):
    
    STATUS_CHOICES = [
                        ('NOT_YET_STARTED', 'Not Yet Started'), 
                        ('IN_PROGRESS', 'In Progress'), 
                        ('COMPLETED', 'Completed'), 
                        ('ON_HOLD', 'On Hold'), 
                        ('CANCELED', 'Canceled'), 
                    ]

    project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="episodes")
    episode_number = models.CharField(max_length=10)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED')


    def __str__(self):
        return f"{self.project.name} - Episode {self.episode_number}"



class Sequence(models.Model):
    STATUS_CHOICES = [
                        ('NOT_YET_STARTED', 'Not Yet Started'), 
                        ('IN_PROGRESS', 'In Progress'), 
                        ('COMPLETED', 'Completed'), 
                        ('ON_HOLD', 'On Hold'), 
                        ('CANCELED', 'Canceled'), 
                    ]
    project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='sequences')
    episode_id = models.ForeignKey(Episode, on_delete=models.CASCADE, related_name='sequences', blank=True, null=True)
    sequence_number = models.CharField(max_length=10)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED')

    def __str__(self):
        return f"{self.project.name} - Sequence{self.sequence_number}"


class Shot(models.Model):
    STATUS_CHOICES = [
                        ('NOT_YET_STARTED', 'Not Yet Started'), 
                        ('IN_PROGRESS', 'In Progress'), 
                        ('COMPLETED', 'Completed'), 
                        ('ON_HOLD', 'On Hold'), 
                        ('CANCELED', 'Canceled'), 
                    ]
    sequence_id = models.ForeignKey(Sequence, on_delete=models.CASCADE, related_name ='shots')
    shot_number = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    duration = models.DecimalField(max_digits=5, decimal_places=2)
    start_frame = models.IntegerField()
    end_frame = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED')
    # assigned_team = models.ManyToManyField(Employee, related_name='assigned_shots', blank=True)
    assigned_team = models.ManyToManyField(Artist, related_name='assigned_shots', blank=True)
   

    def __str__(self):
        return f"{self.sequence.project.name} - Sequence {self.sequence.sequence_number} - Shot {self.shot_number}"
    pass







# class Task(models.Model):
#     shot = models.ForeignKey(Shot, on_delete=models.CASCADE, related_name="tasks")
#     task_type = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name="tasks")
#     name = models.CharField(max_length=100)  # Custom name for each task instance
#     assigned_to = models.ForeignKey('Employee', on_delete=models.SET_NULL, null=True, blank=True)
#     status = models.CharField(max_length=20, default="pending")
#     start_date = models.DateField(blank=True, null=True)
#     end_date = models.DateField(blank=True, null=True)
#     dependencies = models.ManyToManyField('self', symmetrical=False, blank=True)
#     reference_files = models.ManyToManyField('ReferenceFile', related_name="tasks", blank=True)

#     # Override default properties from TaskType if needed
#     assigned_software = models.ManyToManyField(DCCApp, related_name="tasks", blank=True)  # Specific software for this task
#     required_output_formats = models.CharField(max_length=10, blank=True, null=True)  # e.g., "FBX" for Modeling

#     def save(self, *args, **kwargs):
#         # If task_type exists, use its properties as defaults if no overrides are provided
#         if self.task_type:
#             if not self.assigned_software.exists():
#                 self.assigned_software.set(self.task_type.dcc_apps.all())  # Inherit software from TaskType
#             if not self.output_format:
#                 self.output_format = self.task_type.default_output_format
#         super(Task, self).save(*args, **kwargs)

#     def __str__(self):
#         return self.name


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


class FileRecord(models.Model):

    TASK_STATUS_CHOICES = [
        ('in_progress', 'In Progress'),      # The file is currently being worked on
        ('completed', 'Completed'),          # The file is finished being worked on
        ('archived', 'Archived'),            # The file is archived and no longer actively worked on 
        ('under_review', 'Under Review'),    # The file is being reviewed, probably by a reviewer
        ('ready_for_work', 'Ready for Work'),# The file is ready for further work after dependencies have been completed
        ('on_hold', 'On Hold'),              # The file is temporarily paused or on hold for some reason
        ('published', 'Published'),          # The file is published and available for production
    ]

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="file_records")
    file_template = models.ForeignKey(FileTemplate, on_delete=models.CASCADE, related_name="file_records")
    file_path = models.CharField(max_length=255)
    # created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
    created_by = models.ForeignKey(Artist, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=50, choices=TASK_STATUS_CHOICES, default="in_progress")
    # checked_out_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="checked_out_files")
    checked_out_by = models.ForeignKey(Artist, on_delete=models.SET_NULL, null=True, blank=True, related_name="checked_out_files")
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

    def increment_version(self):
        """Increment the version number of the file."""
        self.version += 1
        self.save()

    def publish(self):
        """Publish the file, making it available for production."""
        if self.status != "completed":
            raise ValueError("Only completed files can be published.")
        
        self.status = "published"
        self.is_draft = False
        self.increment_version()  # Optionally increment version when publishing
        self.save()
        
        # Notify dependent files if any
        for dependent_file in self.dependent_files.all():
            if all(dep.status == "published" for dep in dependent_file.dependencies.all()):
                dependent_file.update_status("ready_for_work")



class ReferenceFile(models.Model):
    REFERENCE_TYPES = [
        ('animatic', 'Animatic'),
        ('plate', 'Plate'),
        ('storyboard', 'Storyboard'),
        ('moodboard', 'Moodboard'),
    ]

    project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="reference_files")
    reference_type = models.CharField(max_length=50, choices=REFERENCE_TYPES)
    description = models.TextField(blank=True, null=True)
    
    # For Image Sequence / Plate Management
    is_sequence = models.BooleanField(default=False)  # Mark if it's a sequence (like plates)
    file_path = models.CharField(max_length=255, blank=True, null=True)  # Path to sequence folder
    file_pattern = models.CharField(max_length=100, blank=True, null=True)  # e.g., "plate_###.exr"
    start_frame = models.PositiveIntegerField(blank=True, null=True)
    end_frame = models.PositiveIntegerField(blank=True, null=True)
    
    # Additional Metadata
    version = models.PositiveIntegerField(default=1)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    # uploaded_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_files")
    uploaded_by = models.ForeignKey(Tech, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_files")

    def __str__(self):
        return f"{self.project.name} - {self.reference_type} - v{self.version}"        









# class Schedule(models.Model):
#     project_id = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='schedules')
#     task_id = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='schedules')
#     assigned_to_employee= models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True)  # Employee assigned to this schedule
#     due_date = models.DateField()
#     status = models.CharField(max_length=20, default='pending')
#     notes = models.TextField(blank=True, null=True)  # Any notes about the schedule

#     def __str__(self):
#         return f"Schedule for {self.task} in {self.project.name}"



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
#     task_id = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='reviews')
#     file_record_id = models.ForeignKey(FileRecord, on_delete=models.CASCADE, related_name='reviews')
#     reviewer = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, related_name="reviews")
#     feedback = models.TextField()  # Reviewer's feedback on the file
#     status = models.CharField(max_length=20, default="in_review")  # in_review, approved, revisions_requested
#     version = models.PositiveIntegerField()  # Version of file under review
#     date_submitted = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Review for {self.file_record} by {self.reviewer} - {self.status}"

#     def approve(self):
#         self.status = "approved"
#         self.file_record.update_status_and_notify_dependencies("published")
#         self.save()






# Compatibility Check Function
# def is_compatible_software(task, dcc_app):
#     required_formats = set(task.required_output_formats.split(","))
#     supported_formats = set(dcc_app.supported_output_formats.split(","))
#     return required_formats.issubset(supported_formats)

# # Example Usage
# if is_compatible_software(task_ep1_1_modeling, maya):
#     print("Maya is compatible with the task requirements.")
# else:
#     print("Maya does not support the required output formats for this task.")

# if is_compatible_software(task_ep1_1_modeling, blender):
#     print("Blender is compatible with the task requirements.")
# else:
#     print("Blender does not support the required output formats for this task.")    


class Asset(models.Model):
    ASSET_TYPES = [
        ('Model', 'Model'),
        ('Texture', 'Texture'),
        ('Rig', 'Rig'),
        ('Animation', 'Animation'),
    ]
    
    STATUS_CHOICES = [
        ('wip', 'Work in Progress'),
        ('review', 'In Review'),
        ('approved', 'Approved'),
        ('published', 'Published'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='assets')
    name = models.CharField(max_length=255)
    asset_type = models.CharField(max_length=50, choices=ASSET_TYPES)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='assets')
    version = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='wip')
    
    # Additional fields
    dependencies = models.ManyToManyField('self', symmetrical=False, related_name='dependent_assets', blank=True)
    preview_image = models.ImageField(upload_to='asset_previews/', null=True, blank=True)  # Optional preview image
    # created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_assets")
    created_by = models.ForeignKey(Artist, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_assets")
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} (v{self.version}) - {self.asset_type}"

    def increment_version(self):
        """Increment the version of the asset, commonly done when publishing a new update."""
        self.version += 1
        self.save()

    def publish(self):
        """Set asset status to published, making it available for use in production."""
        self.status = 'published'
        self.save()









