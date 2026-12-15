from django.contrib import admin

from .models import (Appointment, Doctor, Invoice, Patient, Prescription,
                     PrescriptionItem, UserProfile)


class PrescriptionItemInline(admin.TabularInline):
    model = PrescriptionItem
    extra = 1


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    inlines = [PrescriptionItemInline]


admin.site.register([Patient, Doctor, Appointment, Invoice, UserProfile])
