from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .services import InsightsService


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def weekly_insights(request):
    service = InsightsService(request.user)
    trend = service.get_weekly_trend()
    return Response({"trend": trend}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def monthly_insights(request):
    service = InsightsService(request.user)
    trend = service.get_monthly_trend()
    return Response({"trend": trend}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def trigger_insights(request):
    service = InsightsService(request.user)
    correlations = service.get_trigger_correlations()
    return Response({"correlations": correlations}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recommendations(request):
    service = InsightsService(request.user)
    recs = service.get_recommendations()
    return Response({"recommendations": recs}, status=status.HTTP_200_OK)
