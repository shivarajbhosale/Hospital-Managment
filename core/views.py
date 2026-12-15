from django.http import HttpResponse
from django.utils import timezone
from rest_framework import filters, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Appointment, Doctor, Invoice, Patient, Prescription
from .pdf import invoice_pdf, prescription_pdf
from .permissions import ADMIN, ALL_ROLES, DOCTOR, RECEPTIONIST, RolePermission, get_role
from .serializers import (AppointmentSerializer, DoctorSerializer, InvoiceSerializer,
                          PatientSerializer, PrescriptionSerializer)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    u = request.user
    return Response({"id": u.id, "username": u.username,
                     "name": u.get_full_name() or u.username, "role": get_role(u)})


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [RolePermission]
    read_roles = ALL_ROLES
    write_roles = [ADMIN, RECEPTIONIST]
    filter_backends = [filters.SearchFilter]
    search_fields = ["first_name", "last_name", "phone", "email"]


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.select_related("user")
    serializer_class = DoctorSerializer
    permission_classes = [RolePermission]
    read_roles = ALL_ROLES
    write_roles = [ADMIN]
    filter_backends = [filters.SearchFilter]
    search_fields = ["specialization", "user__first_name", "user__last_name"]


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [RolePermission]
    read_roles = ALL_ROLES
    write_roles = ALL_ROLES

    def get_queryset(self):
        qs = Appointment.objects.select_related("patient", "doctor__user")
        if get_role(self.request.user) == DOCTOR:      # doctors only see their own
            qs = qs.filter(doctor__user=self.request.user)
        p = self.request.query_params
        for param, lookup in [("doctor", "doctor_id"), ("patient", "patient_id"),
                              ("date", "date"), ("status", "status")]:
            if p.get(param):
                qs = qs.filter(**{lookup: p[param]})
        return qs

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        appt = self.get_object()
        appt.status = Appointment.Status.CANCELLED
        appt.save(update_fields=["status"])
        return Response(self.get_serializer(appt).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        appt = self.get_object()
        appt.status = Appointment.Status.COMPLETED
        appt.notes = request.data.get("notes", appt.notes)
        appt.save(update_fields=["status", "notes"])
        return Response(self.get_serializer(appt).data)


class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.select_related("patient")
    serializer_class = InvoiceSerializer
    permission_classes = [RolePermission]
    read_roles = [ADMIN, RECEPTIONIST]
    write_roles = [ADMIN, RECEPTIONIST]
    filter_backends = [filters.SearchFilter]
    search_fields = ["patient__first_name", "patient__last_name", "description"]

    @action(detail=True, methods=["post"])
    def pay(self, request, pk=None):
        inv = self.get_object()
        if inv.status != Invoice.Status.PENDING:
            raise ValidationError("Only pending invoices can be paid.")
        inv.status = Invoice.Status.PAID
        inv.paid_at = timezone.now()
        inv.save(update_fields=["status", "paid_at"])
        return Response(self.get_serializer(inv).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        inv = self.get_object()
        if inv.status == Invoice.Status.PAID:
            raise ValidationError("A paid invoice cannot be cancelled.")
        inv.status = Invoice.Status.CANCELLED
        inv.save(update_fields=["status"])
        return Response(self.get_serializer(inv).data)


    @action(detail=True, methods=["get"])
    def pdf(self, request, pk=None):
        inv = self.get_object()
        resp = HttpResponse(invoice_pdf(inv), content_type="application/pdf")
        resp["Content-Disposition"] = f'attachment; filename="invoice-{inv.pk}.pdf"'
        return resp


class PrescriptionViewSet(viewsets.ModelViewSet):
    serializer_class = PrescriptionSerializer
    permission_classes = [RolePermission]
    read_roles = [ADMIN, DOCTOR]
    write_roles = [DOCTOR]

    def get_queryset(self):
        qs = Prescription.objects.select_related("patient", "doctor__user").prefetch_related("items")
        if get_role(self.request.user) == DOCTOR:
            qs = qs.filter(doctor__user=self.request.user)
        if self.request.query_params.get("patient"):
            qs = qs.filter(patient_id=self.request.query_params["patient"])
        return qs

    def perform_create(self, serializer):
        doctor = getattr(self.request.user, "doctor_profile", None)
        if doctor is None:
            raise ValidationError("Your user has no doctor profile.")
        serializer.save(doctor=doctor)

    @action(detail=True, methods=["get"])
    def pdf(self, request, pk=None):
        rx = self.get_object()
        resp = HttpResponse(prescription_pdf(rx), content_type="application/pdf")
        resp["Content-Disposition"] = f'attachment; filename="prescription-{rx.pk}.pdf"'
        return resp
