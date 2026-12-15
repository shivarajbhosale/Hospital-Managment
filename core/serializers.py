from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import serializers

from .models import Appointment, Doctor, Patient

User = get_user_model()


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = "__all__"


class DoctorSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Doctor
        fields = ["id", "user", "name", "specialization", "license_number", "phone",
                  "consultation_fee", "available_from", "available_to"]

    def get_name(self, obj):
        return obj.user.get_full_name() or obj.user.username


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.__str__", read_only=True)
    doctor_name = serializers.CharField(source="doctor.__str__", read_only=True)

    class Meta:
        model = Appointment
        fields = "__all__"

    def validate(self, data):
        date = data.get("date", getattr(self.instance, "date", None))
        if date and date < timezone.localdate() and not self.instance:
            raise serializers.ValidationError("Cannot book an appointment in the past.")

        # Run the model-level availability check
        candidate = Appointment(**{k: v for k, v in data.items()})
        try:
            candidate.clean()
        except DjangoValidationError as e:
            raise serializers.ValidationError(e.messages)

        # Double-booking check
        doctor = data.get("doctor", getattr(self.instance, "doctor", None))
        time = data.get("time", getattr(self.instance, "time", None))
        clash = Appointment.objects.filter(
            doctor=doctor, date=date, time=time, status=Appointment.Status.SCHEDULED
        )
        if self.instance:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise serializers.ValidationError("This doctor already has an appointment at that time.")
        return data


from .models import Invoice, Prescription, PrescriptionItem  # noqa: E402


class InvoiceSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.__str__", read_only=True)

    class Meta:
        model = Invoice
        fields = "__all__"
        read_only_fields = ["status", "paid_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value


class PrescriptionItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionItem
        fields = ["id", "medicine", "dosage", "frequency", "duration_days"]


class PrescriptionSerializer(serializers.ModelSerializer):
    items = PrescriptionItemSerializer(many=True)
    patient_name = serializers.CharField(source="patient.__str__", read_only=True)
    doctor_name = serializers.CharField(source="doctor.__str__", read_only=True)

    class Meta:
        model = Prescription
        fields = ["id", "patient", "patient_name", "doctor", "doctor_name", "appointment",
                  "diagnosis", "notes", "items", "created_at"]
        read_only_fields = ["doctor"]

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("Add at least one medicine.")
        return value

    def create(self, validated_data):
        items = validated_data.pop("items")
        prescription = Prescription.objects.create(**validated_data)
        PrescriptionItem.objects.bulk_create(
            [PrescriptionItem(prescription=prescription, **i) for i in items]
        )
        return prescription
