
from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'facility',
        'role',
        'phone_number',
        'created_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'facility__name',
    )

    list_filter = (
        'role',
        'facility',
    )
