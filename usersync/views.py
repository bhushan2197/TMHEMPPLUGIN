# usersync/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from . import services,serializers
import logging

logger = logging.getLogger(__name__)

@api_view(["POST"])
@permission_classes([AllowAny])  
def user_sync_webhook(request):
    """
    Accepts a JSON like:
    {
      "event": "user.created" | "user.updated" | "user.password_changed",
      "timestamp": "2025-11-11T10:30:00Z",
      "data": { ... }
    }
    """
    payload = request.data
    event = payload.get("event")
    data = payload.get("data")

    if not event or not data:
        return Response({"error": "event and data are required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        if event in ("user.created"):
            user = services.create_user(data)
            return Response({"status": "ok", "user_external_id": user.external_user_id})
        elif event in ("user.updated"):
            user = services.update_user(data)
            return Response({"status": "ok", "user_external_id": user.external_user_id})
        elif event in ("user.password_changed"): 
            user = services.updatepassword(data)
           
            return Response({"status": "ok", "user_external_id": user.external_user_id})
        else:
            return Response({"status": "ignored", "reason": "unknown event"}, status=status.HTTP_202_ACCEPTED)
    except ValueError as ex:
        logger.exception("Bad request")
        return Response({"error": str(ex)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as ex:
        logger.exception("Processing error")
        return Response({"error": "internal error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(["GET"])
@permission_classes([AllowAny])
def user_sync_webhookget(request, username):
    """
    Path parameter example:
        GET /user_sync_webhookget/<username>/
    """

    try:
        user = services.getUserByUsername(username)
        org_id, role = services._pick_org_and_role(user)
    except ValueError as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_404_NOT_FOUND
        )

    return Response({
        "status": "ok",
         "user_id": user.external_user_id,
         "username": user.username,
         "password" : user.password_hash,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "phone_number": user.phone_number,
          "role": role,
      "organization": org_id
    
        
    })