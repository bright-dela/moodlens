from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import MoodCheckIn
from .serializers import MoodCheckInSerializer
from common.pagination import StandardResultsSetPagination


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def mood_list_create(request):
    if request.method == "GET":
        moods = MoodCheckIn.objects.filter(user=request.user)
        paginator = StandardResultsSetPagination()
        paginated_moods = paginator.paginate_queryset(moods, request)
        serializer = MoodCheckInSerializer(paginated_moods, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == "POST":
        serializer = MoodCheckInSerializer(
            data=request.data, context={"request": request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "DELETE"])
@permission_classes([IsAuthenticated])
def mood_detail_delete(request, pk):
    mood = get_object_or_404(MoodCheckIn, pk=pk, user=request.user)

    if request.method == "GET":
        serializer = MoodCheckInSerializer(mood)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == "DELETE":
        mood.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
