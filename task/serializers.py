from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from django.contrib.auth.password_validation import validate_password


from rest_framework import serializers
from project.models import ReferenceFile
from DCCApp.models import DCCApp
from project.serializers import ShotSerializer, ReferenceFileSerializer
from userauth.serializers import ArtistInfoSerializer
from .models import TaskType, Task
from filemanager.models import FileRecord, FileTemplate
from itertools import chain
from pprint import pprint
from userauth.kitsu_service import login_kitsu, logout_kitsu, get_kistu_task_info
from gazu.exception import RouteNotFoundException

import os
from pathlib import Path
from datetime import datetime

# class TaskTypeSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = TaskType
#         fields = ['id', 'name', 'description']







class FileRecordSerializer(serializers.ModelSerializer):

    # file_types = {".blend": "Blender / .blend", ".nk": "Nuke/ .nk", ".psd": "AdobePhotoshop / .psd", ".moho": "Moho / .moho",  ".tvpp": "TVPaint / .tvpp"}
    # task_folder = {"BGL": "01_BGL", "PEN": "02_PEN"}

    date                         = serializers.SerializerMethodField()
    version                      = serializers.SerializerMethodField()
    work_detail                  = serializers.SerializerMethodField()
    preview_detail               = serializers.SerializerMethodField()
    # supported_preview_file_types = serializers.SerializerMethodField()


    def get_date(self, obj):
        return obj.updated_at.date()

    def get_version(self, obj):
        return f"V{obj.version:03d}"

    def get_work_detail(self, obj):

        data = {}
        file_types                    =  obj.task_id.shot.sequence_id.project_id.config.supported_dcc_app_file_type_settings
        file_path                     =  Path(obj.file_path).as_posix() if obj.file_path else Path(obj.local_path).as_posix()
        file_name                     =  os.path.basename(file_path) 
        _, extension                  =  os.path.splitext(file_name)
        data["file_name"]             =  file_name
        data["file_type"]             =  file_types[extension]
        
        last_saved_time               =  obj.updated_at

        data["last_saved"]            =  last_saved_time.strftime("%d-%m-%Y %I:%M %p")
        data["locked_status"]         =  "Locked" if obj.is_locked else "Unlocked"
        data["work_file"]             =  obj.local_path
        data["app_executable_path"]   =  self.get_executable_path(obj.task_id)
        # data["preview_path"], data["local_preview_path"]    =  self.get_preview_path(obj)
        data["ftp_path"]              =  obj.ftp_path
        data["preview_formats"]       =  self.get_preview_formats(obj)
        
        return data

    # def get_preview_detail(self, file_record):
    #     if not file_record.preview_path:
    #         task                   = file_record.task_id
    #         file_template          = file_record.file_template
    #         folder_structure       = file_record.file_template.folder_structure[file_record.task_id.task_type_id.short_name]["02_preview"]
    #         file_format_resolution = folder_structure["file_format_resolution"]
            
    #         context =   {
    #                         "project"   : task.shot.sequence_id.project_id.code,
    #                         "sequence"  : task.shot.sequence_id.sequence_number,
    #                         "shot"      : task.shot.shot_number,
    #                         "task"      : task.task_type_id.short_name
    #                     }
            
    #         context["task_folder"] = self.task_folder[context["task"]]

    #         preview_path       = file_template.generate_path(context, "02_preview", "windows", drive_type="server", task_type=context["task"], return_folder_only=True)
    #         local_preview_path = file_template.generate_path(context, "02_preview", "windows", drive_type="local",  task_type=context["task"],  return_folder_only=True)
    #         print(preview_path)
    #         context["extension"] = "jpg"
    #         preview_gen_path       = file_template.generate_path(context, "02_preview", "windows", drive_type="server", task_type=context["task"], return_folder_only=False)
    #         local_preview_gen_path = file_template.generate_path(context, "02_preview", "windows", drive_type="local", task_type=context["task"],  return_folder_only=False)
    #         data = {}
    #         data["preview"] = 
    #         return preview_gen_path, local_preview_gen_path 


    def get_executable_path(self, task_obj):
        # app = DCCApp.objects.filter(working_format=working_format).first()
        working_format, artist_assigned = task_obj.preferred_format, task_obj.assigned_to
        
        app = artist_assigned.dccapps.filter(working_format=working_format, task_types=task_obj.task_type_id)

        if app.exists():

            app = app.first()
            return app.executable_path
        
        elif not app.exists():
            
            app = DCCApp.objects.filter(working_format=working_format, task_types=task_obj.task_type_id).first()

            return app.executable_path     
        else:
            return "App Not Found/ Installation not exists"    

    def get_preview_detail(self, file_record):
        if not file_record.preview_path:
            task                   = file_record.task_id
            file_template          = file_record.file_template
            folder_structure       = file_record.file_template.folder_structure[file_record.task_id.task_type_id.short_name]["02_preview"]
            file_format_resolution = folder_structure["file_format_resolution"]
            
            context                =   {
                                            "project"   : task.shot.sequence_id.project_id.code,
                                            "sequence"  : task.shot.sequence_id.sequence_number,
                                            "shot"      : task.shot.shot_number,
                                            "task"      : task.task_type_id.short_name
                                        }
            
            # context["task_folder"] = self.task_folder[context["task"]]

            # context["task_folder"] = file_template.[context["task"]]
            context["task_folder"] = file_template.task_folder_mapping[context["task"]]

            # preview_path           = file_template.generate_path(context, "02_preview", "windows", drive_type="server", task_type=context["task"], return_folder_only=True)
            # local_preview_path     = file_template.generate_path(context, "02_preview", "windows", drive_type="local",  task_type=context["task"],  return_folder_only=True)
            # print(preview_path)
            context["extension"]   = "jpg"
            preview_gen_path       = file_template.generate_path(context, "02_preview", "windows", drive_type="server", task_type=context["task"],  return_folder_only=False)
            local_preview_gen_path = file_template.generate_path(context, "02_preview", "windows", drive_type="local",  task_type=context["task"],  return_folder_only=False)
            ftp_preview_gen_path   = file_template.generate_path(context, "02_preview", "windows", drive_type="ftp",    task_type=context["task"],  return_folder_only=False)
            
            data = {}
            # data["preview_path"]       = preview_gen_path
            data["local_preview_path"] = local_preview_gen_path
            data["ftp_preview_path"]   = ftp_preview_gen_path
            
            # file_record.preview_path       = data["preview_path"]
            file_record.preview_path       = preview_gen_path
            file_record.local_preview_path = data["local_preview_path"]
            file_record.ftp_preview_path   = data["ftp_preview_path"]
            file_record.save()



            return data    
            # return preview_gen_path, local_preview_gen_path
            
            # for preview_file in Path(preview_path).iterdir():
            #     # _, extention = os.path.splitext(preview_file)
            #     preview_filename, extension = os.path.basename(preview_file).split(".")
            #     print(extension, file_format_resolution)
            #     for prev_format in file_format_resolution:
            #         if extension in prev_format:
            #             context["extension"] = extension
            #             preview_gen_path       = file_template.generate_path(context, "02_preview", "windows", drive_type="server", task_type=context["task"], return_folder_only=False)
            #             local_preview_gen_path = file_template.generate_path(context, "02_preview", "windows", drive_type="local", task_type=context["task"],  return_folder_only=False)
            #             return preview_gen_path, local_preview_gen_path
        else:
            data = {}
            # data["preview_path"]       = preview_gen_path
            data["ftp_preview_path"]   = file_record.ftp_preview_path
            data["local_preview_path"] = file_record.local_preview_path
            return data    
            
                    # print("line 83", extention, preview_filename)
                    # if preview_filename in file_record.file_path:
                    #     return preview_file
    
    def get_preview_formats(self, file_record):

        folder_structure       = file_record.file_template.folder_structure[file_record.task_id.task_type_id.short_name]["02_preview"]
        file_format_resolution = folder_structure["file_format_resolution"]
        return file_format_resolution

    class Meta:
        model = FileRecord
        fields = ['slug', 'file_path', 'app_name' , 'file_size', 'version', 'status', 'date', 'work_detail', 'preview_detail']




class TaskSerializer(serializers.ModelSerializer):
    # shot_details = serializers.SerializerMethodField()
    task_status                        = serializers.SerializerMethodField()
    shot_detail                        = serializers.SerializerMethodField()
    references                         = serializers.SerializerMethodField()
    work_files                         = serializers.SerializerMethodField()
    task_type                          = serializers.SerializerMethodField()
    dcc_app                            = serializers.SerializerMethodField()
    preview_formats                    = serializers.SerializerMethodField()
    artist_assigned                    = serializers.SerializerMethodField()
    sequence_name                      = serializers.SerializerMethodField()
    shot_name                          = serializers.SerializerMethodField()
    project_code                       = serializers.SerializerMethodField()
    dependent_tasks_input_location     = serializers.SerializerMethodField()
    output_tasks_work_location         = serializers.SerializerMethodField()
    source_tasks_output_files_location = serializers.SerializerMethodField()
    
    class Meta:
        model = Task
        fields = [  'name', 'slug' ,'task_status', 'task_type', 'dcc_app' ,'sequence_name', 
                    'shot_name', 'project_code', 'start_date', 'end_date', 'preview_formats',
                    'shot_detail', 'references', 'work_files', 'input_directory', 'ftp_input_directory', 
                    'work_directory' , 'server_work_directory' ,'ftp_work_directory', 'feedback_directory', 'ftp_feedback_directory',
                    'preview_directory', "ftp_preview_directory", "server_preview_directory", 
                    "ftp_output_directory", 'local_output_directory','artist_assigned', "dependent_tasks_input_location", "output_tasks_work_location", "source_tasks_output_files_location"]

    def get_dcc_app(self, task_obj):

        # app = DCCApp.objects.filter(working_format=working_format).first()
        app = task_obj.assigned_to.dccapps.filter(working_format=task_obj.preferred_format, task_types=task_obj.task_type_id)
        if app.exists():

            # file_types       =  task_obj.shot.sequence_id.project_id.config.supported_dcc_app_file_type_settings
            # file_path                     =  Path(obj.file_path).as_posix() if obj.file_path else Path(obj.local_path).as_posix()
            # file_name                     =  os.path.basename(file_path) 
            # _, extension                  =  os.path.splitext(file_name)
            # data["file_name"]             =  file_name
            # data["file_type"] =  file_types[f".{task_obj.preferred_format}"]
            app = app.first()
            if app:
                return { "app_name": app.name , "app_executable_path": app.executable_path, "output_format": app.output_format} 
        
        elif not app.exists():
            app = DCCApp.objects.filter(working_format=task_obj.preferred_format, task_types=task_obj.task_type_id)
            if app.exists():
                app = app.first()
                return { "app_name": app.name , "app_executable_path": app.executable_path, "output_format": app.output_format}

        else:
            return "App Not Found/Installation not exists!"

    def get_preview_formats(self, obj):
        
        folder_structure       = obj.task_type_id.file_templates.first().folder_structure[obj.task_type_id.short_name]["02_preview"]
        file_format_resolution = folder_structure["file_format_resolution"]
        return file_format_resolution
        
    def get_sequence_name(self, obj):
        # print("inside get_sequence_name")
        return obj.shot.sequence_id.sequence_number

    def get_shot_name(self, obj):
        # print("inside get_shot_name")
        return obj.shot.shot_number

    def get_project_code(self, obj):
        # print("inside get_project_code")
        return obj.shot.sequence_id.project_id.code 
    
    def get_task_type(self, obj):
        # print("inside get_task_type")
        
        return obj.task_type_id.name


    # def get_task_status(self, obj):
    #     # print("inside get_task_status")
    #     # request = self.context.get("request")
    #     # print(request.user)
    #     # pprint(dir(request))
    #     # user=obj.assigned_to.
    #     # self.artist_email = None
    #     # self.gazu_token   = None
    #     # self.client       = None 
    #     if obj.kitsu_task_slug:
    #         # if not self.artist_email:
    #         #     self.artist_email          = obj.assigned_to.employee.employee_mail
    #         artist_email          = obj.assigned_to.employee.employee_mail
            
    #         # if not self.gazu_token or not self.client:
    #         #     self.gazu_token, self.client   = login_kitsu(self.artist_email)
    #         gazu_token, client   = login_kitsu(artist_email)    
    #         # print(gazu_token, client)
    #         try:

    #             # task_info_from_kitsu = get_kistu_task_info(obj.kitsu_task_slug, client=self.client)
    #             task_info_from_kitsu = get_kistu_task_info(obj.kitsu_task_slug, client=client)
    #             # task_info = {}
    #             # {'name': 'waiting for approval', 'archived': None, 'short_name': 'WFA', 'description': None, 'color': '#FF5722', 'priority': None, 'is_done': False, 'is_artist_allowed': True, 'is_client_allowed': True, 'is_retake': True, 'is_feedback_request': None, 'is_default': False, 'shotgun_id': None, 'for_concept': False, 'id': '63087851-fbb8-432a-a51d-7c3ed4bb5d34', 'created_at': '2020-03-13T04:29:45', 'updated_at': '2022-06-17T06:01:47', 'type': 'TaskStatus'}
    #             # task_info = task_info_from_kitsu["task_status"]
    #             obj.status = task_info_from_kitsu["task_status"]
    #             print(obj.status)
    #             obj.save()
            
    #         except (KeyError, TypeError, ConnectionError, RouteNotFoundException) as e:
    #             print(f"Error fetching task info for {obj.kitsu_task_slug}: {str(e)}")
    #             return None
    #         finally :
    #             pass
    #             logout_kitsu(client)
    #         return obj.status
    
    def get_task_status(self, obj):
        
        if obj.kitsu_task_slug:
            
            try:
                task_info_from_kitsu = get_kistu_task_info(obj.kitsu_task_slug, client=self.context.get("client"))

                obj.status = task_info_from_kitsu["task_status"]
                print(obj.status)
                obj.save()
            
            except (KeyError, TypeError, ConnectionError, RouteNotFoundException) as e:
                print(f"Error fetching task info for {obj.kitsu_task_slug}: {str(e)}")
                return None
            
            finally :
                pass
                
            return obj.status
        
          
        return None

      
    def get_artist_assigned(self, obj):
        # print("line 79 inside get_artist_assigned")
        if obj.assigned_to:
            # print(obj.assigned_to)
            return ArtistInfoSerializer(obj.assigned_to).data
        return None    
    
    def get_shot_detail(self, obj):
        # print("get_shot_detail")
        if obj.shot:
            return ShotSerializer(obj.shot).data
        
        # if obj.shot:
        #     return {
        #                 'sequence': obj.shot.sequence_id.sequence_number,
        #                 'shot_number': obj.shot.shot_number,
        #                 'description': obj.shot.description,
        #                 'start_frame': obj.shot.start_frame,
        #                 'end_frame': obj.shot.end_frame,
        #             }
        return None

    def get_references(self, obj):
        # print("line 57", obj.id)

        references = self.get_combined_references(obj)
        
        # Include inherited references from sequence, episode, project
        # task_refs      = None
        # sequence_refs  = None
        # episode_refs   = None
        # project_refs   = None
        # references     = None

        # project_refs = ReferenceFile.objects.filter(content_type__model='project', object_id=obj.shot.sequence_id.project_id.id)
        # task_refs = ReferenceFile.objects.filter(content_type__model='task', object_id=obj.id)
        
        # print("line 69", project_refs)
        
        # # task_refs.union(project_refs)
        # # print("line 71",task_refs)

        # if obj.shot:
        #     sequence_refs = ReferenceFile.objects.filter(content_type__model='sequence', object_id=obj.shot.sequence_id.id)
        #     # sequence_refs.union(task_refs)
        #     print("line 77",sequence_refs)
            
        # if obj.shot.sequence_id.episode_id:
        #     episode_refs = ReferenceFile.objects.filter(content_type__model='episode', object_id=obj.shot.sequence_id.episode_id.id)
        #     # episode_refs.union(episode_refs)
        #     print("line 82",episode_refs)

        # project_refs.union(task_refs).union(sequence_refs).union(episode_refs)   



        # print("line 81", project_refs)
        # # if episode_refs.exists() :
        # # references = episode_refs
        # # references = project_refs.union(sequence_refs, episode_refs, project_refs, task_refs)
        # references = project_refs

        return ReferenceFileSerializer(references, many=True).data

    def get_work_files(self, obj):
        # print("inside get_work files")
        exclude_status = []
        file_records = FileRecord.objects.filter(task_id=obj).exclude(status__in=exclude_status)
        return FileRecordSerializer(file_records, many=True).data


    def get_combined_references(self, obj):
        # print("inside get combined references")
        # Initialize combined references
        combined_refs = []

        # Add Project-level references
        project_refs = ReferenceFile.objects.filter(content_type__model='project', object_id=obj.shot.sequence_id.project_id.id)
        combined_refs = chain(combined_refs, project_refs)

        # Add Task-level references
        task_refs = ReferenceFile.objects.filter(content_type__model='task', object_id=obj.id)
        combined_refs = chain(combined_refs, task_refs)

        # Add Sequence-level references
        if obj.shot:
            sequence_refs = ReferenceFile.objects.filter(content_type__model='sequence',object_id=obj.shot.sequence_id.id)
            combined_refs = chain(combined_refs, sequence_refs)

        # Add Episode-level references
        if obj.shot.sequence_id.episode_id:
            episode_refs = ReferenceFile.objects.filter(content_type__model='episode',object_id=obj.shot.sequence_id.episode_id.id)
            combined_refs = chain(combined_refs, episode_refs)

        # Ensure uniqueness and return as a list
        return list(set(combined_refs))     

    def get_work_directory(self, obj):
        # print("inside get get_work_directory")
        return obj.work_directory

    def get_dependent_tasks_input_location(self, task_record):
        file_templates = FileTemplate.objects.filter(project=task_record.shot.sequence_id.project_id)
        dependent_tasks = []
        # print("line 388")
        # print(task_record)
        for template in file_templates:
            for folder , data in template.folder_structure[template.task_type.short_name].items():
                if "00_input" in folder and task_record.task_type_id.short_name in data.get("task"):
                    # print(template.task_type.short_name, folder)
                    # print(data["task"])
                    dependent_tasks.append(template.task_type)
                    # dependent_tasks.extend(data["task"])

        # print(dependent_tasks)        



        context =   {
                        "project"   : task_record.shot.sequence_id.project_id.code,
                        "sequence"  : task_record.shot.sequence_id.sequence_number,
                        "shot"      : task_record.shot.shot_number,
                        # "task"      : task_record.task_type_id.short_name,

                    # "version"   : "v000"
                    }                                 

        dependent_file_templates   = file_templates.filter(task_type__in=dependent_tasks)

        input_locations =[]

        # print(dependent_file_templates)
        for file_template in dependent_file_templates:

            task_input_data = {} 
            context["task"]        = file_template.task_type.short_name
            context["task_folder"] = file_template.task_folder_mapping[context["task"]]
            
            # ftp_input_directory    = file_template.generate_path(context, "00_input", "windows", drive_type="ftp",  task_type=context["task"], return_folder_only=True)

            task_input_data["name"]                = context["task"]
            
            task_input_data["ftp_input_directory"] = file_template.generate_path(context, "00_input", "windows", drive_type="ftp",  task_type=context["task"], return_folder_only=True)
            input_locations.append(task_input_data)
        
        return input_locations   


    def get_output_tasks_work_location(self, task_record):
        task_file_template = FileTemplate.objects.filter(project=task_record.shot.sequence_id.project_id, task_type=task_record.task_type_id)

        output_locations = []
        if task_file_template.exists():
            task_file_template = task_file_template.first()
            output_tasks       = task_file_template.folder_structure[task_record.task_type_id.short_name]["04_out"]["task"]
            # print("line 456")

            # print(output_tasks)
            if output_tasks:
                output_file_templates = FileTemplate.objects.filter(project=task_record.shot.sequence_id.project_id, task_type__short_name__in=output_tasks)

                # print("line 460")
                # print(output_file_templates)
                if output_file_templates.exists():
                    context =   {
                                    "project"   : task_record.shot.sequence_id.project_id.code,
                                    "sequence"  : task_record.shot.sequence_id.sequence_number,
                                    "shot"      : task_record.shot.shot_number,
                                    "extension" : task_record.preferred_format
                                
                                }
                    for file_template in output_file_templates:

                        task_output_data = {}     
                        
                        context["task"]                        = file_template.task_type.short_name
                        context["task_folder"]                 = file_template.task_folder_mapping[context["task"]]

                        task_output_data["name"]               = context["task"]

                        task_output_data["ftp_work_directory"] = file_template.generate_path(context, "01_work", "windows", drive_type="ftp",  task_type=context["task"], return_folder_only=False)

                        output_locations.append(task_output_data)

        return output_locations    
       

    def get_source_tasks_output_files_location(self, task_record):
        task_file_template = FileTemplate.objects.filter(project=task_record.shot.sequence_id.project_id, task_type=task_record.task_type_id)
        print(task_file_template)
        source_locations = []
        if task_file_template.exists():
            task_file_template = task_file_template.first()
            input_tasks        = task_file_template.folder_structure[task_record.task_type_id.short_name]["00_input"]["task"]
            pprint(input_tasks)

            # print(output_tasks)
            if input_tasks:
                input_file_templates = FileTemplate.objects.filter(project=task_record.shot.sequence_id.project_id, task_type__short_name__in=input_tasks)

                # print("line 533")
                # print(input_file_templates)
                if input_file_templates.exists():
                    context =   {
                                    "project"   : task_record.shot.sequence_id.project_id.code,
                                    "sequence"  : task_record.shot.sequence_id.sequence_number,
                                    "shot"      : task_record.shot.shot_number,
                                    # "extension" : task_record.preferred_format
                                
                                }
                    for file_template in input_file_templates:
                        # print("line 544", file_template)    
                        task_output_data = {}     
                        
                        context["task"]                        = file_template.task_type.short_name
                        context["task_folder"]                 = file_template.task_folder_mapping[context["task"]]

                        task_output_data["name"]               = context["task"]

                        task_output_data["ftp_output_directory"]    = file_template.generate_path(context, "04_out", "windows", drive_type="ftp",  task_type=context["task"],   return_folder_only=True)
                        task_output_data["local_output_directory"]  = file_template.generate_path(context, "04_out", "windows", drive_type="local",  task_type=context["task"], return_folder_only=True)
                        source_locations.append(task_output_data)

        return source_locations


class TaskTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskType
        fields = ['id', 'name', 'slug', 'description']

    def validate_name(self, value):
        """Ensure task type name is unique."""
        if TaskType.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError(f"Task type with name '{value}' already exists.")
        return value        


class TaskFilterSerializer(serializers.Serializer):
    project_slug = serializers.SlugField(required=True, help_text="Slug of the project")
    artist_slug  = serializers.SlugField(required=True, help_text="Slug of the artist")



