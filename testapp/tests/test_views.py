from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
from decimal import Decimal

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user) # Authenticate the client

    def test_get_endpoint(self):
        Calculation.objects.create(input1=Decimal('5.0'), input2=Decimal('3.0'), operation='add')
        Calculation.objects.create(input1=Decimal('10.0'), input2=Decimal('2.0'), operation='multiply')

        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        calculation = Calculation.objects.first()
        url = reverse('calculation-detail', args=[calculation.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['input1'], '5.0000000000')

        url = reverse('calculation-detail', args=[999])  # Non-existent ID
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"error": "Calculation not found"})


    def test_post_endpoint(self):
        url = reverse('calculation-list')
        data = {
            'input1': Decimal('5.0'),
            'input2': Decimal('3.0'),
            'operation': 'add'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, Decimal('8.0'))

        data = {
            'input1': Decimal('5.0'),
            'input2': Decimal('0.0'),
            'operation': 'divide'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Division by zero is not allowed.", response.data['non_field_errors'])

    def test_put_endpoint(self):
        calculation = Calculation.objects.create(input1=Decimal('5.0'), input2=Decimal('3.0'), operation='add')
        url = reverse('calculation-detail', args=[calculation.id])
        data = {
            'input1': Decimal('10.0'),
            'input2': Decimal('2.0'),
            'operation': 'multiply'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        calculation.refresh_from_db()
        self.assertEqual(calculation.input1, Decimal('10.0'))
        self.assertEqual(calculation.input2, Decimal('2.0'))
        self.assertEqual(calculation.operation, 'multiply')
        self.assertEqual(calculation.result, Decimal('20.0'))

        data = {
            'input1': Decimal('10.0'),
            'input2': Decimal('0.0'),
            'operation': 'divide'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Division by zero is not allowed.", response.data['non_field_errors'])

        url = reverse('calculation-detail', args=[999])
        data = {
            'input1': Decimal('10.0'),
            'input2': Decimal('2.0'),
            'operation': 'multiply'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"error": "Calculation not found"})


    def test_delete_endpoint(self):
        calculation = Calculation.objects.create(input1=Decimal('5.0'), input2=Decimal('3.0'), operation='add')
        url = reverse('calculation-detail', args=[calculation.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

        url = reverse('calculation-detail', args=[999])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"error": "Calculation not found"})