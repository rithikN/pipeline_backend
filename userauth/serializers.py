from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from django.contrib.auth.password_validation import validate_password
from django.shortcuts import get_object_or_404
from .models import Department, Employee, Artist, Tech, Production, HR, UserType



class DepartmentSerializer(serializers.ModelSerializer):
    """
    Serializer for Employee model, including User fields via a nested serializer.
    """
    # user = UserSerializer()  # Include User details

    class Meta:
        model = Department
        fields = ['name']
        
        read_only_fields = ['name']  # Prevent changes to slug or name

class EmployeeRegistrationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    # password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    # password2 = serializers.CharField(write_only=True, required=True)
    user_type           = serializers.ChoiceField(choices=['Artist', 'Tech', 'Production', 'HR'], required=True)
    
    # Additional fields for Employee model
    employee_name       = serializers.CharField(required=True)
    personal_email_id   = serializers.EmailField(required=True)
    contact_number      = serializers.CharField(required=True)
    blood_group         = serializers.CharField(required=False, allow_blank=True)
    birthday            = serializers.DateField(required=True)
    active_status       = serializers.BooleanField(default=True)
    emergency_contact   = serializers.CharField(required=True)
    local_address       = serializers.CharField(required=True)
    permanent_address   = serializers.CharField(required=True)
    bank_account_number = serializers.CharField(required=True)
    account_holder_name = serializers.CharField(required=True)
    ifsc                = serializers.CharField(required=True)
    branch              = serializers.CharField(required=True)
    date_of_joining     = serializers.DateField(required=True)
    aadhar              = serializers.CharField(required=True)
    pan                 = serializers.CharField(required=True)
    
    class Meta:
        model = User
        fields = ('email', 'user_type',
                  'employee_name', 'personal_email_id', 'contact_number', 'blood_group', 
                  'birthday', 'active_status', 'emergency_contact', 'local_address', 
                  'permanent_address', 'bank_account_number', 'account_holder_name', 
                  'ifsc', 'branch', 'date_of_joining', 'pan', 'aadhar')
        # fields = ('email', 'password', 'password2', 'user_type',
        #           'employee_name', 'personal_email_id', 'phone_number', 'blood_group', 
        #           'birthday', 'active_status', 'emergency_contact', 'local_address', 
        #           'permanent_address', 'bank_account_number', 'account_holder_name', 
        #           'ifsc', 'branch', 'date_of_joining')

    # def validate(self, attrs):
    #     if attrs['password'] != attrs['password2']:
    #         raise serializers.ValidationError({"password": "Password fields didn't match."})
    #     return attrs

    def create(self, validated_data):
        # Extract user fields
        # username = validated_data.pop('username')
        email = validated_data.get('email')
        password = validated_data.get('password', 'abc.123')
        
        # Extract employee-specific fields
        employee_data = {
            'employee_name'         : validated_data.get('employee_name'),
            'personal_email_id'     : validated_data.get('personal_email_id'),
            'contact_number'        : validated_data.get('contact_number'),
            'blood_group'           : validated_data.get('blood_group'),
            'birthday'              : validated_data.get('birthday'),
            'active_status'         : validated_data.get('active_status'),
            'emergency_contact'     : validated_data.get('emergency_contact'),
            'local_address'         : validated_data.get('local_address'),
            'permanent_address'     : validated_data.get('permanent_address'),
            'bank_account_number'   : validated_data.get('bank_account_number'),
            'account_holder_name'   : validated_data.pop('account_holder_name'),
            'ifsc'                  : validated_data.pop('ifsc'),
            'branch'                : validated_data.pop('branch'),
            'date_of_joining'       : validated_data.pop('date_of_joining'),
            # 'user_type': validated_data.get('user_type'),
            # 'aadhar' : validated_data.get('')
            'aadhar'                : validated_data.get('aadhar'),
            'pan'                   : validated_data.get('pan'),
            'employee_mail'         : email
        }

        # print("line 91")
        # print(employee_data)
         # Generate a unique username based on employee name
        employee_name = employee_data['employee_name']
        employee_username = self.generate_username(employee_name)

        # Create the User
        user_full_name = employee_name.split()
        first_name, last_name = user_full_name[0], user_full_name[-1]


        user = User.objects.create(username=employee_username, first_name=first_name, last_name=last_name, email=email)
        user.set_password(password)
        user.save()

        print("line 102", user)

        # Generate a unique username based on employee name
        # employee_name = employee_data['employee_name']
        # employee_username = self.generate_username(employee_name)
        # user.username = employee_username
        # user.save()

        # Create the Employee instance
        employee        = Employee.objects.create(user_id=user, **employee_data)
        user_type_found = UserType.objects.get(type_name=validated_data["user_type"].upper())
        # print("line 95", user_type)
        employee.user_type = user_type_found
        # employee.user_type = UserType.objects.get(type_name=employee_data["user_type"])
        employee.save()

        # Create a specific profile based on user_type
        user_type = validated_data['user_type']
        if user_type == 'Artist':
            Artist.objects.create(employee=employee)
        elif user_type == 'Tech':
            Tech.objects.create(employee=employee)
        elif user_type == 'Production':
            Production.objects.create(employee=employee)
        elif user_type == 'HR':
            HR.objects.create(employee=employee)

        return user

    def generate_username(self, full_name):
        # Generate a unique username based on the employee's full name
        name_parts = full_name.lower().split()
        username = ''.join(name_parts[:-1]) + '.' + name_parts[-1][0]  # e.g., "john.smith"
        
        # Ensure username is unique
        original_username = username
        count = 1
        while User.objects.filter(username=username).exists():
            username = f"{original_username}{count}"  # e.g., "john.smith1"
            count += 1
        
        return username



class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for nested User model.
    Includes fields like first_name, last_name, and email.
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']






class ValidateKitsuUserSerializer(serializers.Serializer):
    email = serializers.EmailField()
    print("line 161", email)
    def validate_email(self, value):
        print("line 159")
        emp = get_object_or_404(Employee, employee_mail=value)
        print("line 165")
        print(emp)
        if not hasattr(emp, "production_profile"):
             raise serializers.ValidationError("You do not have permission for this action. Please contact IT Team !")
        return value

# class ValidateKitsuTaskSerializer(serializers.Serializer):
#     kitsu_task_slug = serializers.SlugField()
#     print("line 161", kitsu_task_slug)
#     def validate_kitsu_task_slug(self, value):
#         print("line 159")
#         task = get_object_or_404(Task, kitsu_task_slug=value)
#         print("line 165")
#         print(task)
#         if not hasattr(emp, "production_profile"):
#              raise serializers.ValidationError("User does not have a production profile")
#         return value


       

class EmployeeSerializer(serializers.ModelSerializer):
    """
    Serializer for Employee model, including User fields via a nested serializer.
    """
    # user = UserSerializer()  # Include User details
    departments = serializers.SerializerMethodField()

    def get_departments(self, obj):
        # print("line 162", obj.artist_profile.departments.all())    
        if hasattr(obj, 'artist_profile'):
            # print("line 164", obj.artist_profile.departments.all()) 
            return [dept.name for dept in obj.artist_profile.departments.all()]
            # return DepartmentSerializer(obj.artist_profile.departments.all(), many=True).data

    class Meta:
        model  = Employee
        fields = ['slug', 'employee_name', 'personal_email_id', 'contact_number', 'active_status', 'employee_mail', 'departments']
        read_only_fields = ['slug', 'employee_name']  # Prevent changes to slug or name


class ArtistInfoSerializer(serializers.ModelSerializer):
    """
    Serializer for Artist model, including Employee fields via a nested serializer.
    """
    employee    = EmployeeSerializer()  # Include Employee details
    # departments = serializers.SerializerMethodField()
    
    class Meta:
        model = Artist
        fields = ['employee']


    # def get_departments(self, obj):

    #     return [department.name for department in obj.departments.all()]

    def update(self, instance, validated_data):
        """
        Handle updates for the Artist model and its related Employee and User models.
        """
        employee_data = validated_data.pop('employee', None)  # Extract Employee data
        user_data     = employee_data.pop('user', None) if employee_data else None

        # Update Artist fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # Update Employee fields if provided
        if employee_data:
            employee_instance = instance.employee
            for attr, value in employee_data.items():
                setattr(employee_instance, attr, value)
            employee_instance.save()

        # Update User fields if provided
        if user_data:
            user_instance = instance.employee.user
            for attr, value in user_data.items():
                setattr(user_instance, attr, value)
            user_instance.save()

        instance.save()  # Save the updated Artist instance
        return instances