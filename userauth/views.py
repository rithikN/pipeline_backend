# from django.shortcuts import render

# Create your views here.
# userauth/views.py
import gazu
import platform
from datetime import datetime
from django.shortcuts import redirect, get_object_or_404
from django.db.models.query import QuerySet
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password
from userauth.models import Employee, Department, Artist
from userauth.kitsu_service import login_kitsu, logout_kitsu, get_kitsu_user_projects
from project.models import Shot
from filemanager.models import FileTemplate
from task.models import Task, TaskType
from task.serializers import TaskSerializer
from DCCApp.models import DCCApp
from project.models import Project
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
import os

from pprint import pprint
from .serializers import EmployeeRegistrationSerializer, ValidateKitsuUserSerializer
from django.contrib.contenttypes.models import ContentType
from pprint import pprint


# from gazu import client as raw
# default_client = raw.default_client



class EmployeeRegistrationView(APIView):
    """
    API endpoint for Employee Registration
    """

    def post(self, request, *args, **kwargs):
        serializer = EmployeeRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)    

class RegisterView(APIView):
    """
    API endpoint for registering a new user.
    """
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email')

        if User.objects.filter(username=username).exists():
            return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

        user = User(username=username, email=email, password=make_password(password))
        user.save()
        return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """
    API endpoint for logging in an existing user.
    """
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        # pprint(request.data)
        user = authenticate(username=username, password=password)
        # print("line 70")
        print(user)
        # if user is not None:
        #     try:
        #         employee = Employee.objects.get(user_id=user)
        #         user_slug = employee.slug
        #         artist_name  = employee.employee_name

        #         assigned_task = Task.objects.filter(assigned_to__employee=employee)
        #         project_codes = [task.shot.sequence_id.project_id.code for task in assigned_task]

        #         print(project_codes)
        #     except Employee.DoesNotExist:
        #         return Response({"error":"User is not linked to an employee profile"}, status=status.HTTP_404_NOT_FOUND)   
        #     return Response(
        #                         {
        #                             "user_slug": user_slug,
        #                             "artist_name": artist_name,
        #                             "current_projects": project_codes
        #                         },
        #                     status=status.HTTP_200_OK)     
        #     # return Response({"message": "Login successful"}, status=status.HTTP_200_OK)
        #     return Response({"message": "Login successful"}, status=status.HTTP_200_OK)


        # if not user:
        #     return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        # Get the user_slug
        if user is not None:
            try:
                login(request, user)
                # pprint(dir(request))
                # print("line 105", request.user)
                employee = Employee.objects.get(user_id=user)
                user_slug = employee.slug
                # request.user = 
            except Employee.DoesNotExist:
                return Response({"error": "User is not linked to an employee profile"}, status=status.HTTP_404_NOT_FOUND)

                # Redirect to the new URL with the user_slug
            redirect_url = f"/api/user-info/{user_slug}/"
            print(redirect_url)

            return redirect(redirect_url)
        
        else:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


class UserInfoAPIView(APIView):

    # persmission_classes = [IsAuthenticated]


    def get(self, request, user_slug, *args, **kwargs):
        try:
            # Fetch user details using user_slug
            # print("line 132")
            # print(request.user)
            employee                = Employee.objects.get(slug=user_slug)
            artist_name             = employee.employee_name
            employee_kitsu_mail     = employee.employee_mail
            employee_kitsu_password = "abc.1234"
            # if employee_kitsu_mail in ["sumit.m@philmcgi.in"]:
            #     employee_kitsu_password = "abc.123"
            # current_projects = Project.objects.filter(team=employee).values_list('code', flat=True)


            # employee = Employee.objects.get(user_id=user)
        #         user_slug = employee.slug
        #         artist_name  = employee.employee_name

            # assigned_tasks = Task.objects.filter(assigned_to__employee=employee)
            # print(assigned_tasks)
            # project_codes = [task.shot.sequence_id.project_id.code for task in assigned_tasks]


            # host = PCGI_Kitsu_details["host"]
            # user = PCGI_Kitsu_details["username"]
            # password = PCGI_Kitsu_details["password"]
            
            # client = gazu.client.create_client(host, ssl_verify=False)
            print("line 140", employee_kitsu_mail)
            # gazu.tokens = gazu.log_in(employee_kitsu_mail, employee_kitsu_password, client=client)
            # print(employee_kitsu_mail)
            gazu_token, client = login_kitsu(employee_kitsu_mail)
            
            # employee_projects = gazu.user.all_open_projects(client=client)
            employee_projects = get_kitsu_user_projects(client=client)

            print("------------------line 168 employee project----------------------")
            # pprint(employee_projects)

            project_status=[{'name': 'Closed', 'color': '#000000', 'id': 'd9488af0-ad41-47fc-b1e8-782db7a23f5b', 'type': 'ProjectStatus'},{'name': 'Open', 'color': '#000000', 'id': '50795a62-64dc-40f6-93c3-745b08d438db',  'type': 'ProjectStatus'}]
            
            current_open_projects = []
            
            for project in employee_projects:
                if project["code"]:
                    
                    project_data = {}
                    print(project["name"], project["project_status_id"])
                    if project["project_status_id" ] == "50795a62-64dc-40f6-93c3-745b08d438db":
                        # pprint(project)    
                        keys_to_copy = ["name", "code", "fps", "ratio", "resolution", "production_type", "start_date", "end_date"]
                        project_data  = {key : project[key] for key in keys_to_copy}  
                        print("line 182------------print project data-----------")
                        # pprint(project_data)  
                        
                        project_datainfo     = Project.objects.filter(code=project_data["code"])
                        if project_datainfo.exists():
                            project_datainfo = project_datainfo.first()
                            project_data["slug"] = project_datainfo.slug
                            project_data["thumbnail"] = project_datainfo.thumbnail_filepath

                        current_open_projects.append(project_data)
            
            # print("line153", current_open_projects)

            response_data =  {
                                "user_slug": user_slug,
                                "artist_name": artist_name,
                                "current_projects": current_open_projects,
                                "status" : True if current_open_projects else False

                            }
            # gazu.log_out(client=client)
            logout_kitsu(client)
            
            return Response(response_data, status=status.HTTP_200_OK)
           
        except Employee.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)






class SetupArtistTask(APIView):

    def post(self, request, *args, **kwargs):
        try:
            # pprint(dir(request))
            print("\n")
            print(request.user)
            print("**************************")
            # pprint(request.data)
            print("**************************")
            # print(request.form)
            print("**************************")
            # print(request["POST"])
            print("**************************")
            request_data = dict(request.data)


            # pprint(dir(request))

            pprint(request_data)

            production_user_email = request_data.get("personemail")
            # production_user_email = 
            print("line 195", production_user_email)    

            validate_kitsu_user = ValidateKitsuUserSerializer(data={"email": production_user_email.pop()})
            # print("line 198", validate_kitsu_user, validate_kitsu_user.is_valid())
            if validate_kitsu_user.is_valid():
                # print("line 199")
                gazu_token, client = login_kitsu(production_user_email)
                # login_kitsu(employee_kitsu_mail)
                # return Response(response_data, status=status.HTTP_200_OK)
                total_tasks_created_list = []
                errors_occured    = []
                selection_list  = request_data["selection"][0]
                # print("line 209", type(request_data["selection"]))
                # print("line 210", request_data["selection"])
                # print("line 212", selection_list)
                selection_list = selection_list.split(",") if "," in selection_list else [selection_list] 
                # print(selection_list)
                # print("line 214", selection_list)
                total_task_created  = []
                total_task_modified = []
                task_created  = None
                task_modified = None

                for index, selection_task in enumerate(selection_list):
                    # print("line 217", selection_task)
                    selected_task_id    = selection_task
                    selected_task_info  = gazu.task.get_task(selected_task_id, client=client)
                    # print("line 220", selected_task_info)
                    project             = selected_task_info['project']['name']
                    
                    # if "episode" in selected_task_info:
                    #     episode = selected_task_info['episode']['name']
                    
                    # if "sequence" in selected_task_info:
                    #     sequence_name = selected_task_info['sequence']['name']
                    
                    # shot_name = selected_task_info['sequence']['name']

                    selected_task_status =  selected_task_info["task_status"].get("short_name")
                    # print("line 274", selected_task_status)
                    if selected_task_status in ["APP", "rtk_sup", "rtk_dir"]:
                        #find the Approved Record
                        task_type = gazu.task.get_task_by_name(selected_task_info["entity"], selected_task_info["task_type"], client=client)
                        if task_type:
                            # print("line 278", task_type)
                            if task_type["last_preview_file_id"]:
                                last_preview_file_version = gazu.files.get_preview_file(task_type["last_preview_file_id"], client=client)["revision"]
                        # print("line 279", last_preview_file_version)
                                # task_modified = getAndApprovedTheFileRecord(selected_task_info, last_preview_file_version)
                                task_modified = modifyTheFileRecordBasedOnTaskStatus(selected_task_info, last_preview_file_version, selected_task_status)
                    else:
                        try:

                            task_created = createModifiedTask(selected_task_info, client=client)

                        except Exception as err:
                            return Response({"error": f"Artist with {str(err)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)    
                    
                    if (isinstance(task_created, Task)):
                        total_task_created.append(task_created)
                    
                    elif (isinstance(task_modified, Task)):
                        total_task_modified.append(task_modified)
                          
                    else:
                        errors_occured.append(task_created) 
            
                    # if total_tasks_created_list or errors_occured:

                        # task_data = TaskSerializer(total_tasks_created_list, many=True).data
                # if task_data:
                return Response({"total_new_task_created": len(total_task_created), 
                                 "total_task_modified": len(total_task_modified), 
                                 "errors_info" : errors_occured}, 

                                 status=status.HTTP_200_OK)
                # else:
                # return Response({"error": "Oops Task creation failed", "error_data": errors_occured}, status=status.HTTP_404_NOT_FOUND)



             
            # task = gazu.task.get_task(selection)['task_type']['name'].split('_')[0]
            # task_change = gazu.task.get_task(selection)
            # episode = gazu.task.get_task(selection)['episode']['name']
            # sequence = gazu.task.get_task(selection)['sequence']['name']
            # shot = gazu.task.get_task(selection)['entity']['name']
            # task_status = gazu.task.get_task(selection)['task_status']['name']
            # project = gazu.task.get_task(selection)['project']['name']
           
        except Employee.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)






# def login_kitsu(email=None):
#     print("line 240", email)
#     PCGI_Kitsu_details = {
#                             'host': 'https://10.10.10.115/api', 
#                             'username': 'shiva.bot@philmcgi.com', 
#                             'password': 'abc.123', 
#                             'server_name': 'PCGI Kitsu'
#                          }
    
#     if email:
#         employee_kitsu_mail = email
#         employee_kitsu_password = "abc.1234"
#     else:
#         employee_kitsu_mail = PCGI_Kitsu_details["username"]
#         employee_kitsu_password = PCGI_Kitsu_details["password"]

#     host = PCGI_Kitsu_details["host"]
    
#     client = gazu.client.create_client(host, ssl_verify=False)
#     print("line 258", employee_kitsu_mail)

#     gazu_tokens = gazu.log_in(employee_kitsu_mail, employee_kitsu_password, client=client)
#     return gazu_tokens, client

# def logout_kitsu(client):

#     return gazu.log_out(client=client)
       
    # gazu.tokens = gazu.log_in(employee_kitsu_mail, employee_kitsu_password, client=client)



def createModifiedTask(selected_task_info, client):

    # selected_task_type = selected_task_info["task_type"]
    # print(selected_task_info)

    department_obj      = getDepartment(selected_task_info['task_type']['department_id'], client)
    dept_found          = check_instance_or_error(department_obj, Department)

    task_type_obj       = getTaskType(selected_task_info['task_type'], department_obj)
    task_type_found     = check_instance_or_error(task_type_obj , TaskType)

    assigned_artist     = getAssignedArtist(selected_task_info['persons'])
    artist_found        = check_instance_or_error(assigned_artist , Artist)
    
    dccapp_found = None
    if artist_found and task_type_found:
        dccapp_found    = getDCCApptoWorkOnTask(task_type_obj, assigned_artist)
        

        if dccapp_found.exists():
            if dccapp_found.count() == 1:

                dccapp_found =  dccapp_found.first()
        
            elif dccapp_found.count() > 1:
                print("Setting App based on the Task")
                pass
                pass  
           
        else:
           return {"error_info": "Not Matching DCCApp Found"}   

    # artist_eligible     = checkArtistEligibleForShot() 

    assigned_shot       = getAssignedShot(selected_task_info['entity'])
    shot_found          = check_instance_or_error(assigned_shot , Shot)
    
    print("line 302")
    print(department_obj, task_type_obj, assigned_artist, assigned_shot)



    if dept_found and task_type_found and artist_found and shot_found:
        # task_name = TaskType.objects.get_or_create(name=task_type_data["name"], short_name=task_type_data["short_name"], department_id=department_obj)
        # print("line 371")
        # pprint(selected_task_info)
        
        # task_name        = f"{selected_task_info['project']['name']}_{selected_task_info['task_type']['short_name']}_{selected_task_info['sequence']['name']}_{selected_task_info['entity']['name']}"
        task_name        = f"{selected_task_info['project']['name']}_{selected_task_info['sequence']['name']}_{selected_task_info['entity']['name']}_{selected_task_info['task_type']['short_name']}"
        create_timestamp = datetime.fromisoformat(selected_task_info['created_at'])
        update_timestamp = datetime.fromisoformat(selected_task_info['updated_at'])
        
        start_date = selected_task_info['start_date']
        end_date   = selected_task_info['end_date']
        print("line 312", selected_task_info["id"])    
        # task_record = get_object_or_404(Task, kitsu_task_slug=selected_task_info["id"])
        
        task_record = Task.objects.filter(kitsu_task_slug=selected_task_info["id"])
        
        if task_record.exists():
            task_record                  = task_record.first()
            task_record.assigned_to      = assigned_artist

            if not isinstance(dccapp_found, QuerySet):
                task_record.preferred_format = dccapp_found.working_format
                task_record.save()
            # logger.debug(f"Assigned Artist Updated to {assigned_artist.employee.employee_name}") 
            print(f"Assigned Artist Updated to {assigned_artist.employee.employee_name}") 
            return task_record 

        else:
            if not isinstance(dccapp_found, QuerySet):
                working_format = dccapp_found.working_format
            else:
                working_format = None
            
            task_record = Task.objects.create( name             = task_name, 
                                               task_type_id     = task_type_obj, 
                                               kitsu_task_slug  = selected_task_info["id"],
                                               shot             = assigned_shot,
                                               preferred_format = working_format,
                                               assigned_to      = assigned_artist,
                                               created_at       = create_timestamp,
                                               updated_at       = update_timestamp,
                                               start_date       = start_date,
                                               end_date         = end_date
                                               )
            

            context =   {
                            "project"   : task_record.shot.sequence_id.project_id.code,
                            "sequence"  : task_record.shot.sequence_id.sequence_number,
                            "shot"      : task_record.shot.shot_number,
                            "task"      : task_record.task_type_id.short_name,

                        # "version"   : "v000"
                        }                                 

            file_template          = FileTemplate.objects.get(task_type=task_type_obj, project=task_record.shot.sequence_id.project_id)
            # # context["task_folder"]  = file_template.task_folder_mapping.values()
            context["task_folder"] = file_template.task_folder_mapping[context["task"]]

            system_platform = platform.system().lower()
            # # file_template.generate_path(context, "01_work", "windows", drive_type="server", task_type=context["task"], return_folder_only=False)
            task_record.input_directory          = file_template.generate_path(context, "00_input",    "windows", drive_type="local",   task_type=context["task"], return_folder_only=True)
            task_record.ftp_input_directory      = file_template.generate_path(context, "00_input",    "windows", drive_type="ftp",     task_type=context["task"], return_folder_only=True)

            task_record.work_directory           = file_template.generate_path(context, "01_work",    "windows",        drive_type="local",   task_type=context["task"], return_folder_only=True)
            task_record.ftp_work_directory       = file_template.generate_path(context, "01_work",    "windows",        drive_type="ftp",     task_type=context["task"], return_folder_only=True)
            task_record.server_work_directory    = file_template.generate_path(context, "01_work",     system_platform, drive_type="server",  task_type=context["task"], return_folder_only=True)
            # print(task_record.work_directory)
            
            task_record.preview_directory        = file_template.generate_path(context, "02_preview", "windows",       drive_type="local",   task_type=context["task"], return_folder_only=True)
            task_record.ftp_preview_directory    = file_template.generate_path(context, "02_preview", "windows",       drive_type="ftp",     task_type=context["task"], return_folder_only=True)
            task_record.server_preview_directory = file_template.generate_path(context, "02_preview", system_platform, drive_type="server",  task_type=context["task"], return_folder_only=True)
            
            task_record.feedback_directory       = file_template.generate_path(context, "03_feedback",  "windows", drive_type="local",   task_type=context["task"], return_folder_only=True)
            task_record.ftp_feedback_directory   = file_template.generate_path(context, "03_feedback",  "windows", drive_type="ftp",     task_type=context["task"], return_folder_only=True)
            
            # print(task_record.ftp_work_directory)
            # print(task_record.preview_directory)
            task_record.local_output_directory   = file_template.generate_path(context, "04_out",  "windows",  drive_type="local",   task_type=context["task"], return_folder_only=True)
            task_record.ftp_output_directory     = file_template.generate_path(context, "04_out",  "windows",  drive_type="ftp",     task_type=context["task"], return_folder_only=True)
            
            # print(task_record.ftp_preview_directory)

            task_record.save()    

            return task_record

    elif not dept_found:
        return department_obj

    elif not task_type_found:
        return task_type_obj

    elif not artist_found:
        return assigned_artist

    elif not shot_found:
        return assigned_shot           

    return None    
      


def getDepartment(department_id, client):
    department = gazu.person.get_department(department_id, client=client)

    
    print("line 518 inside get department", department)

    # shot_record = get_object_or_404(Department, kitsu_shot_slug=kitsu_shot_slug_data)
    # department_obj, created = Department.objects.get_or_create(name=department["name"])
    # department_obj = Department.objects.get(name=department["name"])
    department_obj = get_object_or_404(Department, name=department["name"]) 

    print("line 522 inside get department", department_obj)

    return department_obj


def getTaskType(task_type_data, department_obj):
    # selected_task_type = task_type_data
    # tasktype_obj, created =TaskType.objects.get_or_create(name=task_type_data["name"], short_name=task_type_data["short_name"], department_id=department_obj)
    # print("line 537")
    # print()
    tasktype_obj = TaskType.objects.get(short_name=task_type_data["short_name"], department_id=department_obj)
    # print("line 538")
    # print(tasktype_obj)

    # if tasktype_obj:
    return tasktype_obj
    
            
    # gazu.task.get_task_type("fc728bf4-0d95-4cc2-92a7-725f90a3d7ee", client=client)
    pass

def getAssignedArtist(artist_kitsu_data):

    artist_employee_mail_list = [data["email"] for data in artist_kitsu_data]
    
    print("line 431", artist_employee_mail_list)
    
    # artists_found = Artist.objects.filter(employee__employee_mail__in=artist_employee_mail_list)

    artist_found = Artist.objects.get(employee__employee_mail__in=artist_employee_mail_list)
    print(artist_found)
    return artist_found

# def getDCCApptoWorkOnTask(task_type, artist):
#     task_type_dccapps = DCCApp.objects.filter(task_types=task_type)
#     artist_dccapp     = artist.dccapps.filter(task_types=task_type)

#     print("line 530")
#     print("Task_Type",task_type_dccapps)
#     print("Artist_DCC_Apps", artist_dccapp)
#     artist_matched_task_type_dccapp = task_type_dccapps.intersection(artist_dccapp)
#     if artist_matched_task_type_dccapp:
#         print("line 533")
#         pprint(artist_matched_task_type_dccapp)
    
#     return artist_matched_task_type_dccapp

def getDCCApptoWorkOnTask(task_type, artist):
    # task_type_dccapps = DCCApp.objects.filter(task_types=task_type)
    artist_matched_task_type_dccapp  = artist.dccapps.filter(task_types=task_type)

    # print("line 530")
    # print("Task_Type",task_type_dccapps)
    # print("Artist_DCC_Apps", artist_dccapp)
    # artist_matched_task_type_dccapp = task_type_dccapps.intersection(artist_dccapp)
    if artist_matched_task_type_dccapp.exists():
        print("line 533")
        pprint(artist_matched_task_type_dccapp)
    
    return artist_matched_task_type_dccapp

    



def getAssignedShot(kitsu_shot_data):
    print("line 370", kitsu_shot_data)
    # shot_record = get_object_or_404(Shot, kitsu_shot_slug=kitsu_shot_slug_data)

    shot_record = Shot.objects.filter(kitsu_shot_slug=kitsu_shot_data["id"])
    
    if shot_record.exists():

        return shot_record.first()     
    else:

        return {"ERROR": f"Oops Shot:{kitsu_shot_data["name"]} is not ingested yet! Kindly contact IO TEAM "}
        # shot_record = Shot.objects.create()


    # print("line 358", shot_record)
    # return shot_record

def createSequence(kitsu_sequence_data):
    pass


def createWorkFileRecordForTask(task):
    # work_file_tmplt=FileTemplate.objects.get(name=f"{task.task_type_id.name}_Work_Template", task_type_id=task.task_type_id)
    
    work_file_tmplt, work_file_tmplt_created  = FileTemplate.objects.get_or_create(name=f"{task.task_type_id.name}_Work_Template", 
                                                                                    project__code=task_info['project']['name'], 
                                                                                    task_type=task.task_type_id
                                                                                   )
    if work_file_tmplt:
        fileRecordObj, fileRecordObj_created = FileRecord.objects.get_or_create(task_id=task,file_template=work_file_tmplt)
        if fileRecordObj:
            return fileRecordObj
            pass
    
    pass

def check_instance_or_error(return_data, model):

    if isinstance(return_data, model):
        return True
    elif isinstance(return_data, dict) and "ERROR" in return_data:
        return False
    else:
        raise ValueError("The return data is neither a valid model instance nor an error dictionary")       

def getAndApprovedTheFileRecord(selected_task_info, file_preview_version):
    print("line 565")
    # pprint(selected_task_info)

    # self._task_type = gazu.task.get_task_by_name(self.shot, task_type, client=self.client)
    # last_preview_file_version = gazu.files.get_preview_file(self.task_type["last_preview_file_id"], client=self.client)["revision"]
    task = Task.objects.filter(kitsu_task_slug=selected_task_info["id"])
    if task.exists():
        task = task.first()
        
        file_records = task.file_records.filter(version=file_preview_version, status__in=["WFA", "published"])
        print("line 641")
        print(file_preview_version)
        print(file_records)
        if file_records.exists():
            file_record = file_records.first()
            file_record.status = "approved"
            file_record.save()

    return task 

def modifyTheFileRecordBasedOnTaskStatus(selected_task_info, file_preview_version, selected_task_status):
    print("line 565")
    # pprint(selected_task_info)

    # self._task_type = gazu.task.get_task_by_name(self.shot, task_type, client=self.client)
    # last_preview_file_version = gazu.files.get_preview_file(self.task_type["last_preview_file_id"], client=self.client)["revision"]
    task = Task.objects.filter(kitsu_task_slug=selected_task_info["id"])
    # ["APP", "RTK_SUP", "RTK_DIR"]
    if task.exists():
        task = task.first()
        # print("line 666", selected_task_status)
        file_records = task.file_records.filter(version=file_preview_version, status__in=["WFA", "published"])
        # print("line 641")
        # print(file_preview_version)
        # print(file_records)

        if file_records.exists():

            for file_record in file_records:
                if selected_task_status in ["APP"] and file_record.status == "WFA":
                    file_record.status = "approved"
                
                elif selected_task_status in ["rtk_sup", "rtk_dir"] and file_record.status == "published":
                    file_record.status = "work_in_progress"

                file_record.save()

        # if file_records.exists():
        #     file_record = file_records.first()

        #     file_record.status = "approved"
        #     file_record.save()
        if not task.server_work_directory:
            context =   {
                            "project"   : task_record.shot.sequence_id.project_id.code,
                            "sequence"  : task_record.shot.sequence_id.sequence_number,
                            "shot"      : task_record.shot.shot_number,
                            "task"      : task_record.task_type_id.short_name,
                        }                                 

            file_template                        = FileTemplate.objects.get(task_type=task.task_type_id, project=task.shot.sequence_id.project_id)
            # # context["task_folder"]  = file_template.task_folder_mapping.values()
            context["task_folder"]               = file_template.task_folder_mapping[context["task"]]

            system_platform                      = platform.system().lower()

            task_record.server_work_directory    = file_template.generate_path(context, "01_work", system_platform, drive_type="server",  task_type=context["task"], return_folder_only=True)
            task.save()

    return task       

   



# class CheckInFileAPIView(APIView):
    
#     def post(self, request, file_slug):
#         try:
#             file_record = FileRecord.objects.get(slug=file_slug)

#             # Check in the file
#             status = request.data.get("status")  # Optional new status
#             file_record.check_in(status)

#             return Response(
#                 {
#                     "message": "File checked in successfully.",
#                     "file_path": file_record.file_path,
#                     "check_in_time": file_record.check_in_time,
#                     "status": file_record.status,
#                 },
#                 status=status.HTTP_200_OK,
#             )
#         except FileRecord.DoesNotExist:
#             return Response({"error": "File record not found."}, status=status.HTTP_404_NOT_FOUND)
#         except ValueError as e:
#             return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# class CheckOutFileAPIView(APIView):
    
#     def post(self, request, file_slug):
#         try:
#             file_record = FileRecord.objects.get(slug=file_slug)
#             artist = Artist.objects.get(id=request.data.get('artist_id'))

#             file_record.check_out(artist)

#             return Response(
#                 {
#                     "message": "File checked out successfully.",
#                     "file_path": file_record.file_path,
#                     "checked_out_by": artist.employee.employee_name,
#                     "check_out_time": file_record.check_out_time,
#                 },
#                 status=status.HTTP_200_OK,
#             )
#         except FileRecord.DoesNotExist:
#             return Response({"error": "File record not found."}, status=status.HTTP_404_NOT_FOUND)
#         except Artist.DoesNotExist:
#             return Response({"error": "Artist not found."}, status=status.HTTP_404_NOT_FOUND)
#         except ValueError as e:
#             return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)




class VersionUpFileAPIView(APIView):
    def post(self, request, file_slug):
        try:
            file_record = FileRecord.objects.get(slug=file_slug)

            # Create a new version
            new_record = file_record.version_up()

            return Response(
                {
                    "message": "New version created successfully.",
                    "new_version": new_record.version,
                    "new_file_slug": new_record.slug,
                },
                status=status.HTTP_201_CREATED,
            )
        except FileRecord.DoesNotExist:
            return Response({"error": "File record not found."}, status=status.HTTP_404_NOT_FOUND)

class CheckInFileAPIView(APIView):
    def post(self, request, file_slug):
        try:
            file_record = FileRecord.objects.get(slug=file_slug)
            new_status = request.data.get("status", "under_review")

            # Check in the file
            file_record.check_in(new_status)

            return Response(
                {
                    "message": "File checked in successfully.",
                    "new_status": file_record.status,
                    "check_in_time": file_record.check_in_time,
                },
                status=status.HTTP_200_OK,
            )
        except FileRecord.DoesNotExist:
            return Response({"error": "File record not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CheckOutFileAPIView(APIView):
    def post(self, request, file_slug, artist_id):
        try:
            file_record = FileRecord.objects.get(slug=file_slug)
            artist = Artist.objects.get(id=artist_id)

            # Check out the file
            file_record.check_out(artist)

            return Response(
                {
                    "message": "File checked out successfully.",
                    "file_path": file_record.local_path,
                    "checked_out_by": artist.employee.employee_name,
                    "check_out_time": file_record.check_out_time,
                },
                status=status.HTTP_200_OK,
            )
        except FileRecord.DoesNotExist:
            return Response({"error": "File record not found."}, status=status.HTTP_404_NOT_FOUND)
        except Artist.DoesNotExist:
            return Response({"error": "Artist not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)



# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
from django.contrib.contenttypes.models import ContentType

class AssignReferenceFileAPIView(APIView):
    def post(self, request):
        try:
            # Parse data from the request
            project_id = request.data.get("project_id")
            reference_type = request.data.get("reference_type")
            file_path = request.data.get("file_path")
            description = request.data.get("description", "")
            level_type = request.data.get("level_type")  # e.g., 'department', 'episode', 'sequence', 'task'
            level_id = request.data.get("level_id")  # ID of the related object

            # Validate and fetch objects
            project = Project.objects.get(id=project_id)
            content_type = ContentType.objects.get(model=level_type)
            assigned_level = content_type.get_object_for_this_type(id=level_id)

            # Create ReferenceFile
            reference = ReferenceFile.objects.create(
                project=project,
                reference_type=reference_type,
                file_path=file_path,
                description=description,
                content_type=content_type,
                object_id=level_id
            )

            return Response(
                {
                    "message": "Reference file assigned successfully.",
                    "reference_id": reference.id,
                    "assigned_to": str(assigned_level)
                },
                status=status.HTTP_201_CREATED
            )
        except Project.DoesNotExist:
            return Response({"error": "Project not found."}, status=status.HTTP_404_NOT_FOUND)
        except ContentType.DoesNotExist:
            return Response({"error": "Invalid level type."}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)