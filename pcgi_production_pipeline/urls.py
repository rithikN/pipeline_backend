"""
URL configuration for pcgi_production_pipeline project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from userauth.views import UserInfoAPIView, SetupArtistTask
from project.views import (CreateProjectAPIView, CreateEpisodeAPIView, 
                           CreateSequenceAPIView, CreateShotAPIView, 
                           ProjectViewModifyAPIView, EpisodeViewModifyAPIView, 
                           SequenceViewModifyAPIView, ShotViewModifyAPIView)

from task.views import (TaskInfoAPIView, TaskByProjectAndArtistAPIView, UploadToKitsuAPIView, FetchDataFromKitsuAPIView)
from filemanager.views import CreateFileRecordAPIView , FileCheckoutAPIView, VersionUpAPIView , PublishFileRecordView
                          


urlpatterns = [
                path('admin/', admin.site.urls),
                path('auth/', include('userauth.urls')),
                
                path('api/setup-artist-task/',          SetupArtistTask.as_view(),              name="setup-artist-task"),
                path("api/create-file-record/",         CreateFileRecordAPIView.as_view(),      name="create_file_record"),
                
                path('api/user-info/<str:user_slug>/',  UserInfoAPIView.as_view(),              name="user-info"),

                path('api/file-checkout-local/',        FileCheckoutAPIView.as_view(),          name="file-checkout-local"),
                
                # path('api/project-info/<str:project_slug>/', ProjectAPIView.as_view(), name="project-info"),
                path('api/project-info/<slug:slug>/',   ProjectViewModifyAPIView.as_view(),      name="project-info"),
                path('api/episode-info/<slug:slug>/',   EpisodeViewModifyAPIView.as_view(),      name="episode-info"),
                path('api/sequence-info/<slug:slug>/',  SequenceViewModifyAPIView.as_view(),     name="sequence-info"),
                path('api/shot-info/<slug:slug>/',      ShotViewModifyAPIView.as_view(),         name="shot-info"),
                path('api/task-info/<slug:slug>/',      TaskInfoAPIView.as_view(),               name="task-info"),
                path("api/tasks/",                      TaskByProjectAndArtistAPIView.as_view(), name='tasks-by-project-and-artist'),

                path("api/file/version_up/",            VersionUpAPIView.as_view(),              name="version-up"),
                path("api/file/publish/",               PublishFileRecordView.as_view(),         name="publish"),
                path("api/upload-to-kitsu/",            UploadToKitsuAPIView.as_view(),          name="upload-to-kitsu"),
                path("api/fetch-data-from-kitsu/",      FetchDataFromKitsuAPIView.as_view(),     name="fetch-data-from-kitsu"),    
    
    
    
    # path("api/create-file-record/", CreateFileRecordAPIView.as_view(), name="create_file_record"),
  
    
    # path('api/send_shot_for_approval/<str:shot_slug>/', SendForApprovalAPIView.as_view(), name="shot-sfa"),
    # path('api/approve_shot/<str:shot_slug>/', ApproveShotAPIView.as_view(), name="shot-approve"),
    # path('api/retake_shot/<str:shot_slug>/', RetakeShotAPIView.as_view(), name="shot-retake"),
    # path('api/publish_shot/<str:shot_slug>/', PublishShotAPIView.as_view(), name="shot-publish"),

    # path('api/assign_reference_to_project/<str:project_slug>/', PublishShotAPIView.as_view(), name="reference-for-project"),
    # path('api/assign_reference_to_episode/<str:episode_slug>/', PublishShotAPIView.as_view(), name="reference-for-episode"),
    # path('api/assign_reference_to_shot/<str:shot_slug>/', PublishShotAPIView.as_view(), name="reference-for-shot"),
    
    

    # path('projects/create/', CreateProjectAPIView.as_view(), name='create-project'),
    # path('episodes/create/', CreateEpisodeAPIView.as_view(), name='create-episode'),
    # path('sequences/create/', CreateSequenceAPIView.as_view(), name='create-sequence'),
    # path('shots/create/', CreateShotAPIView.as_view(), name='create-shot'),
    # path('dccapps/create/', CreateDCCAppAPIView.as_view(), name='create-dccapp'),
    # path('file-templates/create/', CreateFileTemplateAPIView.as_view(), name='create-filetemplate'),
    # path('tasktypes/create/', CreateTaskTypeAPIView.as_view(), name='create-tasktype'),
    # path('file-records/create/', CreateFileRecordAPIView.as_view(), name='create-filerecord'),
    

    
    # path('', include('userauth.urls')),

]


urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)