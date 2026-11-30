from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError

from .models import RestaurantProfile, StaffMember


class StaffMemberForm(forms.ModelForm):
    # A plain "code" box. We never show or edit code_hash directly.
    code = forms.CharField(
        max_length=4,
        required=False,
        help_text='4 digits. Leave empty to keep the current code.',
    )

    class Meta:
        model = StaffMember
        fields = ('name', 'is_active')

    def clean(self):
        cleaned = super().clean()
        code = cleaned.get('code')
        if not code and not self.instance.pk:
            self.add_error('code', 'A new staff member needs a code.')
        elif code:
            try:
                self.instance.is_active = cleaned.get('is_active', True)
                self.instance.set_code(code)  # validates and hashes
            except ValidationError as error:
                self.add_error('code', error)
        return cleaned


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    form = StaffMemberForm
    list_display = ('name', 'is_active', 'created_by', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(RestaurantProfile)
class RestaurantProfileAdmin(admin.ModelAdmin):
    # Only one profile row: no "add" once it exists, and no delete.
    def has_add_permission(self, request):
        return not RestaurantProfile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
