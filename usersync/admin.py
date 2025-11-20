# usersync/admin.py
from django.contrib import admin
from .models import User, Organization, UserOrganization, Facility, FacilityOrganization

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("external_user_id", "username", "email", "main_role", "phone_number", "updated_at")
    search_fields = ("external_user_id", "username", "email")


@admin.register(Organization)
class OrgAdmin(admin.ModelAdmin):
    list_display = ("external_org_id", "name")


@admin.register(UserOrganization)
class UserOrgAdmin(admin.ModelAdmin):
    list_display = ("user", "organization", "role")


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ("external_facility_id", "name")


@admin.register(FacilityOrganization)
class FacilityOrgAdmin(admin.ModelAdmin):
    list_display = ("facility", "external_fac_org_id", "role")
