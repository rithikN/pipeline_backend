from django.shortcuts import render


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

# Create your views here.

# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status

class BaseCreateAPIView(APIView):
    serializer_class = None
    model_class = None

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            instance = serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BaseViewModifyAPIView(APIView):
    serializer_class = None
    model_class = None

    def handle_exception(self, exc):
        """Override to handle validation errors more gracefully."""
        if isinstance(exc, serializers.ValidationError):
            return Response({'errors': exc.detail}, status=status.HTTP_400_BAD_REQUEST)
        return super().handle_exception(exc)

    def get(self, request, slug=None):
        if slug:
            instance = get_object_or_404(self.model_class, slug=slug)
            serializer = self.serializer_class(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            instances = self.model_class.objects.all()
            serializer = self.serializer_class(instances, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, slug):
        instance = get_object_or_404(self.model_class, slug=slug)
        serializer = self.serializer_class(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





class BaseViewModifyAPIView(APIView):
    serializer_class = None
    model_class = None

    def get(self, request, slug=None):
        """
        Retrieve details of an entity.
        If slug is provided, fetch specific instance. Otherwise, return all.
        """
        if slug:
            instance = get_object_or_404(self.model_class, slug=slug)
            serializer = self.serializer_class(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            instances = self.model_class.objects.all()
            serializer = self.serializer_class(instances, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, slug):
        """
        Modify details of a specific entity.
        """
        instance = get_object_or_404(self.model_class, slug=slug)
        serializer = self.serializer_class(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)