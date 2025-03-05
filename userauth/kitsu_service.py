import gazu
from gazu.exception import RouteNotFoundException

import re
from pathlib import Path
from pprint import pprint

import logging

# Initialize logger
logger = logging.getLogger(__name__)

###  --------------------------------------------------------------------------- ###

#### --------- >>> Kitsu Authentication, Login and Logout

def login_kitsu(email=None):
    PCGI_Kitsu_details = {
                            'host': 'https://10.10.10.115/api', 
                            'username': 'shiva.bot@philmcgi.com', 
                            'password': 'abc.123', 
                            'server_name': 'PCGI Kitsu'
                         }
    
    if email:
        employee_kitsu_mail = email
        employee_kitsu_password = "abc.1234"
    else:
        employee_kitsu_mail = PCGI_Kitsu_details["username"]
        employee_kitsu_password = PCGI_Kitsu_details["password"]

    host = PCGI_Kitsu_details["host"]
    
    client = gazu.client.create_client(host, ssl_verify=False)

    gazu_tokens = gazu.log_in(employee_kitsu_mail, employee_kitsu_password, client=client)
    return gazu_tokens, client


def get_kistu_task_info(kitsu_task_slug, client):
    return gazu.task.get_task(kitsu_task_slug, client=client)  

def get_kitsu_user_projects(client):
    return gazu.user.all_open_projects(client=client)    

def logout_kitsu(client):
    return gazu.log_out(client=client)


###  --------------------------------------------------------------------------- ###

#### --------- >>> Kitsu Operations

class KitsuModule(object):
    """ Operations to get/set data and upload/download files from the Kitsu server """

    def __init__(self):
        self._project = None
        self._episode = None
        self._sequence = None
        self._shot = None
        self._shot_tasks = None
        self._shot_breakdown= None
        self._task_type = None
        self._task_status = None
        self._comment = None
        self._preview = None
        self._preview_version = None

        self._is_preview = False
        self._create_new_episode = False
        self._create_new_sequence = False
        self._create_new_shot = False

    #### Project
    def get_project(self):
        return self._project

    def set_project(self, project):
        self._project = gazu.project.get_project_by_name(project, client=self.client)

    project = property(get_project, set_project)

    #### Episode
    def get_episode(self):
        return self._episode

    def set_episode(self, episode):
        self._episode = gazu.shot.get_episode_by_name(self.project, episode, client=self.client)
        if not self._episode and self._create_new_episode:
            self._episode = gazu.shot.new_episode(self.project, episode, client=self.client)

    episode = property(get_episode, set_episode)

    #### Sequence
    def get_sequence(self):
        return self._sequence

    def set_sequence(self, sequence):
        self._sequence = gazu.shot.get_sequence_by_name(self.project, sequence, self.episode, client=self.client)
        if not self._sequence and self._create_new_sequence:
            self._sequence = gazu.shot.new_sequence(self.project, sequence, self.episode, client=self.client)

    sequence = property(get_sequence, set_sequence)

    #### Shot
    def get_shot(self):
        return self._shot

    def set_shot(self, shot):
        self._shot = gazu.shot.get_shot_by_name(self.sequence, shot, client=self.client)
        if not self._shot and self._create_new_shot:
            self._shot = gazu.shot.new_shot(self.project, self.sequence, shot, client=self.client)
            all_task_types = gazu.task.all_task_types_for_project(self._project, client=self.client)
            shot_task_types = [task_type for task_type in all_task_types if task_type["for_entity"] == "Shot"]
            default_task_status = gazu.task.get_task_status_by_short_name("todo", client=self.client)
            for task_type in shot_task_types:
                gazu.task.new_task(self._shot, task_type, task_status=default_task_status, client=self.client)

    shot = property(get_shot, set_shot)

    #### Shot Breakdown
    def get_breakdown(self):
        return self._shot_breakdown

    def set_breakdown(self, shot_breakdown):
        self._shot_breakdown = gazu.casting.get_shot_casting(self.shot, client=self.client)

    shot_breakdown = property(get_breakdown, set_breakdown)

    #### Task Type
    def get_task(self):
        return self._task_type

    def set_task(self, task):
        task_type = gazu.task.get_task_type_by_short_name(task, client=self.client)
        self._task_type = gazu.task.get_task_by_name(self.shot, task_type, client=self.client)
        # if not self._task_type:
        #     self._task_type = gazu.task.new_task(self.shot, task_type, client=self.client)

    task_type = property(get_task, set_task)

    #### Task Status
    def get_status(self):
        return self._task_status

    def set_status(self, short_name):
        self._task_status = gazu.task.get_task_status_by_short_name(short_name, client=self.client)

    task_status = property(get_status, set_status)

    #### Comment
    def get_comment(self):
        return self._comment

    def set_comment(self, comment):
        self._comment = gazu.task.add_comment(self.task_type, self.task_status, comment, client=self.client)

    comment = property(get_comment, set_comment)

    #### Get Preview Version (type : int)
    def get_preview_version(self):
        return self._preview_version

    def set_preview_version(self, preview_version):
        self._preview_version = preview_version

    preview_version = property(get_preview_version, set_preview_version)

    #### Check if preview with same version already exists (type : bool)
    def is_preview(self):
        self._is_preview = False
        try:
            last_preview_file_version = gazu.files.get_preview_file(self.task_type["last_preview_file_id"], client=self.client)["revision"]
            if self.preview_version == last_preview_file_version:
                self._is_preview = True
        except:
            pass

    #### Preview File path (type : Path)
    def get_preview(self):
        return self._preview

    def set_preview(self, preview):
        self.is_preview()
        if not self._is_preview:
            try:
                self._preview = gazu.task.add_preview(self.task_type, self.comment, preview, revision=self.preview_version, client=self.client)
            except Exception as e:
                gazu.task.remove_comment(self.comment, client=self.client)
        else:
            gazu.task.remove_comment(self.comment, client=self.client)

    preview = property(get_preview, set_preview)

###  --------------------------------------------------------------------------- ###

#### --------- >>> Example Usage

if __name__ == "__main__":

    gazu_token, client = login_kitsu()

    kp = KitsuModule()
    kp.client = client

    kp.project = 'hl'
    # kp.episode = 'e000'
    kp.sequence = 'sc9997'
    kp.shot = 'sh0010'
    kp.shot_breakdown = 'sh0010'
    kp.task_type = 'BGL'
    # kp.task_status = 'PUB'
    # kp.comment = '{artist_name} has uploaded file for review'

    # kp.preview_version = 7
    # kp.preview = r"H:\Heirloom_Server\sequences\sc9999\HL_sc9999_sh9992\01_BGL\02_Preview\HL_Sc9999_Sh9992_BGL_v007.jpg"
    # pprint(f" ------ >>> DEBUG : {[asset["asset_name"] for asset in kp.shot_breakdown]}")
    pprint(f" ------ >>> DEBUG : {kp}")

