from django.db import models
from django.utils.text import slugify
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from userauth.models import Artist, Tech
import os
import uuid
# from django.contrib.postgres.fields import JSONField

# Create your models here.
# Create your models here.

class StatusChoices(models.TextChoices):
    NOT_YET_STARTED = "Not Yet Started"
    IN_PROGRESS     = "In Progress" 
    APPROVED        = "Approved"
    ON_HOLD         = "On Hold"
    CANCELLED       = "Cancelled"
    IN_REVIEW       = "In Review"
    PUBLISHED       = "Published"  
    RETAKE          = "Retake"


class ProjectTypes(models.TextChoices):
    FILM        = "Film"
    EPISODIC    = "Episodic" 
      

class ContentTypes(models.TextChoices):
    VFX                     = "VFX"
    CG_ANIMATION            = "3D_ANIMATION"
    TRADITIONAL_ANIMATION   = "2D_ANIMATION"
    CG                      = "CG"
    MIXED                   = "Mixed" 

class ReferenceTypes(models.TextChoices):
    TECHNICAL_DOC     = "Technical Documentation"
    STORYBOARD        = "Storyboard"
    MOODBOARD         = "Moodboard"
    PLATE             = "Plate"
    ANIMATIC          = "Animatic" 
    DOCUMENTATION     = "Documentation"        





# REFERENCE_TYPES = [
#                         ('TECHNICAL_DOC', 'Technical Documentation'),
#                         ('STORYBOARD', 'Storyboard'),
#                         ('MOODBOARD', 'Moodboard'),
#                         ('PLATE', 'Plate'),
#                         ('ANIMATIC', 'Animatic'),
#                         ('DOCUMENTATION', 'Documentation'),
#                     ]

class Project(models.Model):
    """
    The Project Model
    
    This will define high-level project information such as 
    title, description, client details, start and end dates, and status (e.g., in progress, completed, on hold).

    The Project model will include project-lvel meta data and a choice field for project_type(Film or Episodic).
    
    Along with content_type (e.g., VFX, CG, 2D Animation, Mixed).
    """
    
    # PROJECT_TYPES = [   
    #                     ('FILM', 'Film'),
    #                     ('EPISODIC', 'Episodic')
    #                 ]
    
    # CONTENT_TYPES = [
    #                     ('VFX', 'VFX'), 
    #                     ('3D Animation', '3D Animation'), 
    #                     ('2D Animation', '2D Animation'), 
    #                     ('CG', 'CG'), 
    #                     ('Mixed', 'Mixed'),
    #                 ]

    # STATUS_CHOICES = [
    #                     ('NOT_YET_STARTED', 'Not Yet Started'), 
    #                     ('IN_PROGRESS', 'In Progress'), 
    #                     ('COMPLETED', 'Completed'), 
    #                     ('ON_HOLD', 'On Hold'), 
    #                     ('CANCELED', 'Canceled'), 
                    # ]
    # class StatusChoices(models.TextChoices):
    #     NOT_YET_STARTED = "Not Yet Started"
    #     IN_PROGRESS     = "In Progress" 
    #     COMPLETED       = "Completed"
    #     ON_HOLD         = "On Hold"
    #     CANCELLED       = "Cancelled"      

    slug                = models.SlugField(unique=True, blank=True)
    code                = models.CharField(max_length=5, help_text="Project Code")
    name                = models.CharField(max_length=255, help_text="Project Name")
    description         = models.TextField(blank=True, null=True, help_text="Project Description")
    project_type        = models.CharField(max_length=10, choices=ProjectTypes.choices, help_text="Project Type")
    # status = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.NOT_YET_STARTED, help_text="Project Status")
    content_type        = models.CharField(max_length=20, choices=ContentTypes.choices, help_text="Project Content Type")
    client              = models.CharField(max_length=255, blank=True, null=True, help_text="Project Client Type")
    start_date          = models.DateField(help_text="Project Start Date")
    end_date            = models.DateField(blank=True, null=True, help_text="Project End Date")
    # status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED', help_text="Project Status")
    status              = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.NOT_YET_STARTED, help_text="Project Status")
    thumbnail           = models.ImageField(upload_to='project_thumbnails/', blank=True, null=True, help_text="Project Thumbnail")  # New thumbnail field
    thumbnail_filepath  = models.CharField(max_length=255, null=True, blank=True, help_text="Project Thumbnail FilePath")
    kitsu_project_slug  = models.SlugField(null=True,help_text="Kistu Project slug", editable=False)
    created_at          = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at          = models.DateTimeField(auto_now=True, editable=False)

    def generate_thumbnail(image_path, thumbnail_path, size=(300, 200)):
        """Generate a thumbnail of the image at image_path."""
        with Image.open(image_path) as img:
            img.thumbnail(size)
            img.save(thumbnail_path, format='JPEG')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.code}-{uuid.uuid4().hex[:4]}")
        super(Project, self).save(*args, **kwargs)    
        


    def __str__(self):
        return self.code        



class ProjectConfig(models.Model):
    """
    The ProjectConfig model will store technical specifications for each project.
    This configuration will linked to the Project model via a one to one relationship.
    """
    project_id                           = models.OneToOneField(Project, on_delete=models.CASCADE, related_name="config")
    fps                                  = models.IntegerField(default=24, help_text="Project Frame Per Second Value")  # Frames per second
    handle                               = models.IntegerField(default=8, help_text="Project Shot Handle Value")  # Frame handles for lead-in and lead-out
    resolution_width                     = models.IntegerField(default=1920, help_text="Project Resolution Width Value")
    resolution_height                    = models.IntegerField(default=1080, help_text="Project Resolution Height Value")
    color_space                          = models.CharField(max_length=50, default="sRGB", help_text="Project Color Space Value")
    render_resolution                    = models.CharField(max_length=50, default="Full HD", help_text="Project Render Resolution Type")
    aspect_ratio                         = models.DecimalField(max_digits=4, decimal_places=2, default=1.78, help_text="Project Aspect Ratio")  # e.g., 16:9
    # Store complex configuration details as JSON
    additional_settings                  = models.JSONField(blank=True, null=True, help_text="Project Additional Settings")
    supported_dcc_app_file_type_settings = models.JSONField(blank=True, null=True, help_text="Supported DCC APP File Type Settings")

    def __str__(self):
        return f"Config for {self.project_id.name}"        


class Episode(models.Model):
    
    # STATUS_CHOICES = [
    #                     ('NOT_YET_STARTED', 'Not Yet Started'), 
    #                     ('IN_PROGRESS', 'In Progress'), 
    #                     ('COMPLETED', 'Completed'), 
    #                     ('ON_HOLD', 'On Hold'), 
    #                     ('CANCELED', 'Canceled'), 
    #                 ]
    slug               = models.SlugField(unique=True, blank=True)
    project_id         = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="episodes")
    kitsu_episode_slug = models.SlugField(unique=True, blank=True, help_text="Kitsu Episode slug", editable=False)
    episode_number     = models.CharField(max_length=10, help_text="Episode Number")
    title              = models.CharField(max_length=255, help_text="Episode Name")
    description        = models.TextField(blank=True, null=True, help_text="Episode Description")
    start_date         = models.DateField(blank=True, null=True, help_text="Episode Start Date")
    end_date           = models.DateField(blank=True, null=True, help_text="Episode End Date")
    status             = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.NOT_YET_STARTED, help_text="Episode Status")
    # status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED', help_text="Episode Status")
    created_at         = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at         = models.DateTimeField(auto_now=True, editable=False)


    def __str__(self):
        return f"{self.project_id.code} | {self.episode_number}"



class Sequence(models.Model):
    # STATUS_CHOICES = [
    #                     ('NOT_YET_STARTED', 'Not Yet Started'), 
    #                     ('IN_PROGRESS', 'In Progress'), 
    #                     ('COMPLETED', 'Completed'), 
    #                     ('ON_HOLD', 'On Hold'), 
    #                     ('CANCELED', 'Canceled'), 
    #                 ]
    slug                = models.SlugField(unique=True, blank=True)
    project_id          = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='sequences', help_text="Sequence related to the Project")
    episode_id          = models.ForeignKey(Episode, on_delete=models.CASCADE, related_name='sequences', blank=True, null=True, help_text="Sequence related to the Episode")
    kitsu_sequence_slug = models.SlugField(unique=True, blank=True, help_text="Kitsu Sequence slug", editable=False)
    sequence_number     = models.CharField(max_length=10, help_text="Sequence Number")
    title               = models.CharField(max_length=255, help_text="Sequence Name")
    
    description         = models.TextField(blank=True, null=True, help_text="Sequence Description")
    start_date          = models.DateField(blank=True, null=True, help_text="Sequence Start Date")
    end_date            = models.DateField(blank=True, null=True, help_text="Sequence End Date")
    
    # status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED', help_text="Sequence Status")
    status              = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.NOT_YET_STARTED, help_text="Sequence Status")
    created_at          = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at          = models.DateTimeField(auto_now=True, editable=False)

    def __str__(self):
        
        info = f"{self.project_id.code} | Episode: {self.episode_id.episode_number} | Sequence: {self.sequence_number}" if self.episode_id else f"{self.project_id.name} | Sequence: {self.sequence_number}" 
        return info
        # return f"{self.project_id.name} - Episode{self.episode_id.episode_number} - Sequence{self.sequence_number}" 


class Shot(models.Model):
    # STATUS_CHOICES = [
    #                     ('NOT_YET_STARTED', 'Not Yet Started'), 
    #                     ('IN_PROGRESS', 'In Progress'), 
    #                     ('COMPLETED', 'Completed'), 
    #                     ('ON_HOLD', 'On Hold'), 
    #                     ('CANCELED', 'Canceled'), 
    #                 ]
    
    sequence_id     = models.ForeignKey(Sequence, on_delete=models.CASCADE, related_name ='shot', help_text="Shot related to the Sequence")
    kitsu_shot_slug = models.SlugField(unique=True, blank=True, help_text="Kitsu Shot slug", editable=False)
    shot_number     = models.CharField(max_length=50, help_text="Shot Number")
    description     = models.TextField(blank=True, null=True, help_text="Shot Description")
    duration        = models.DecimalField(max_digits=5, decimal_places=2, null=True, help_text ="Shot Duration")
    start_frame     = models.IntegerField(blank=True, null=True,help_text="Shot Start Frame")
    end_frame       = models.IntegerField(blank=True, null=True,help_text="Shot End Frame")
    start_date      = models.DateField(blank=True, null=True,  help_text="Shot Start Date")
    end_date        = models.DateField(blank=True, null=True,  help_text="Shot End Date")
    reel_number     = models.CharField(blank=True, null=True, max_length=50, help_text="Reel Number")
    # status = models.CharField(max_length=20, choices=STATUS_CHOICES,default='NOT_YET_STARTED', help_text="Shot Status")
    status          = models.CharField(max_length=20, choices=StatusChoices.choices, default=StatusChoices.NOT_YET_STARTED, help_text="Shot Status")
    # assigned_team = models.ManyToManyField(Employee, related_name='assigned_shots', blank=True)
    # assigned_team = models.ManyToManyField(Artist, related_name='assigned_shots', blank=True, help_text="Shot assigned to artists")
    assign_artist   = models.ForeignKey('userauth.Artist', null=True, blank=True, on_delete=models.SET_NULL, related_name="shot")
    slug            = models.SlugField(unique=True, blank=True)
    created_at      = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at      = models.DateTimeField(auto_now=True, editable=False)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.sequence_id.project_id.code}-{self.sequence_id.sequence_number}-{self.shot_number}-{uuid.uuid4().hex[:4]}")
        super(Shot, self).save(*args, **kwargs)
    
    
    def __str__(self):
        info = f"{self.sequence_id.project_id.code} | Episode: {self.sequence_id.episode_id.episode_number} | Sequence: {self.sequence_id.sequence_number} | Shot: {self.shot_number}" if self.sequence_id.episode_id else f"{self.sequence_id.project_id.code} | Sequence: {self.sequence_id.sequence_number} | Shot: {self.shot_number}" 
        return info
    



# class ReferenceFile(models.Model):
#     REFERENCE_TYPES = [
#                             ('ANIMATIC', 'Animatic'),
#                             ('PLATE', 'Plate'),
#                             ('STORYBOARD', 'Storyboard'),
#                             ('MOODBOARD', 'Moodboard'),
#                             ('BENCHMARK', 'Benchmark'),
#                             ('CONCEPT_ART', 'Concept Art'),
#                             ('DOCUMENTATION', 'Documentation')
#                     ]

#     project_id      = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="reference_files", help_text="Reference File associated with the Project")
#     reference_type  = models.CharField(max_length=50, choices=REFERENCE_TYPES, help_text="Reference Type")
#     description     = models.TextField(blank=True, null=True, help_text="Reference File Description")
    
#     # For Image Sequence / Plate Management
#     is_sequence = models.BooleanField(default=False, help_text="Mark if it's a sequence (like plates)")  # Mark if it's a sequence (like plates)
#     file_path = models.CharField(max_length=255, blank=True, null=True, help_text="Path to sequence folder")  # Path to sequence folder
#     file_pattern = models.CharField(max_length=100, blank=True, null=True, help_text="plate_###.exr")  # e.g., "plate_###.exr"
#     start_frame = models.PositiveIntegerField(blank=True, null=True, help_text="Start Frame")
#     end_frame = models.PositiveIntegerField(blank=True, null=True, help_text="End Frame")
    
#     # Additional Metadata
#     version = models.PositiveIntegerField(default=1, help_text="Reference File Version")
#     uploaded_at = models.DateTimeField(auto_now_add=True, help_text="Reference Uploaded DateTime")
#     # uploaded_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_files")
#     uploaded_by = models.ForeignKey(Tech, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_files", help_text="Reference File Uploaded By")
#     created_at = models.DateTimeField(auto_now_add=True, editable=False)
#     updated_at = models.DateTimeField(auto_now=True, editable=False)

#     def __str__(self):
#         # return ""
#         # pass
#         return f"{self.project_id.code} | {os.path.basename(self.file_path)} | Type: {self.reference_type} | Version: v{self.version} | Uploaded By: {self.uploaded_by.employee.employee_name}" 


# class ReferenceFile(models.Model):
#     REFERENCE_TYPES = [
#         ('ANIMATIC', 'Animatic'),
#         ('PLATE', 'Plate'),
#         ('STORYBOARD', 'Storyboard'),
#         ('MOODBOARD', 'Moodboard'),
#         ('BENCHMARK', 'Benchmark'),
#         ('CONCEPT_ART', 'Concept Art'),
#         ('DOCUMENTATION', 'Documentation'),
#     ]

    
#     reference_type       = models.CharField(max_length=50, choices=REFERENCE_TYPES, help_text="Reference Type")
#     description          = models.TextField(blank=True, null=True, help_text="Reference File Description")

#     # Sequence Management
#     is_sequence          = models.BooleanField(default=False, help_text="Mark if it's a sequence (like plates)")
#     file_path            = models.CharField(max_length=255, blank=True, null=True, help_text="Path to sequence or file folder")
#     file_pattern         = models.CharField(max_length=100, blank=True, null=True, help_text="File pattern, e.g., plate_###.exr")
#     start_frame          = models.PositiveIntegerField(blank=True, null=True, help_text="Start Frame")
#     end_frame             = models.PositiveIntegerField(blank=True, null=True, help_text="End Frame")

#     # Hierarachical relationships
#     project_id = models.ForeignKey('Project', on_delete=models.CASCADE, 
#                                     related_name="reference_files",
#                                     help_text="Reference File associated with the Project"
#                                    )
    # project = models.ForeignKey(Project, on_delete=models.CASCADE, null=True, blank=True, related_name="reference_files")
   
    # Metadata
    # version = models.PositiveIntegerField(default=1, help_text="Reference File Version")
    # uploaded_at = models.DateTimeField(auto_now_add=True, help_text="Reference Uploaded DateTime")
    # uploaded_by = models.ForeignKey('userauth.Tech', 
    #                                  on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_files",
    #                                  help_text="Reference File Uploaded By"
    #                                 )
    # created_at = models.DateTimeField(auto_now_add=True, editable=False)
    # updated_at = models.DateTimeField(auto_now=True, editable=False)

    # def generate_file_path(self, context):
    #     """
    #     Generate the file or sequence path dynamically based on placeholders.
    #     Example Context: {'project_code': 'PGB', 'shot_number': 'sc0010_sh0010'}
    #     """
    #     if self.is_sequence and self.file_pattern:
    #         return os.path.join(self.file_path, self.file_pattern)
    #     else:
    #         return self.file_path

    # def version_up(self):
    #     """
    #     Version up the reference file. Creates a new ReferenceFile object with incremented version.
    #     """
    #     self.version += 1
    #     self.save()

    #     # Optionally create a new ReferenceFile if you want a distinct object for each version
    #     return ReferenceFile.objects.create(
    #                                             project_id=self.project_id,
    #                                             reference_type=self.reference_type,
    #                                             file_path=self.file_path,
    #                                             file_pattern=self.file_pattern,
    #                                             start_frame=self.start_frame,
    #                                             end_frame=self.end_frame,
    #                                             version=self.version,
    #                                             uploaded_by=self.uploaded_by,
    #                                             is_sequence=self.is_sequence,
    #                                             description=self.description,
    #                                         )

    # def __str__(self):
    #     return f"{self.project_id.code} | {os.path.basename(self.file_path)} | Type: {self.reference_type} | Version: v{self.version}"        





class ReferenceFile(models.Model):
    # REFERENCE_TYPES = [
    #                     ('TECHNICAL_DOC', 'Technical Documentation'),
    #                     ('STORYBOARD', 'Storyboard'),
    #                     ('MOODBOARD', 'Moodboard'),
    #                     ('PLATE', 'Plate'),
    #                     ('ANIMATIC', 'Animatic'),
    #                     ('DOCUMENTATION', 'Documentation'),
    #                 ]

    project = models.ForeignKey('Project', on_delete=models.CASCADE, 
                                related_name="reference_files",
                                help_text="Reference file belongs to a project"
                                )
    
    reference_type = models.CharField(max_length=30, choices=ReferenceTypes.choices, default=ReferenceTypes.DOCUMENTATION, help_text="Reference Type")
    description    = models.TextField(blank=True, null=True, help_text="Description of the reference file")
    # file_path = models.CharField(max_length=255, help_text="Path to the file or sequence")

    #     # Sequence Management
    is_sequence          = models.BooleanField(default=False, help_text="Mark if it's a sequence (like plates)")
    file_path            = models.CharField(max_length=255, blank=True, null=True, help_text="Path to sequence or file folder")
    file_pattern         = models.CharField(max_length=100, blank=True, null=True, help_text="File pattern, e.g., plate_###.exr")
    start_frame          = models.PositiveIntegerField(blank=True, null=True, help_text="Start Frame")
    end_frame            = models.PositiveIntegerField(blank=True, null=True, help_text="End Frame")


    # Generic foreign key to support multiple assignment levels
    content_type        = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id           = models.SlugField()
    assigned_level      = GenericForeignKey('content_type', 'object_id')

    version             = models.PositiveIntegerField(default=1)
    created_at          = models.DateTimeField(auto_now_add=True)
    updated_at          = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.file_path:
            return f"Reference: {os.path.basename(self.file_path)} |{self.reference_type} | Assigned to: {self.assigned_level} | Version: {self.version}"


