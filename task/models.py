from django.db import models
from django.utils.text import slugify
import uuid
import os
from userauth.models import Artist, Department
from project.models import ReferenceFile, Shot
from DCCApp.models import DCCApp



# # Create your models here.
# class TaskType(models.Model):
#     name = models.CharField(max_length=100, unique=True, help_text='# e.g., Modelling, Texturing, Animation')  
#     description = models.TextField(blank=True, null=True, help_text="Task Type description")
#     # dcc_apps = models.ManyToManyField('DCCApp', related_name="dcc_apps_supported_by_the_task")  # Many-to-Many relationship with DCCApp
#     dcc_apps = models.ManyToManyField(DCCApp, blank=True, related_name="dcc_apps_supported_by_the_task", verbose_name="DccApps associated with the Task")  # Many-to-Many relationship with DCCApp
#     default_output_format = models.CharField(max_length=10, blank=True, null=True, verbose_name="Default Output Format", help_text="e.g., FBX, EXR")  # e.g., FBX, EXR

#     def __str__(self):
#         return self.name


# class Task(models.Model):
#     TASK_STATUS_CHOICES = [
#                                 ('not_yet_started', 'Not Yet Started'),
#                                 ('in_progress', 'In Progress'),      # The file is currently being worked on
#                                 ('completed', 'Completed'),          # The file is finished being worked on
#                                 ('archived', 'Archived'),            # The file is archived and no longer actively worked on 
#                                 ('under_review', 'Under Review'),    # The file is being reviewed, probably by a reviewer
#                                 ('ready_for_work', 'Ready for Work'),# The file is ready for further work after dependencies have been completed
#                                 ('on_hold', 'On Hold'),              # The file is temporarily paused or on hold for some reason
#                                 ('published', 'Published'),          # The file is published and available for production
#                             ]
#     # shot = models.ForeignKey('Shot', on_delete=models.CASCADE, related_name="tasks")
#     shot_id = models.ForeignKey(Shot, on_delete=models.CASCADE, related_name="shot_define_for_the_task", verbose_name="Task define for the Shot")
#     task_type_id = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name="tasktype_defined_for_the_task", verbose_name="TaskType Assigned to the Shot")
#     name = models.CharField(max_length=100, help_text="Custom name for each task instance")  # Custom name for each task instance
#     # assigned_to = models.ForeignKey('Employee', on_delete=models.SET_NULL, null=True, blank=True)
#     assigned_to = models.ForeignKey(Artist, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Task Assigned to The Artist")
#     status = models.CharField(max_length=20, choices=TASK_STATUS_CHOICES, default="not_yet_started", verbose_name="Task status")
#     start_date = models.DateField(blank=True, null=True, verbose_name="Task Start date")
#     end_date = models.DateField(blank=True, null=True, verbose_name="Task End date")
#     dependencies = models.ManyToManyField('self', symmetrical=False, blank=True, verbose_name="Tasks to completed to initiate this Task")
#     reference_files = models.ManyToManyField(ReferenceFile, related_name="tasks", blank=True, verbose_name="Reference Files associated to this Task")

#     # Override default properties from TaskType if needed
#     assigned_software = models.ManyToManyField('DCCApp.DCCApp', related_name="tasks", blank=True, verbose_name="DCCApps Assigned for the task")  # Specific software for this task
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




class TaskType(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="E.g., Create Model, Rig Setup")  # E.g., Create Model, Rig Setup
    short_name = models.CharField(max_length=5, null=True, blank=True)
    department_id = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="task_types", help_text="Department Assigned", verbose_name="Department")
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)

    def __str__(self):
        return f"{self.description} | {self.name} ({self.department_id.name})"



# class Task(models.Model):
#     STATUS_CHOICES = [
#         ('not_started', 'Not Started'),
#         ('in_progress', 'In Progress'),
#         ('completed', 'Completed'),
#         ('on_hold', 'On Hold'),
#     ]

#     name = models.CharField(max_length=100)  # E.g., Character Modeling for Shot 001
#     # shot_name = models.CharField(max_length=5, null=True, blank=True)
#     task_type_id    = models.ForeignKey(TaskType, on_delete=models.CASCADE, related_name="tasks",verbose_name="Task Type")
#     kitsu_task_slug = models.SlugField(unique=True, blank=True, help_text="Kistu Task slug")
#     assigned_to = models.ForeignKey('userauth.Artist', on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks", verbose_name="Artists Assigned")
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started', verbose_name="Task Status")
#     shot = models.ForeignKey('project.Shot', on_delete=models.CASCADE, related_name="tasks", blank=True, null=True, verbose_name="Shot Assigned")
#     start_date = models.DateField(blank=True, null=True)
#     end_date = models.DateField(blank=True, null=True)
#     dependencies = models.ManyToManyField('self', symmetrical=False, blank=True)

#     def __str__(self):
#         return f"Task : {self.name} ({self.task_type_id.name}) assigned to {self.assigned_to.employee.employee_name} "

class Task(models.Model):
    
    # STATUS_CHOICES = [
    #                         ('not_started', 'Not Started'),
    #                         ('in_progress', 'In Progress'),
    #                         ('completed', 'Completed'),
    #                         ('on_hold', 'On Hold'),
    #                 ]

    name                        = models.CharField(max_length=100)  # E.g., Character Modeling for Shot 001
    task_type_id                = models.ForeignKey('task.TaskType', on_delete=models.CASCADE, related_name="tasks", verbose_name="Task Type")
    preferred_format            = models.CharField(max_length=50, null=True, blank=True, help_text="Preferred file format for this task")
    
    kitsu_task_slug             = models.SlugField(unique=True, blank=True, help_text="Kitsu Task slug", editable=False)
    slug                        = models.SlugField(unique=True, blank=True, editable=False)
    
    assigned_to                 = models.ForeignKey('userauth.Artist',on_delete=models.CASCADE, related_name="tasks",blank=True, verbose_name="Artists Assigned")
    # status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started', verbose_name="Task Status")
    status                      = models.JSONField(null=True, blank=True, verbose_name="Kitsu Task Status")
    shot                        = models.ForeignKey('project.Shot', on_delete=models.CASCADE, related_name="tasks", blank=True, null=True, verbose_name="Shot Assigned")
    reference_files             = models.ManyToManyField(ReferenceFile, related_name="tasks", blank=True, verbose_name="Reference Files associated to this Task")
    start_date                  = models.DateField(blank=True, null=True)
    end_date                    = models.DateField(blank=True, null=True)
    created_at                  = models.DateTimeField(null=True)
    updated_at                  = models.DateTimeField(null=True)
    
    input_directory             = models.CharField(max_length=255, null=True, blank=True, help_text="Task Input Directory where the LOCAL WORK files will be stored")
    ftp_input_directory         = models.CharField(max_length=255, null=True, blank=True, help_text="Task FTP Input Directory where the SERVER WORK files will be stored")

    work_directory              = models.CharField(max_length=255, null=True, blank=True, help_text="Task Work Directory where the LOCAL WORK files will be stored")
    ftp_work_directory          = models.CharField(max_length=255, null=True, blank=True, help_text="Task FTP Work Directory where the SERVER WORK files will be stored")
    server_work_directory       = models.CharField(max_length=255, null=True, blank=True, help_text="Task Server Work Directory where the SERVER WORK files will be stored")

    feedback_directory          = models.CharField(max_length=255, null=True, blank=True, help_text="Task Feedback Directory where the LOCAL WORK files will be stored")
    ftp_feedback_directory      = models.CharField(max_length=255, null=True, blank=True, help_text="Task FTP Feedback Directory where the SERVER WORK files will be stored")
    
    preview_directory           = models.CharField(max_length=255, null=True, blank=True, help_text="Task Preview Directory where the  PREVIEW OF WORK files will be stored")
    server_preview_directory    = models.CharField(max_length=255, null=True, blank=True, help_text="Task SERVER Preview Directory where the  PREVIEW OF WORK files will be stored")
    ftp_preview_directory       = models.CharField(max_length=255, null=True, blank=True, help_text="Task FTP Preview Directory where the PREVIEW OF WORK files will be stored")

    local_output_directory      = models.CharField(max_length=255, null=True, blank=True, help_text="Task Local Output Directory where the APPROVED WORK files will be stored")
    ftp_output_directory        = models.CharField(max_length=255, null=True, blank=True, help_text="Task FTP Output Directory where the APPROVED WORK files will be stored")

    
    dependencies    = models.ManyToManyField('self', symmetrical=False, blank=True, verbose_name="Task Dependencies")

    def __str__(self):
        # artists = ", ".join([artist.employee.employee_name for artist in self.assigned_to.all()])
        artist = self.assigned_to.employee.employee_name
        return f"Task: {self.name} ({self.task_type_id.name}), Assigned to: {artist if artist else 'Unassigned'}"
        
    
    # def save(self, *args, **kwargs):
    #     print("line 133 inside the Task Save")
    #     if not self.slug:
    #         print("Generating Task Slug")
    #         self.slug = slugify(f"{self.name}-{uuid.uuid4().hex[:4]}")
    #     super(Task, self).save(*args, **kwargs)


    def save(self, *args, **kwargs):
        # Validate file format
        if not self.slug:
            print("Generating Task Slug")
            self.slug = slugify(f"{self.name}-{uuid.uuid4().hex[:4]}")
        task_type_formats = []


        # for res in self.task_type_id.file_templates.all():
        #     for fmt in res.folder_structure[self.task_type_id.name]["01_work"]["file_format_resolution"]:
        #         for key, item in fmt.items():
        #             task_type_formats.append(key)


        task_template = self.task_type_id.file_templates.first()
        for fmt in task_template.folder_structure[self.task_type_id.name]["01_work"]["file_format_resolution"]:
            for key, item in fmt.items():
                task_type_formats.append(key)            
                # task_type_formats.append(fmt.keys())
        # print(task_type_formats)        
        # task_type_formats = list(fmt.keys() 
        #                          for res in self.task_type_id.file_templates.all()
        #                          for fmt in res.folder_structure[self.task_type_id.name]["01_work"]["file_format_resolution"]
        #                         ) 
        print(task_type_formats)                                   
        if self.preferred_format and self.preferred_format not in task_type_formats:
            # raise ValueError(f"Artist: {self.assigned_to.employee_name } having {self.preferred_format} File type App is not supported for this task.")
            raise ValueError(f"The '{self.preferred_format}' File Type, used by the Artist: {self.assigned_to.employee.employee_name } is not supported for this {self.task_type_id.short_name} Task")
        
        super().save(*args, **kwargs)        
       






# class FileRecord(models.Model):

#     # class Meta:
#     #     abstract = False

#     STATUS_CHOICES =    [
#                             ('in_progress', 'Work In Progress'),
#                             ('approved', 'Approved'),
#                             ('WFA', 'Waiting For Approval'),
#                             ('published', 'Published'),
#                             ('archived', 'Archived'),              
#                         ]

#     slug = models.SlugField(unique=True, blank=True, editable=False)
#     task_id = models.ForeignKey('Task', null=True, on_delete=models.CASCADE, related_name="file_records")
#     base_file_path = models.CharField(max_length=255, null=True, blank=True, help_text="Original file path on the server.")
#     file_path = models.CharField(max_length=255, null=True, blank=True, help_text="Updated file path on the server after check-in.")
#     local_path = models.CharField(max_length=255, null=True, blank=True, help_text="Artist's local file path.")
#     version = models.PositiveIntegerField(default=1, help_text="Version of the file created by this artist.")
#     file_template = models.ForeignKey('DCCApp.FileTemplate', on_delete=models.CASCADE, related_name="file_records", verbose_name="File Template Assigned")
#     submission_time = models.DateTimeField(blank=True, null=True, help_text="Time of check-in.")
#     published_time = models.DateTimeField(blank=True, null=True, help_text="Time of publishing.")
#     status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='in_progress', help_text="Status of the file.")
#     is_locked = models.BooleanField(default=False, help_text="Indicates if the file is locked for modifications.")
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def lock(self):
#         """Lock the file to prevent modifications."""
#         self.is_locked = True
#         self.save()

#     def unlock(self):
#         """Unlock the file to allow modifications."""
#         self.is_locked = False
#         self.save()

#     def increment_version(self):
#         """Increment the version number."""
#         if self.is_locked:
#             raise ValueError("Cannot increment version: File is locked.")
#         self.version += 1
#         self.save()

#     def publish(self):
#         """Publish the file after approval."""
#         if self.status != "approved":
#             raise ValueError("Only approved files can be published.")
#         self.status = "published"
#         self.is_locked = True  # Lock the file upon publishing
#         self.published_time = timezone.now()
#         self.save()

        

#     def save(self, *args, **kwargs):
#         if not self.slug:
#             self.slug = slugify(f"{self.task_id.name}_{uuid.uuid4().hex[:4]}")
#         if not self.file_path:
#             context = {
#                         # 'project_code':         self.task_id.task_type_id.department_id.name,
#                         'project_code':         self.task_id.shot.sequence_id.project_id.code,
#                         'task_name':            self.task_id.name,
#                         'scene_name':           self.task_id.shot.sequence_id.sequence_number,
#                         'task_type_short_name': self.task_id.task_type_id.short_name, 
#                         'shot_name':            self.task_id.shot.shot_number if self.task_id.shot else '',
#                         'version':              f"v{self.version:03}",
#                      }
#             print("data for the path------------")
#             print(context)         
#             self.base_file_path = self.file_template.generate_path(context)
#         super(FileRecord, self).save(*args, **kwargs)

#     def __str__(self):
#         return f"FileRecord: {os.path.basename(self.base_file_path)} (v{self.version}) created | Task: {self.task_id.name} "




# class FileRecord(models.Model):
#     STATUS_CHOICES = [
#                         ('in_progress', 'Work In Progress'),
#                         ('under_review', 'Under Review'),
#                         ('approved', 'Approved'),
#                         ('WFA', 'Waiting For Approval'),
#                         ('published', 'Published'),
#                         ('archived', 'Archived'),
#                     ]

#     slug            = models.SlugField(unique=True, blank=True, editable=False)
#     task_id         = models.ForeignKey('Task', null=True, on_delete=models.CASCADE, related_name="file_records")
    
#     file_template   = models.ForeignKey( 'DCCApp.FileTemplate', 
#                                          on_delete=models.CASCADE, 
#                                          related_name="file_records", 
#                                          verbose_name="File Template Assigned"
#                                        )
    
#     is_sequence          = models.BooleanField(default=False, help_text="Indicates if this is a sequence of Files (e.g,EXR)")
#     sequence_start_frame = models.IntegerField(null=True, blank=True, help_text="Start frame of the Sequence.")
#     sequence_end_frame   = models.IntegerField(null=True, blank=True, help_text="End frame of the Sequence.")
#     frame_padding        = models.PositiveIntegerField(default=4, help_text="Number of digits in frame numbers, e.g. 4 for 0001.")

#     file_path            = models.CharField(max_length=255, null=True, blank=True, help_text="Updated file path on the server.")
#     local_path           = models.CharField(max_length=255, null= True, blank=True, help_text="Artist's local file path.")
#     version              = models.PositiveIntegerField(default=1, verbose_name="File Version")
#     parent_record        = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name="child_records", help_text="The base or parent file record used as input for this file.")
#     status               = models.CharField(max_length=50, choices=STATUS_CHOICES, default='in_progress', help_text="Status of the file.")
    
    
#     is_locked            = models.BooleanField(default=False, help_text="Indicates if the file is locked for modifications.")
#     is_checked_out       = models.BooleanField(default=False, help_text="Indicates if the file is currently checked out.")
#     checked_out_by       = models.ForeignKey( 'userauth.Artist', 
#                                                 null=True, blank=True, 
#                                                 on_delete=models.SET_NULL, 
#                                                 related_name="checked_out_files")
    
#     check_out_time      = models.DateTimeField(blank=True, null=True, help_text="Timestamp of when the file was checked out.")
#     check_in_time       = models.DateTimeField(blank=True, null=True, help_text="Timestamp of the most recent check-in.")
#     created_at          = models.DateTimeField(auto_now_add=True)
#     updated_at          = models.DateTimeField(auto_now=True)

   
#     def version_up(self):
#         """
#         Create a new version of this file record.
#         """
#         # self.is_latest = False  # Mark current record as not latest
#         self.save()
#         self.is_checked_out = False
#         self.is_locked      = True
#         self.save()

#         # Create a new record for the next version
#         new_record = FileRecord.objects.create(  task_id=self.task,
#                                                  file_template=self.file_template,
#                                                  parent_record=self,
#                                                  version=self.version + 1,
#                                                  status='in_progress',
#                                                )
#         return new_record

#     def lock(self):
#         """Lock the file to prevent modifications."""
#         self.is_locked = True
#         self.save()

#     def unlock(self):
#         """Unlock the file to allow modifications."""
#         self.is_locked = False
#         self.save()

#     def publish(self):
#         """Publish the file after approval."""
#         if self.status != "approved":
#             raise ValueError("Only approved files can be published.")
#         self.status = "published"
#         self.is_locked = True  # Lock the file upon publishing
#         self.published_time = timezone.now()
#         self.save()    

#     def save(self, *args, **kwargs):
#         if not self.slug:
#             self.slug = slugify(f"{self.task_id.name}_{uuid.uuid4().hex[:4]}")
#         if not self.file_path:
#             context = {
#                         # 'project_code':         self.task_id.task_type_id.department_id.name,
#                         'project_code':         self.task_id.shot.sequence_id.project_id.code,
#                         'task_name':            self.task_id.name,
#                         'scene_name':           self.task_id.shot.sequence_id.sequence_number,
#                         'task_type_short_name': self.task_id.task_type_id.short_name, 
#                         'shot_name':            self.task_id.shot.shot_number if self.task_id.shot else '',
#                         'version':              f"v{self.version:03}",
#                      }
#             print("data for the path------------")
#             print(context)         
#             self.file_path = self.file_template.generate_path(context)
#         super(FileRecord, self).save(*args, **kwargs)

    
#     def check_out(self, artist):
#         """
#         Check out the file for editing by an artist.
#         """
#         if self.is_locked:
#             raise ValueError("File is locked and cannot be checked out.")
        
#         if self.is_checked_out:
#             raise ValueError(f"File is already checked out by {self.checked_out_by.employee.employee_name}.")
        
#         self.is_checked_out = True
#         self.checked_out_by = artist
#         self.check_out_time = timezone.now()
#         self.save()

    
#     def check_in(self, status=None):
#         """
#         Check in the file and optionally update its status.
#         """
#         if not self.is_checked_out:
#             raise ValueError("File is not checked out.")
        
#         self.is_checked_out = False
#         self.checked_out_by = None
#         self.check_in_time = timezone.now()
#         if status:
#             self.status = status
#         self.save()         

#     # def save(self, *args, **kwargs):
#     #     if not self.slug:
#     #         self.slug = slugify(f"{self.task.name}_{uuid.uuid4().hex[:4]}")
#     #     if not self.file_path:
#     #         self.file_path = self.generate_file_path()
#     #     super(FileRecord, self).save(*args, **kwargs)

#     # def __str__(self):
#     #     if self.file_path:
#     #         return f"{os.path.basename(self.file_path)} (v{self.version}) - {self.status}"
#     #     return self.slug    

#     def __str__(self):
#         if self.file_path:
#             return f"FileRecord: {os.path.basename(self.file_path)} created | Task: {self.task_id.name} "
#         return self.slug     

# class FileRecord(models.Model):

#     TASK_STATUS_CHOICES = [
#                                 ('in_progress', 'In Progress'),      # The file is currently being worked on
#                                 ('completed', 'Completed'),          # The file is finished being worked on
#                                 ('archived', 'Archived'),            # The file is archived and no longer actively worked on 
#                                 ('under_review', 'Under Review'),    # The file is being reviewed, probably by a reviewer
#                                 ('ready_for_work', 'Ready for Work'),# The file is ready for further work after dependencies have been completed
#                                 ('on_hold', 'On Hold'),              # The file is temporarily paused or on hold for some reason
#                                 ('published', 'Published'),          # The file is published and available for production
#                             ]

#     # task_id = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="file_records", verbose_name="File Record related to the Task")
#     file_template_id = models.ForeignKey('DCCApp.FileTemplate', on_delete=models.CASCADE, related_name="file_records", verbose_name="File Template Assigned")
#     file_path = models.CharField(max_length=255)
#     # created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
#     created_by = models.ForeignKey(Artist, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_files")
#     version = models.PositiveIntegerField(default=1, verbose_name="Version")
#     status = models.CharField(max_length=50, choices=TASK_STATUS_CHOICES, default="in_progress")
#     # checked_out_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="checked_out_files")
#     checked_out_by = models.ForeignKey(Artist, on_delete=models.SET_NULL, null=True, blank=True, related_name="checked_out_files")
#     # is_draft = models.BooleanField(default=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     dependencies = models.ManyToManyField('self', symmetrical=False, related_name="dependent_files", blank=True, verbose_name="Files required to initiate the File")
#     access_level = models.CharField(max_length=50, choices=[
#                                                                 ('view', 'View Only'),
#                                                                 ('edit', 'Editable'),
#                                                                 ('review', 'Review Only'),
#                                                             ], default='edit')
#     is_archived = models.BooleanField(default=False)

#     def __str__(self):
#         return f"{self.file_template} - {self.file_path}"

#     def can_access(self, user):
#         """Check if a user has permission to access the file."""
#         if user.user_type.type_name == 'Artist' and self.access_level in ['edit', 'view']:
#             return True
#         elif user.user_type.type_name == 'Reviewer' and self.access_level in ['review', 'view']:
#             return True
#         return False

#     def check_out(self, artist):
#         """Check out the file for editing by an artist."""
#         if self.checked_out_by:
#             raise ValueError("File is already checked out.")
#         self.checked_out_by = artist
#         self.save()

#     def check_in(self, new_status):
#         """Check in the file with a new status, increment version if needed."""
#         if not self.checked_out_by:
#             raise ValueError("File is not checked out.")
#         self.status = new_status
#         self.checked_out_by = None
#         self.version += 1 if self.is_draft else 0
#         self.is_draft = False
#         self.save()

#     def update_status_and_notify_dependencies(self, new_status):
#         """Update status and notify dependent files."""
#         self.status = new_status
#         self.save()
        
#         if new_status == "completed":
#             for dependent_file in self.dependent_files.all():
#                 if all(dep.status == "completed" for dep in dependent_file.dependencies.all()):
#                     dependent_file.update_status("ready_for_work")

#     def archive(self):
#         """Archive the file."""
#         self.is_archived = True
#         self.save()

#     def restore(self):
#         """Restore the file from archived status."""
#         self.is_archived = False
#         self.save()

#     def increment_version(self):
#         """Increment the version number of the file."""
#         self.version += 1
#         self.save()

#     def publish(self):
#         """Publish the file, making it available for production."""
#         if self.status != "completed":
#             raise ValueError("Only completed files can be published.")
        
#         self.status = "published"
#         self.is_draft = False
#         self.increment_version()  # Optionally increment version when publishing
#         self.save()
        
#         # Notify dependent files if any
#         for dependent_file in self.dependent_files.all():
#             if all(dep.status == "published" for dep in dependent_file.dependencies.all()):
#                 dependent_file.update_status("ready_for_work")



#     def save(self, *args, **kwargs):
#         if not self.file_path:
#             context={
#                         "project": self.file_template_id.project_id.code,
#                         "departmant": self.file_template_id.department_id.name,
#                         "task": self.

#             }
#         pass