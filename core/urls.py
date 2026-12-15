from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (AppointmentViewSet, DoctorViewSet, InvoiceViewSet, PatientViewSet,
                    PrescriptionViewSet, me)

router = DefaultRouter()
router.register("patients", PatientViewSet)
router.register("doctors", DoctorViewSet)
router.register("appointments", AppointmentViewSet, basename="appointment")
router.register("invoices", InvoiceViewSet)
router.register("prescriptions", PrescriptionViewSet, basename="prescription")

urlpatterns = [
    path("auth/token/", TokenObtainPairView.as_view()),
    path("auth/refresh/", TokenRefreshView.as_view()),
    path("auth/me/", me),
    path("", include(router.urls)),
]
