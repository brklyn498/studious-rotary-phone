from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from apps.accounts.models import User, BusinessProfile
from django.db.utils import IntegrityError

class BusinessProfileDoSTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        self.client = APIClient()
        self.url = reverse('business_profile')

    def test_dos_vulnerability_fixed(self):
        """
        Test that accessing business profile without verification returns 404
        and does not cause IntegrityError (DoS).
        """
        # Authenticate as User 1
        self.client.force_authenticate(user=self.user1)

        # User 1 requests profile -> Should get 404 (Not Found) instead of creating one
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(BusinessProfile.objects.filter(user=self.user1).exists())

        # Authenticate as User 2
        self.client.force_authenticate(user=self.user2)

        # User 2 requests profile -> Should get 404 (Not Found)
        try:
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        except IntegrityError:
            self.fail("DoS vulnerability still exists: IntegrityError raised")

        print("\n[SUCCESS] DoS vulnerability fixed. Users receive 404 instead of 500/Crash.")
