from task.models import Task, TaskType, FileRecord
from DCCApp.models import FileTemplate
ctask=Task.objects.first()
tt=ctask.task_type_id
project_code="HL" 
flt=FileTemplate.objects.get(task_type=tt,name=f"{tt.name}_Work_Template",project__code=project_code)
flr=FileRecord.objects.create(task_id=ctask, file_template=flt)
tt.short_name

##############################################################################################################
from task.models import TaskType
import gazu

import gazu
host="https://10.10.10.115/api"
username="shiva.bot@philmcgi.com"         
password="abc.123" 
gazu.set_host(host) 
client=gazu.client.create_client(host, ssl_verify=False)
gazu_tokens=gazu.log_in(username, password, client=client)  

project = gazu.project.get_project_by_name("Heirloom", client=client) 
kitsu_task_types = gazu.task.all_task_types_for_project(project) 

kts= [kt for kt in kitsu_task_types if kt["shot_name"] not in ["BGL", "CHL"] ]
kts = [kt for kt in kitsu_task_types if kt["short_name"] not in ["BGL", "CHL"] and kt["for_entity"] == "Shot"]

for kt in kts:
    if kt["department_id"]:
        department = gazu.person.get_department(kt["department_id"], client=client)
        if department["name"] in ["Animation", "Background", "Compositing"]:
            department_obj = Department.objects.get(name=department["name"])
            task_obj, created = TaskType.objects.get_or_create(department_id=department_obj, name=kt["name"], short_name=kt["short_name"], description=kt["description"])
            print(task_obj, created)
##############################################################################################################

[{"BGL": {
            "00_input": {
                            "folder_path"            : "{project_code}/{sequence}/{shot}/00_input",
                            "file_name"              : "{project}_{sequence}_{shot}_{task}_{version}.{extension}",
                            "file_format_resolution" : [{"mp4":"1920X1080"},],
                            "dpi"                    : "300",
                            "task"                   : []
            },

            "01_work": {
                            "folder_path"            : "{project_code}/{sequence}/{shot}/01_work",
                            "file_name"              : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format_resolution" : [{"psd":"3840X2160"}, {"blend":"3840X2160"}],
                            "dpi"                    : "300",
                            "task"                   : []
            },

            "02_preview": {
                            "folder_path"           : "{project_code}/{sequence}/{shot}/02_preview",
                            "file_name"             : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format"           : [{"png": "1920X1080"}, {"jpg":"1920X1080"}],
                            "dpi"                   : "300",
                            "task"                  : []
            },

            "03_feedback": {
                            "folder_path"           : "{project_code}/{sequence}/{shot}/03_feedback",
                            "file_name"             : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format"           : ["png", "pdf"]
            },

            "04_output": {
                            "folder_path"           : "{project_code}/{sequence}/{shot}/04_output",
                            "file_name"             : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format"           : [{"psd":"3840X2160"},{"png":"3840X2160"}, {"jpg":"3840X2160"}],
                            "dpi"                   : "300",
                            "task"                  : []
            }
}},

{"PEN": {
            "00_input": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/00_input",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["paper"],
                            "department"  : ["BGL"],
                            "resolution"  : [],
                            "dpi"         : "",
                            "task"        : []
            },

            "01_work": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/01_work",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["paper"],
                            "resolution"  : [],
                            "dpi"         : "",
                            "task"        : []
            },

            "02_preview": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/02_preview",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["paper"],
                            "resolution"  : [],
                            "dpi"         : "",
                            "task"        : []
             },

            "03_feedback": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/03_feedback",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["png", "pdf"]
            },
            
            "04_output":  {
                            "folder_path" : "{project_code}/{sequence}/{shot}/04_output",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["psd", "png", "jpg"],
                            "resolution"  : ["3840X2160"],
                            "dpi"         : "300",
                            "task"        : []
            }
}},

{"GPT": {
            "00_input": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/00_input",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["paper"],
                            "department"  : ["BGL"],
                            "resolution"  : [],
                            "dpi"         : "",
                            "task"        : ["PEN"]
            },

            "01_work": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/01_work",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["paper"],
                            "resolution"  : [],
                            "dpi"         : "",
                            "task"        : []
            },

            "02_preview": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/02_preview",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["paper"],
                            "resolution"  : [],
                            "dpi"         : "",
                            "task"        : []
            },

            "03_feedback": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/03_feedback",
                            "file_name"   :  "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["png", "pdf"]
            },

            "04_output": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/04_output",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["psd", "png", "jpg"],
                            "resolution"  : ["3840X2160"],
                            "dpi"         : "300",
                            "task"        : []
            }
}},

{"DPT": {

            "00_input": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/00_input",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["psd"],
                            "resolution"  : ["3840X2160"],
                            "dpi"         : "300",
                            "task"        : ["PEN", "GPT"]
            },

            "01_work": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/01_work",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["psd"],
                            "resolution"  : ["3840X2160"],
                            "dpi"         : "300",
                            "task"        : []
            },

            "02_preview": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/02_preview",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["png", "jpg"],
                            "resolution"  : ["1920X1080"],
                            "dpi"         : "",
                            "task"        : []
            },

            "03_feedback": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/03_feedback",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["png", "pdf"]
            },

            "04_output": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/04_output",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["psd" ,"png", "jpg"],
                            "resolution"  : ["3840X2160"],
                            "dpi"         : "300",
                            "task"        : []
            }
}},

{"CHL": {

            "00_input": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/00_input",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["mp4", "psd", "png", "jpg"],
                            "resolution"  : ["1920X1080", "3840X2160", "3840X2160", "3840X2160"],
                            "dpi"         : "300",
                            "task"        : ["BGL"]
            },

            "01_work": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/01_work",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["psd"],
                            "resolution"  : ["3840X2160"],
                            "dpi"         : "300",
                            "department"  : []
            },

            "02_preview": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/02_preview",
                            "file_name"   : "{project}_{scene}_{shot}_{task}_{version}.{extension}",
                            "file_format" : ["png", "jpg"],
                            "resolution"  : ["1920X1080"],
                            "dpi"         : "",
                            "department"  : []
            },

            "03_feedback": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/03_feedback",
                            "file_name"   : "{task_type}_{shot}_feedback.{extension}",
                            "file_format" : ["png", "pdf"]
            },

            "04_output": {
                            "folder_path" : "{project_code}/{sequence}/{shot}/04_output",
                            "file_name"   : "{task_type}_{shot}_output.{extension}",
                            "file_format" : ["psd" ,"png", "jpg"],
                            "resolution"  : ["3840X2160"],
                            "dpi"         : "300",
                            "department"  : []
            }
}},



]            