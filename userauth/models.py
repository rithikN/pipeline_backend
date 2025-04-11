# employee/models.py
import uuid
from django.contrib.auth.models import User
from django.db import models
from django.utils.text import slugify
from django.db.models.signals import pre_save
from django.dispatch import receiver
from DCCApp.models import DCCApp

# class Department(models.Model):
#     DEPARTMENT_CHOICES = [
#         ('Modelling', 'Modelling'),
#         ('Texturing', 'Texturing'),
#         ('Pre-lit', 'Pre-lit'),
#         ('Rigging', 'Rigging'),
#         ('Blendshape', 'Blendshape'),
#         ('Lit', 'Lit'),
#         ('Set Dressing', 'Set Dressing'),
#         ('Animation', 'Animation'),
#         ('Layout', 'Layout'),
#         ('Rotoscope', 'Rotoscope'),
#         ('Prep', 'Prep'),
#         ('Camera Match Move', 'Camera Match Move'),
#         ('FX', 'FX'),
#         ('Compositing', 'Compositing'),
#     ]
    
#     name = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES, unique=True)

#     def __str__(self):
#         return self.name


class DepartmentTypes(models.TextChoices):
    INPUTS                  =  "Inputs"
    BACKGROUND              =  "Background"
    MODELLING               =  "Modelling"
    TEXTURING               =  "Texturing"
    INBETWEEN_AND_CLEANUP   =  "IBCU"  
    PRE_LIT                 =  "Prelit"
    RIGGING                 =  "Rigging"
    BLENDSHAPE              =  "BlendShape" 
    LIT                     =  "Lit"   
    SET_DRESSING            =  "Set Dressing"
    ANIMATION               =  "Animation"
    LAYOUT                  =  "Layout"
    ROTOSCOPE               =  "Rotoscope"
    PREP                    =  "Prep"
    CAMERA_MATCH_MOVE       =  "Camera Match Move" 
    FX                      =  "FX" 
    COMPOSITING             =  "Compositing" 


class Department(models.Model):
    # DEPARTMENT_CHOICES = [
    #                         ('Modelling', 'Modelling'),
    #                         ('Texturing', 'Texturing'),
    #                         ('Pre-lit', 'Pre-lit'),
    #                         ('Rigging', 'Rigging'),
    #                         ('Blendshape', 'Blendshape'),
    #                         ('Lit', 'Lit'),
    #                         ('Set Dressing', 'Set Dressing'),
    #                         ('Animation', 'Animation'),
    #                         ('Layout', 'Layout'),
    #                         ('Rotoscope', 'Rotoscope'),
    #                         ('Prep', 'Prep'),
    #                         ('Camera Match Move', 'Camera Match Move'),
    #                         ('FX', 'FX'),
    #                         ('Compositing', 'Compositing'),
    #                     ]
    name        = models.CharField(max_length=30, unique=True, choices=DepartmentTypes.choices, help_text="Department Name # E.g., Modeling, Animation")
    description = models.TextField(blank=True, null=True)
    created_at  = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at  = models.DateTimeField(auto_now=True,     editable=False)

    def __str__(self):
        return self.name

class UserType(models.Model):
    """
    Model to store predefined user types.
    """

    USER_TYPE_CHOICES = [
                            ('ARTIST', 'Artist'),
                            ('PRODUCTION', 'Production'),
                            ('TECH', 'Tech'),
                            ('HR', 'HR'),
                        ]
    # user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    type_name = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, unique=True)

    def __str__(self):
        return self.type_name

class Employee(models.Model):
    # Link to the main User model with One-to-One relationship
    user_id             = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile')
    slug                = models.SlugField(unique=True, blank=True, editable=False)
     # Foreign key to UserType model
    user_type           = models.ForeignKey(UserType, on_delete=models.SET_NULL, null=True, related_name="employees", help_text="Employee User Type")
    # Employee-specific fields
    employee_name       = models.CharField(max_length=255, help_text="Employee Name")
    personal_email_id   = models.EmailField(help_text="Employee Personal EmailID")
    contact_number      = models.CharField(max_length=15, help_text="Employee Contact Number")
    blood_group         = models.CharField(max_length=5, help_text="Employee Blood Group")
    birthday            = models.DateField(help_text="Employee Birthdate")
    active_status       = models.BooleanField(default=True, help_text="Employee Is Active Flag")
    employee_mail       = models.EmailField(help_text="Employee Official EmailID")
    aadhar              = models.CharField(max_length=12, unique=True, help_text="Employee Aadhar Number")
    pan                 = models.CharField(max_length=10, unique=True, help_text="Employee PAN Number")
    emergency_contact   = models.CharField(max_length=15, help_text="Employee Emergency Contact Number")
    local_address       = models.TextField(help_text="Employee Local Address")
    permanent_address   = models.TextField(help_text="Employee Permanent Address")
    bank_account_number = models.CharField(max_length=20, help_text="Employee Bank Account Number")
    account_holder_name = models.CharField(max_length=255, help_text="Employee Account Holder Name")
    ifsc                = models.CharField(max_length=11, help_text="Employee Bank IFSC code")
    branch              = models.CharField(max_length=255, help_text="Employee Bank Branch")
    date_of_joining     = models.DateField(help_text="Employee Date of Joining")
    bot_password        = models.CharField(max_length=128, help_text="Employee Bot Password")  # Store hashed password for bot access

   

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)

    def __str__(self):
        return f"{self.employee_name} ({self.user_id.username})"


    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = uuid.uuid4().hex[:8]
        super(Employee, self).save(*args, **kwargs)    
        

class Artist(models.Model):
    # Many-to-Many relationship with Department, allowing multiple departments per artist
    employee    = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name="artist_profile")
    departments = models.ManyToManyField(Department, related_name='artists', help_text="Departments asociated with Artist")
    dccapps     = models.ManyToManyField(DCCApp, blank=True, related_name="artists", help_text="DCC Apps the artist can use")
    created_at  = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at  = models.DateTimeField(auto_now=True, editable=False)

    def __str__(self):
        return f"Artist: {self.employee.employee_name}"
        # return f"Artist: {self.employee.employee_name} ({self.user.username})"


class Tech(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='tech_profile')
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    # ... other Tech-specific fields ...

    def __str__(self):
        return f"Tech: {self.employee.employee_name}"


class Production(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='production_profile')
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    # ... other Production-specific fields ...

    def __str__(self):
        return f"Production: {self.employee.employee_name}"


class HR(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='hr_profile')
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True, editable=False)
    # ... other HR-specific fields ...

    def __str__(self):
        return f"HR: {self.employee.employee_name}"