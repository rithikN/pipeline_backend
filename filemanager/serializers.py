import os
import platform
from rest_framework import serializers
from filemanager.models import FileRecord, FileTemplate
from task.models import Task
from userauth.models import Employee, Artist
from DCCApp.models import DCCApp
import shutil
from datetime import datetime
from pprint import pprint 
from userauth.kitsu_service import KitsuModule, login_kitsu, logout_kitsu

RCLONE = r"\\10.10.19.80\temp\BhanuPratap\rclone_for_hlm\rclone\rclone.exe"

# from rest_framework import serializers
# from datetime import datetime
# from filemanager.models import FileRecord
# from userauth.models import Artist

class FileTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileTemplate
        fields = ['id', 'project', 'task_type', 'folder_structure', 'drive_mapping', 'description']


# class FileRecordSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = FileRecord
#         fields = ['id', 'task', 'file_template', 'folder_key', 'file_path', 'platform', 'version', 'is_locked', 'is_checked_out', 'checked_out_by']





# class FileRecordSerializer(serializers.Serializer):

#     OS_CHOICES = [
#                      ('mac', 'mac'),
#                      ('windows', 'windows')   
#                 ]

#     task_slug = serializers.SlugField()  # Use task_slug instead of task_id
#     user_slug = serializers.SlugField()  # Artist slug
#     folder_key = serializers.CharField(required=False, default="01_work")
#     platform_key = serializers.ChoiceField(required=True, choices=OS_CHOICES)  # e.g., 'windows', 'mac'

#     def validate_task_slug(self, value):
#         if not Task.objects.filter(slug=value).exists():
#             raise serializers.ValidationError("Task with the given slug does not exist.")
#         return value

#     def validate_user_slug(self, value):
#         # validated_data['user_slug']
#         if not Artist.objects.filter(employee__slug=value).exists():
#             raise serializers.ValidationError("Artist with the given slug does not exist.")
#         return value

#     def create(self, validated_data):
#         task         = Task.objects.get(slug=validated_data['task_slug'])
#         # artist       = Employee.objects.get(slug=validated_data['user_slug']).artist_profile
#         artist       = Artist.objects.get(employee__slug=validated_data['user_slug'])
#         folder_key   = validated_data.get('folder_key', '01_work')
#         platform_key = validated_data['platform_key']

#         # Retrieve the FileTemplate for the task type
#         file_template = FileTemplate.objects.filter(task_type=task.task_type_id, project=task.shot.sequence_id.project_id).first()
#         if not file_template:
#             raise serializers.ValidationError(f"No file template found for task type {task.task_type_id.name}.")

#         #check for input files first for base_file or reference_file or both

#         context =   {
#                         "project"   : task.shot.sequence_id.project_id.code,
#                         "sequence"  : task.shot.sequence_id.sequence_number,
#                         "shot"      : task.shot.shot_number,
#                         "task"      : task.task_type_id.short_name,
#                         # "version"   : "v000"
#                     }
        

#         # baseFileRecord = self.getParentRecord()
#         input_tree = file_template.folder_structure.get(task.task_type_id.short_name).get("00_input")

#         base_folder_path = file_template.generate_path(context, "00_input", "windows", task_type=task.task_type_id.short_name, return_folder_only=True)
#         print("line 71")
#         print(base_folder_path)
#         # base_folder_path = file_template.generate_path(context, "00_input", "windows", task_type=task.task_type_id.short_name, return_folder_only=False)
#         # print("line 74")
#         # print(base_folder_path)
        
        
#         # for fmt in input_tree["file_format_resolution"]:
#         #     for key in fmt.keys():
#         #         # Todo create list of all the software based work files.
#         #         if key in ["blend", "psd", "moho", "aep", "tvpp"]:
#         #     # for key in fmt.keys():
#         #             print("line 81", key)    
#         #             # folder_path = folder_config['folder_path'].format(**context)
#         #             context["extension"] = key
#         #             print(context)
#         #             base_folder_path = file_template.generate_path(context, "00_input", "windows", task_type=task.task_type_id.short_name, return_folder_only=False)

#         #             print(base_folder_path)
        
#         # file_template
#         # base_records = FileRecord.objects.filter(task_id__task_type_id__name__in=file_template.folder_structure[task.task_type_id.short_name]["00_input"]["task"], folder_key="00_input", status="published")
        
#             # "00_input": {"dpi": "300", "task": [], "file_name": "{project}_{sequence}_{shot}_{task}_{version}.{extension}", "folder_path": "{project}/{sequence}/{shot}/00_input", "file_format_resolution": [{"mp4": "1920X1080"}]},

#         # Validate folder structure

#         # folder_structure = file_template.folder_structure.get(folder_key)
#         folder_structure = file_template.folder_structure.get(task.task_type_id.short_name)
#         work_template    = folder_structure.get(folder_key)
#         print("line 60", work_template)
#         print("line 61", work_template.get("folder_path"))
#         if "01_work" not in work_template.get("folder_path"):
#             print("line 63", work_template)
#             raise serializers.ValidationError(f"Folder key '{folder_key}' not found in the file template.")

#         # base_records = FileRecord.objects.filter(task__task_type__name__in=file_template.folder_structure["00_input"]["task"], folder_key="00_input", status="published")
#         app_name             = self.getDCCApp(task.preferred_format)
#         context["extension"] = task.preferred_format
        
#         print("line 162", task.task_type_id.short_name)
#         # context["version"]   = "v001"
#         # context["task"]      = task.name


#         # # Generate paths
#         # file_path = file_template.generate_path(context, folder_key, platform_key, task_type=task.task_type_id.short_name)
#         work_file_path = file_template.generate_path(context, "01_work", "windows", task_type=task.task_type_id.short_name, return_folder_only=False)
#         print("line 169", work_file_path)
        
#         # baseFilerecords = FileRecord.objects.filter(task__task_type__name__in=file_template.folder_structure["00_input"]["task"], folder_key="00_input", status="published")
#         baseFileRecords = FileRecord.objects.filter(task_id__task_type_id__short_name__in=file_template.folder_structure[task.task_type_id.short_name]["00_input"]["task"], folder_key="00_input", status="published")

        

#         new_file_record = FileRecord.objects.create(task_id                 = task,
#                                                     file_template           = file_template,
#                                                     folder_key              = folder_key,
#                                                     file_path               = work_file_path,
#                                                     platform                = platform_key,
#                                                     checked_out_by          = artist,
#                                                     version                 = 0,
#                                                     app_name                = app_name,
#                                                     status                  = "in_progress")
#         if baseFileRecords.exists():
#             # department_list = [record.task_id.task_type_id.short_name  for record in baseFileRecords]
#             # department_from_output = [record.task_id.task_type_id.short_name  for record in baseFileRecords]
#             new_file_record.parent_record.set(baseFileRecords)
#             department_from_output = baseFileRecords.values("task_id.task_type_id.short_name")
#         else:
#             department_from_output = []
        
#         # if pass:
#         #     department_from_output  = department_from_output,                                      

#         print(new_file_record)

#         return new_file_record    
        
        
                 
      

#     def getDCCAppName(self, working_format):
#         app = DCCApp.objects.filter(working_format=working_format).first()
#         if app:
#             return app.name
#         else:
#             return ""    


#     def getORcreateBaseFile(self, data):
#         # base_file_path = self.file_template.generate_path(self.context, "00_input", platform_key, self.context["task"])
#         baseRecord = FileRecord.objects.filter(file_path=data["file_path"], folder_key=data["folder_key"])
#         if baseRecord.exists():
#             return baseRecord.first()
#         baseRecord = FileRecord.objects.create(**data)     
#         return baseRecord
        

#     def getORcreateReferenceFile(self, file_path, folderKey=None):
#         # ref_file_path = self.file_template.generate_path(self.context, "00_input", platform_key, self.context["task"])
#         pass


class FileRecordSerializer(serializers.Serializer):

    # {
    #     "task_slug": "hl_bgl_sc9999_sh9990-e119",
    #     "user_slug": "abcdefg12",
    #     "platform_key":"windows"
    # }

    # task_folder = {"BGL": "01_BGL", "PEN": "02_PEN"}

    OS_CHOICES = [
                     ('mac', 'mac'),
                     ('windows', 'windows')   
                ]

    task_slug    = serializers.SlugField()  # Use task_slug instead of task_id
    user_slug    = serializers.SlugField()  # Artist slug
    folder_key   = serializers.CharField(required=False, default="01_work")
    platform_key = serializers.ChoiceField(required=True, choices=OS_CHOICES)  # e.g., 'windows', 'mac'

    def validate_task_slug(self, value):
        if not Task.objects.filter(slug=value).exists():
            raise serializers.ValidationError("Task with the given slug does not exist.")
        return value

    def validate_user_slug(self, value):
        # validated_data['user_slug']
        if not Artist.objects.filter(employee__slug=value).exists():
            raise serializers.ValidationError("Artist with the given slug does not exist.")
        return value

    def create(self, validated_data):
        task         = Task.objects.get(slug=validated_data['task_slug'])
        # artist       = Employee.objects.get(slug=validated_data['user_slug']).artist_profile
        artist       = Artist.objects.get(employee__slug=validated_data['user_slug'])
        folder_key   = validated_data.get('folder_key', '01_work')
        platform_key = validated_data['platform_key']

        # Retrieve the FileTemplate for the task type
        file_template = FileTemplate.objects.filter(task_type=task.task_type_id, project=task.shot.sequence_id.project_id).first()
        if not file_template:
            raise serializers.ValidationError(f"No file template found for task type {task.task_type_id.name}.")

        #check for input files first for base_file or reference_file or both

        context =   {
                        "project"   : task.shot.sequence_id.project_id.code,
                        "sequence"  : task.shot.sequence_id.sequence_number,
                        "shot"      : task.shot.shot_number,
                        "task"      : task.task_type_id.short_name,
                    
                        # "version"   : "v000"
                    }
        
        # context["task_folder"] = self.task_folder[context["task"]]
        context["task_folder"] = file_template.task_folder_mapping[context["task"]]
        # baseFileRecord = self.getParentRecord()
        input_tree = file_template.folder_structure.get(task.task_type_id.short_name).get("00_input")
        

        # print("line 239", context)
        # base_folder_path = file_template.generate_path(context, "00_input", "windows", drive_type="server", task_type=context["task"], return_folder_only=True)
        # print("line 241")
        # print(base_folder_path)
       
        folder_structure = file_template.folder_structure.get(task.task_type_id.short_name)
        # print(folder_structure)
        work_template    = folder_structure.get(folder_key)
        # print("line 60", work_template)
        # print("line 61", work_template.get("folder_path"))
        # if "01_Work" not in work_template.get("folder_path"):
        #     # print("line 63", work_template)
        #     raise serializers.ValidationError(f"Folder key '{folder_key}' not found in the file template.")
        if "01_Work" not in work_template.get("folder_path"):
            # print("line 63", work_template)
            raise serializers.ValidationError(f"Folder key '{folder_key}' not found in the file template.")

        app_name             = self.getDCCAppName(task.preferred_format)
        context["extension"] = task.preferred_format
        # print("line 265")
        # print(context)
        
        # print("line 162", task.task_type_id.short_name)
        # context["version"]   = "v001"
        # context["task"]      = task.name


        # # Generate paths
        # file_path = file_template.generate_path(context, folder_key, platform_key, task_type=task.task_type_id.short_name)
        # print("line 264", context)

        # Detect the OS
        system_platform = platform.system().lower()  # 'windows', 'linux', or 'darwin' (Mac)
        # print(system_platform)
        # print(file_template)    
        server_path = file_template.generate_path(context, "01_work", system_platform, drive_type="server", task_type=context["task"], return_folder_only=False)

        ftp_path    = file_template.generate_path(context, "01_work", "windows",       drive_type="ftp",    task_type=context["task"], return_folder_only=False)
        # print(server_path)
        
        # server_path    = file_record.file_path

        # result = subprocess.run([RCLONE, "lsd", ftp_path])

        # if result.returncode != 0:
        #     raise FileNotFoundError(f"Server file path '{server_path}' does not exist.")
            # print("File / Path exists")


        if not os.path.exists(server_path):
            raise FileNotFoundError(f"Server file path '{server_path}' does not exist.")

        local_path = file_template.generate_path(context, "01_work", platform_key, drive_type="local", task_type=context["task"], return_folder_only=False)


        #   file_template           = FileTemplate.objects.get(task_type=task_type_obj)
            # context["task_folder"]  = file_template.task_folder_mapping.values()
        # context["task_folder"]      = file_template.task_folder_mapping[context["task"]]
        # file_template.generate_path(context, "01_work", "windows", drive_type="server", task_type=context["task"], return_folder_only=False)
        # task.work_directory         = file_template.generate_path(context, "01_work",    "windows", drive_type="local",   task_type=context["task"], return_folder_only=True)
        # print(task.work_directory)
        
        # task.ftp_work_directory     = file_template.generate_path(context, "01_work",    "windows", drive_type="ftp",     task_type=context["task"], return_folder_only=True)
        # print(task.ftp_work_directory)

        # task.preview_directory      = file_template.generate_path(context, "02_preview", "windows", drive_type="local",   task_type=context["task"], return_folder_only=True)
        # print(task.preview_directory)
        
        # task.ftp_preview_directory  = file_template.generate_path(context, "02_preview", "windows", drive_type="ftp",     task_type=context["task"], return_folder_only=True)
        # print(task.ftp_preview_directory)

        # task.save()     

        # if not os.path.exists(os.path.dirname(local_path)):
        #     os.makedirs(os.path.dirname(local_path), exist_ok=True)
        #     print("line 275", os.path.exists(os.path.dirname(local_path)))

        # print("line 260", "server_path", server_path)
        # print("line 261", "local_path",  local_path)    
        # return
        # Copy the file from the server to the local path
        # try:

        #     if not os.path.exists(local_path):
        #         shutil.copy2(server_path, local_path)
        #         print("Successfully copied : {server_path} -> {local_path}")
        #         return True
        # except Exception as e:
        #     print(f"Error copying file: {e} ")
        #     return False        
                # self.rclone_server(src=server_path, dest=local_path)

        
        # print("line 169", work_file_path)
        
        # baseFilerecords = FileRecord.objects.filter(task__task_type__name__in=file_template.folder_structure["00_input"]["task"], folder_key="00_input", status="published")
        baseFileRecords = FileRecord.objects.filter(task_id__task_type_id__short_name__in=file_template.folder_structure[task.task_type_id.short_name]["00_input"]["task"], folder_key="00_input", status="published")

        

        new_file_record = FileRecord.objects.create(task_id                 = task,
                                                    file_template           = file_template,
                                                    folder_key              = folder_key,
                                                    file_path               = server_path,
                                                    local_path              = local_path,
                                                    ftp_path                = ftp_path,
                                                    platform                = platform_key,
                                                    checked_out_by          = artist,
                                                    version                 = 0,
                                                    app_name                = app_name,
                                                    status                  = "in_progress")

        new_file_record.is_checked_out = True
        new_file_record.check_out_time = datetime.now()
        new_file_record.save()

        if baseFileRecords.exists():
            new_file_record.parent_record.set(baseFileRecords)
            new_file_record.department_from_output = baseFileRecords.values("task_id.task_type_id.short_name")

        else:
            department_from_output = []
        
        # if pass:
        #     department_from_output  = department_from_output,                                      
        new_file_record.save()

        gazu_token, client = login_kitsu()

        kp = KitsuModule()
        kp.client = client

        kp.project      = context["project"]
        # kp.episode = 'e000'
        kp.sequence     = context["sequence"]
        kp.shot         = context["shot"]
        kp.task_type    = context["task"]
        kp.task_status  = 'WIP'
        kp.comment      = f'{artist.employee.employee_name} has started working on this shot'

        logout_kitsu(client)
        # kp.preview      = r"H:\Heirloom_Server\Assets\03_Master Backgrounds\HL_R01_sc0010_BG_Sonal House_INT_Night_001\01_Design\HL_sc0910_sh0010_DPT_v001.jpg"
        # pprint(kp.task_status)    
        # print(new_file_record)

        return new_file_record    
        
        
                 
    # def rclone_server(self, rclone_command="copy", src="", dest=""):
    #     # ### rclone exe path
    #     RCLONE  = r"D:/RCLONE/rclone.exe"
    #     log_dir = r"D:/RCLONE/test"
    #     RCLONE_LOG = f"--log-file={log_dir}/rclone_log.log"

    #     result = subprocess.run([RCLONE, rclone_command, src, dest, '--progress', RCLONE_LOG, '--log-level=INFO'])

    #     return result.returncode  

    def getDCCAppName(self, working_format):
        # print("line 319", working_format)
        app = DCCApp.objects.filter(working_format=working_format).first()
        if app:
            return app.name
        else:
            return ""    


    def getORcreateBaseFile(self, data):
        # base_file_path = self.file_template.generate_path(self.context, "00_input", platform_key, self.context["task"])
        baseRecord = FileRecord.objects.filter(file_path=data["file_path"], folder_key=data["folder_key"])
        if baseRecord.exists():
            return baseRecord.first()
        baseRecord = FileRecord.objects.create(**data)     
        return baseRecord
        

    def getORcreateReferenceFile(self, file_path, folderKey=None):
        # ref_file_path = self.file_template.generate_path(self.context, "00_input", platform_key, self.context["task"])
        pass


class FileCheckoutSerializer(serializers.Serializer):
    task_slug = serializers.SlugField(help_text="Slug of the Task associated with the file record.")
    user_slug = serializers.SlugField(help_text="Slug of the user requesting the checkout.")
    platform  = serializers.CharField(max_length=20, help_text="Platform key (e.g., 'windows', 'mac').")
    
    def validate(self, data):
        task_slug = data.get("task_slug")
        user_slug = data.get("user_slug")
        platform  = data.get("platform")
        
        # Validate task
        try:
            task = Task.objects.get(slug=task_slug)
        except Task.DoesNotExist:
            raise serializers.ValidationError({"task_slug": "Task with this slug does not exist."})
        
        # Validate user
        try:
            artist = Artist.objects.get(employee__slug=user_slug)
        except Artist.DoesNotExist:
            raise serializers.ValidationError({"user_slug": "Artist with this slug does not exist."})
        
        # Ensure the artist is assigned to the task
        if artist != task.assigned_to:
            raise serializers.ValidationError({"user_slug": "Artist is not assigned to this task."})
        
        data['task'] = task
        data['artist'] = artist
        data['platform'] = platform
        
        return data


class FileRecordCheckoutSerializer(serializers.ModelSerializer):
    """
    Serializer to handle the file checkout logic.
    """
    class Meta:
        model = FileRecord
        fields = [
                    "id", "slug", "task_id", "file_template", "folder_key", "file_path", "local_path", 
                    "status", "is_checked_out", "checked_out_by", "check_out_time", "version", 
                    "task_slug", "user_slug", "platform"
                ]
        read_only_fields = [
            "id", "slug", "task_id", "file_template", "folder_key", "file_path", "local_path",
            "status", "is_checked_out", "checked_out_by", "check_out_time", "version"
        ]

        

    def validate(self, data):
        """
        Validate the request data and check if the file can be checked out.
        """
        task_slug = data.get("task_slug")
        user_slug = data.get("user_slug")
        platform  = data.get("platform")

        # Validate input data
        if not task_slug or not user_slug or not platform:
            raise serializers.ValidationError("task_slug, user_slug, and platform are required.")

        # Fetch the task
        try:
            task = Task.objects.get(slug=task_slug)
            data["task"] = task
        except Task.DoesNotExist:
            raise serializers.ValidationError(f"Task with slug '{task_slug}' not found.")

        # Get the latest FileRecord for the task (folder_key='01_work')
        file_record = FileRecord.objects.filter(task=task, folder_key="01_work").last()

        if not file_record:
            raise serializers.ValidationError("No FileRecord found for the specified task.")

        if file_record.is_checked_out:
            raise serializers.ValidationError(
                f"File is already checked out by {file_record.checked_out_by}."
            )

        data["file_record"] = file_record
        return data

   
    
    
    
    
    def checkout_file(self, validated_data):
        """
        Handle the file checkout logic.
        """
        file_record = validated_data["file_record"]
        platform = validated_data["platform"]

        # Generate the local path
        context = {
                    "project": file_record.task_id.shot.sequence_id.project_id.code,
                    "sequence": file_record.task_id.shot.sequence_id.sequence_number,
                    "shot": file_record.task_id.shot.shot_number,
                    "task": file_record.task_id.task_type_id.short_name,
                    "version": f"v{file_record.version:03}",
                    "extension": file_record.file_template.folder_structure["01_work"]["file_format_resolution"][0]
            # Example: "blend"
        }
        local_path = file_record.file_template.generate_path(context=context, folder_key="01_work", platform=platform, drive_type="local")
        #Now handling at Front End
        # Copy the file from the server to the local path
        # server_path = file_record.file_path
        # if not os.path.exists(server_path):
        #     raise FileNotFoundError(f"Server file path '{server_path}' does not exist.")

        # if not os.path.exists(os.path.dirname(local_path)):
        #     os.makedirs(os.path.dirname(local_path))

        # shutil.copy2(server_path, local_path)

        # Update the FileRecord
        file_record.local_path = local_path
        file_record.is_checked_out = True
        file_record.checked_out_by = file_record.task.assigned_to  # Assuming assigned_to is the artist
        file_record.check_out_time = datetime.now()
        file_record.save()

        return file_record


# class VersionUpSerializer(serializers.Serializer):
#     file_slug       = serializers.SlugField()
#     artist_slug     = serializers.SlugField()
#     version_up_file = serializers.CharField()
#     last_saved_time = serializers.DateTimeField(input_formats=["%d-%m-%Y %I:%M %p"])
#     file_size       = serializers.IntegerField()

#     # def validate_version_up_file(self, value):
#     #     if not os.path.exists(value):
#     #         raise ValidationError(f"The file path {value} does not exist")

#     #     return value    

#     def validate(self, data):
#         """
#         Ensure the file|Artist|NewVersionUp file exists
#         """
#         print("line 482", data)
#         try:
#             file_record = FileRecord.objects.get(slug=data["file_slug"])
#             pass
#         except FileRecord.DoesNotExist:
#             raise serializers.ValidationError("File not found")    

#         try:
#             artist = Artist.objects.get(employee__slug=data["artist_slug"])
#         except Artist.DoesNotExist:
#             raise serialzers.ValidationError("Artist not Found")

#         if file_record.checked_out_by != artist:
#             raise serializers.ValidationError("You are not authorized to version up this file")
#         # print("line 503")
#         # pprint(data)
#         # print({"file_record": file_record, "artist": artist, "new_version_file": data["version_up_file"]})
#         # return {"file_record": file_record, "artist": artist, "new_version_file": data["version_up_file"], "file_size": data["file_size"], "last_saved_time"= data["last_saved_time"] }
#         data["file_record"] = file_record
#         data["artist"]      = artist
#         return data

#     def create(self, validated_data):
#         """
#         Perform Version Up
#         """
#         print("line 511")
#         pprint(validated_data)
#         # pprint(dir(validated_data.get("file_record")))
#         # new_version_up_file_record                = validated_data.get("file_record").version_up(validated_data.get("new_version_file"))
#         new_version_up_file_record                = validated_data.get("file_record").version_up(validated_data.get("version_up_file"))
#         new_version_up_file_record.is_checked_out = True
#         new_version_up_file_record.checked_out_by = validated_data.get("artist")  # Assuming assigned_to is the artist
#         new_version_up_file_record.check_out_time = datetime.now()
#         new_version_up_file_record.updated_at     = validated_data.get("last_saved_time")
#         new_version_up_file_record.file_size      = validated_data.get("file_size")
#         new_version_up_file_record.save()
#         return new_version_up_file_record
       




class VersionUpSerializer(serializers.Serializer):
    file_slug         = serializers.SlugField()
    artist_slug       = serializers.SlugField()
    versions          = serializers.ListField(child=serializers.DictField(),help_text="List of version-up files with details")
    work_file_path    = serializers.CharField()
    preview_file_path = serializers.CharField()
    file_sync_status  = serializers.CharField()


    def validate(self, data):
        """
        Ensure the base file exists, artist exists, and link new versions correctly.
        """
        print("Received version-up request:", data)

        try:
            base_file = FileRecord.objects.get(slug=data["file_slug"])
        except FileRecord.DoesNotExist:
            raise serializers.ValidationError("Base file not found")

        try:
            artist = Artist.objects.get(employee__slug=data["artist_slug"])
        except Artist.DoesNotExist:
            raise serializers.ValidationError("Artist not found")

        if base_file.checked_out_by != artist:
            raise serializers.ValidationError("You are not authorized to version up this file")

        data["file_record"] = base_file
        data["artist"]      = artist
        
        return data

    def create(self, validated_data):
        """
        Perform version-up for missing versions only.
        """
        base_record = validated_data.get("file_record")  # Existing latest version
        artist      = validated_data.get("artist")
        versions    = validated_data.get("versions")

        created_versions = []

        for version_data in versions:
            new_version_file = version_data["version_up_file"]
            # if "V000" in os.path.basename(new_version_file):
            #     base_file = FileRecord.objects.get(local_path = new_version_file)
            

            file_size        = version_data["file_size"]

            last_saved_time  = datetime.strptime(version_data["last_saved_time"], "%d-%m-%Y %I:%M %p")

            # Check if this version already exists
            existing_file = FileRecord.objects.filter(file_path=new_version_file).first()
            if existing_file:
                print(f"Skipping {new_version_file}, already exists in DB.")
                continue  # Skip if already exists

            # Create a new version linked to the last existing version
            new_version_up_file_record                = base_record.version_up(new_version_file)
            new_version_up_file_record.is_checked_out = True
            new_version_up_file_record.checked_out_by = artist

            # new_version_up_file_record.check_out_time = datetime.now()
            new_version_up_file_record.check_out_time = last_saved_time
            new_version_up_file_record.check_in_time  = datetime.now()
            new_version_up_file_record.updated_at     = last_saved_time
            new_version_up_file_record.file_size      = file_size
            new_version_up_file_record.parent_record.set([base_record])
            new_version_up_file_record.save()
            base_record = new_version_up_file_record

            # created_versions.append(new_version_up_file_record.task_id)
            # created_versions.append({
            #     "version": base_file.version,
            #     "file_slug": base_file.slug,
            #     "file_path": base_file.file_path,
            #     "size": base_file.file_size
            # })
        new_version_up_file_record.status       = validated_data.get("file_sync_status", None) 
        new_version_up_file_record.is_locked    = True
        new_version_up_file_record.file_path    = validated_data.get("work_file_path", None)
        new_version_up_file_record.preview_path = validated_data.get("preview_file_path", None)

        # new_version_up_file_record.check_in  = 
        new_version_up_file_record.save()  
        return new_version_up_file_record
        # return {"message": "Version-up successful", "created_versions": created_versions}


# class VersionUpSerializer(serializers.Serializer):
#     file_slug       = serializers.SlugField()
#     artist_slug     = serializers.SlugField()
#     version_up_file = serializers.CharField()
#     last_saved_time = serializers.DateTimeField(input_formats=["%d-%m-%Y %I:%M %p"])
#     file_size       = serializers.IntegerField()

#     def validate(self, data):
#         """
#         Ensure the file, artist, and version-up file exist.
#         """
#         try:
#             file_record = FileRecord.objects.get(slug=data["file_slug"])
#         except FileRecord.DoesNotExist:
#             raise serializers.ValidationError("File not found")

#         try:
#             artist = Artist.objects.get(employee__slug=data["artist_slug"])
#         except Artist.DoesNotExist:
#             raise serializers.ValidationError("Artist not found")

#         if file_record.checked_out_by != artist:
#             raise serializers.ValidationError("You are not authorized to version up this file")

#         data["file_record"] = file_record
#         data["artist"]      = artist
#         return data

#     def create(self, validated_data):
#         """
#         Perform version-up and handle missing intermediate versions.
#         """
#         file_record     = validated_data["file_record"]
#         artist          = validated_data["artist"]
#         version_up_file = validated_data["version_up_file"]
#         file_size       = validated_data["file_size"]
#         last_saved_time = validated_data["last_saved_time"]

#         #  **Detect missing versions**
#         current_version = file_record.version
#         latest_version_file = version_up_file
#         new_file_records = []

#         while True:
#             current_version += 1
#             expected_version_file = latest_version_file.replace(
#                 f"_v{current_version - 1:03}", f"_v{current_version:03}"
#             )

#             if not os.path.exists(expected_version_file):
#                 break  # Stop if no further versions exist

#             new_version_up_file_record = file_record.version_up(expected_version_file)
#             new_version_up_file_record.is_checked_out = True
#             new_version_up_file_record.checked_out_by = artist
#             new_version_up_file_record.check_out_time = datetime.now()
#             new_version_up_file_record.updated_at = last_saved_time
#             new_version_up_file_record.file_size = file_size
#             new_version_up_file_record.save()

#             new_file_records.append(new_version_up_file_record)
#             latest_version_file = expected_version_file

#         return new_file_records

# class PublishFileSerializer(serializers.Serializer):
# class PublishFileSerializer(serializers.ModelSerializer):    
#     slug = serializers.SlugField(required=True, help_text="Slug of the project")
#     # task_record_slug = serializers.SlugField(required=True, help_text="Slug of the artist")
    
#     def validate_file_record_slug(self, value):
#         filerecord = FileRecord.objects.filter(slug = value)
#         if filerecord.exists():
#             return value
#         raise serializers.ValidationError("File record does not exist")    

#     def update(self, instance, validated_data):
#         """
#         """
#         instance.status =  "published"
#         instance.save()
#         return instance


#     class Meta:
#         model = FileRecord

#         fields = ['slug']
