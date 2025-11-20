# usersync/models.py
from django.db import models
import uuid
class User(models.Model):
    external_user_id = models.CharField(max_length=200,default=uuid.uuid4,)
    username = models.CharField(max_length=150, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    password_hash = models.CharField(max_length=255, null=True, blank=True)
    first_name = models.CharField(max_length=150, null=True, blank=True)
    last_name = models.CharField(max_length=150, null=True, blank=True)
    phone_number = models.CharField(max_length=50, null=True, blank=True)
    main_role = models.CharField(max_length=50, null=True, blank=True)  # doctor|staff|nurse|administrator
   
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.username} ({self.external_user_id})"


class Organization(models.Model):
    external_org_id = models.CharField(max_length=200, unique=True)
    name = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.external_org_id


class UserOrganization(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_orgs")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="org_users")
    role = models.CharField(max_length=50, null=True, blank=True)  # doctor | admin

    class Meta:
        unique_together = ("user", "organization", "role")


class Facility(models.Model):
    external_facility_id = models.CharField(max_length=200, unique=True)
    name = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.external_facility_id


class FacilityOrganization(models.Model):
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name="facility_orgs")
    external_fac_org_id = models.CharField(max_length=200)
    role = models.CharField(max_length=50, null=True, blank=True)  # doctor|nurse|staff|facility_admin

    class Meta:
        unique_together = ("facility", "external_fac_org_id")
