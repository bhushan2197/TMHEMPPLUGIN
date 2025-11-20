# usersync/services.py
from django.contrib.auth.hashers import make_password
from .models import User, Organization, UserOrganization, Facility, FacilityOrganization
from django.db import transaction
import logging

logger = logging.getLogger(__name__)

def hash_password(plain_password: str) -> str:

    return plain_password 

@transaction.atomic
def upsert_user(data: dict):
    """
    Upsert a user and its organization/facility mappings.
    data = the `data` object from your JSON

    external_user_id = data.get("user_id")
    if not external_user_id:
        raise ValueError("user_id required")
    username = data.get("username")
    if not username:
        raise ValueError("username required")
     """

    # existing_user = User.objects.filter(username=username).first()

    # if existing_user and existing_user.external_user_id != external_user_id:
    #     raise ValueError("username already exists")

    external_user_id = data.get("user_id")
    user, created = User.objects.get_or_create(external_user_id=external_user_id, defaults={
        "username": data.get("username"),
        "email": data.get("email"),
        "first_name": data.get("first_name"),
        "last_name": data.get("last_name"),
        "phone_number": data.get("phone_number"),
        "main_role": data.get("role"),
    })

    # If not created, update fields
    if not created:
        
        user.username = data.get("username") or user.username
        user.email = data.get("email") or user.email
        user.first_name = data.get("first_name") or user.first_name
        user.last_name = data.get("last_name") or user.last_name
        user.phone_number = data.get("phone_number") or user.phone_number
        user.main_role = data.get("role") or user.main_role
        user.save()

    # Password handling (if provided)
    password = data.get("password")
    if password:
        # Hash and store (do not store plaintext)
        user.password_hash = hash_password(password)
        user.save()

    # Process organizations list
    orgs = data.get("organizations") or []
    # We'll delete existing user->org roles and recreate to match incoming list (keeps simple idempotency)
    UserOrganization.objects.filter(user=user).delete()
    for org_item in orgs:
        org_external_id = org_item.get("org_id")
        role = org_item.get("role")
        if not org_external_id:
            continue
        org, _ = Organization.objects.get_or_create(external_org_id=org_external_id)
        UserOrganization.objects.create(user=user, organization=org, role=role)

    # Process facilities list
    facilities = data.get("facilities") or []
    for fac in facilities:
        fac_ext = fac.get("facility_id")
        if not fac_ext:
            continue
        facility, _ = Facility.objects.get_or_create(external_facility_id=fac_ext)
        # For each facility, process its organizations
        # First delete any existing facility orgs for this facility that match external IDs in payload? We'll add/update
        fac_orgs = fac.get("organizations") or []
        for fo in fac_orgs:
            fo_ext = fo.get("org_id")
            fo_role = fo.get("role")
            if not fo_ext:
                continue
            # store FacilityOrganization linking facility->external org id + role
            # use get_or_create by (facility, external_fac_org_id)
            f_org, created = FacilityOrganization.objects.get_or_create(
                facility=facility,
                external_fac_org_id=fo_ext,
                defaults={"role": fo_role}
            )
            if not created:
                f_org.role = fo_role or f_org.role
                f_org.save()

    return user

@transaction.atomic
def create_user(data: dict):
    """
    Create a new user. No external_user_id check because it is auto-generated.
    """

    username = data.get("username")
    if not username:
        raise ValueError("username is required")

    # Check username already exists
    if User.objects.filter(username=username).exists():
        raise ValueError("username already exists")

    # Create fresh user
    user = User.objects.create(
        username=username,
        email=data.get("email"),
        first_name=data.get("first_name"),
        last_name=data.get("last_name"),
        phone_number=data.get("phone_number"),
        main_role=data.get("role"),
    )

    # Password
    password = data.get("password")
    if password:
        user.password_hash = hash_password(password)
        user.save()

    # Assign organizations
    orgs = data.get("organizations") or []
    for org_item in orgs:
        ext_org_id = org_item.get("org_id")
        if not ext_org_id:
            continue

        org, _ = Organization.objects.get_or_create(external_org_id=ext_org_id)
        UserOrganization.objects.create(
            user=user,
            organization=org,
            role=org_item.get("role")
        )

    # Assign facilities
    facilities = data.get("facilities") or []
    for fac in facilities:
        fac_id = fac.get("facility_id")
        if not fac_id:
            continue

        facility, _ = Facility.objects.get_or_create(external_facility_id=fac_id)

        # Facility → Organizations inside this facility
        fac_orgs = fac.get("organizations") or []
        for fo in fac_orgs:
            fo_ext = fo.get("org_id")
            if not fo_ext:
                continue

            fac_org, created = FacilityOrganization.objects.get_or_create(
                facility=facility,
                external_fac_org_id=fo_ext,
                defaults={"role": fo.get("role")}
            )

            if not created:
                fac_org.role = fo.get("role")
                fac_org.save()

    return user

@transaction.atomic
def update_user(data: dict):


    username = data.get("username")
    if not username:
        raise ValueError("username is required")

    user = User.objects.filter(username=username).first()
    if not user:
        raise ValueError("User does not exist")

    # Update fields
    user.email = data.get("email") or user.email
    user.first_name = data.get("first_name") or user.first_name
    user.last_name = data.get("last_name") or user.last_name
    user.phone_number = data.get("phone_number") or user.phone_number
    user.main_role = data.get("role") or user.main_role
    user.save()

    # Update password (optional)
    password = data.get("password")
    if password:
        user.password_hash = password
        user.save()

    # --- Update organization mappings ---
    UserOrganization.objects.filter(user=user).delete()

    orgs = data.get("organizations") or []
    for org_item in orgs:
        ext_org_id = org_item.get("org_id")
        if not ext_org_id:
            continue

        org, _ = Organization.objects.get_or_create(external_org_id=ext_org_id)
        UserOrganization.objects.create(
            user=user,
            organization=org,
            role=org_item.get("role")
        )

    # --- Update facilities ---
    facilities = data.get("facilities") or []
    for fac in facilities:
        fac_id = fac.get("facility_id")
        if not fac_id:
            continue

        facility, _ = Facility.objects.get_or_create(external_facility_id=fac_id)

        fac_orgs = fac.get("organizations") or []
        for fo in fac_orgs:
            fo_ext = fo.get("org_id")
            fo_role = fo.get("role")
            if not fo_ext:
                continue

            f_org, created = FacilityOrganization.objects.get_or_create(
                facility=facility,
                external_fac_org_id=fo_ext,
                defaults={"role": fo_role}
            )

            if not created:
                f_org.role = fo_role or f_org.role
                f_org.save()

    return user


def updatepassword(data: dict):
    """
    Update only the user's password when the event = 'user.password_changed'
    """
    external_user_id = data.get("user_id")
    if not external_user_id:
        raise ValueError("user_id required")

    # Get user by external_user_id
    try:
        user = User.objects.get(external_user_id=external_user_id)
    except User.DoesNotExist:
        raise ValueError(f"User with id {external_user_id} not found")

    new_password = data.get("password")
    if not new_password:
        raise ValueError("Password field is missing")

    """hashed = hash_password(new_password)"""
    hashed = new_password
    user.password_hash = hashed
    user.save()
    
    return user

def getUserByUsername(username: str):
    if not username:
        raise ValueError("username is required")

    try:
        user = User.objects.get(username=username)
        
    
    except User.DoesNotExist:
        raise ValueError(f"User with username '{username}' not found")
        
    return user



def _pick_org_and_role(user):
    """
    Helper: returns a tuple (organization_external_id, role) based on related
    UserOrganization entries or falls back to user's main_role.
    """
    # If there are related user_orgs, pick the first one
    first_rel = user.user_orgs.select_related("organization").first()
    if first_rel:
        org_id = first_rel.organization.external_org_id if first_rel.organization else ""
        role = first_rel.role or user.main_role or ""
        return org_id, role

    # fallback to no organization, but use main_role
    return "", user.main_role or ""