from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

from .models import HealthRecord
from .logic import predict_risk


class PreventIQTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_register_page_loads(self):
        response = self.client.get('/register/')
        self.assertEqual(response.status_code, 200)

    def test_login_page_loads(self):
        response = self.client.get('/login/')
        self.assertEqual(response.status_code, 200)

    def test_home_requires_login(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)

    def test_login_and_open_home(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

    def test_create_health_record(self):
        self.client.login(username='testuser', password='testpass123')

        response = self.client.post('/', {
            'name': 'John',
            'age': 28,
            'weight': 72,
            'height': 175,
            'sleep_hours': 7,
            'exercise_days': 4,
            'stress_level': 3,
            'smoking': False,
            'family_history': False,
            'sugar_intake': 4,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(HealthRecord.objects.count(), 1)

    def test_history_page(self):
        self.client.login(username='testuser', password='testpass123')

        HealthRecord.objects.create(
            user=self.user,
            name='John',
            age=28,
            weight=72,
            height=175,
            sleep_hours=7,
            exercise_days=4,
            stress_level=3,
            smoking=False,
            family_history=False,
            sugar_intake=4,
            bmi=23.5,
            diabetes=20,
            bp=15,
            obesity=10
        )

        response = self.client.get('/history/')
        self.assertEqual(response.status_code, 200)

    def test_prediction_logic(self):
        class Dummy:
            age = 30
            weight = 75
            height = 175
            sleep_hours = 7
            exercise_days = 4
            stress_level = 3
            smoking = False
            family_history = False
            sugar_intake = 4

        result = predict_risk(Dummy())

        self.assertIn('bmi', result)
        self.assertIn('diabetes', result)
        self.assertIn('bp', result)
        self.assertIn('obesity', result)
        self.assertIn('explanations', result)