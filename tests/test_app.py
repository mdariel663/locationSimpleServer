import os
import unittest

os.environ['DATABASE_URL'] = 'sqlite://'

from app import app, db


class LocationApiTests(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        with app.app_context():
            db.drop_all()
            db.create_all()

    def test_post_location_and_get_saved_location(self):
        response = self.client.post('/api/location', json={
            'latitude': 40.7128,
            'longitude': -74.006,
            'androidId': 'device-1',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {'mensaje': 'Coordenadas agregadas correctamente'},
        )
        self.assertEqual(self.client.get('/api/location').get_json(), [{
            'latitude': 40.7128,
            'longitude': -74.006,
            'androidId': 'device-1',
        }])

    def test_post_rejects_missing_or_malformed_json(self):
        missing = self.client.post('/api/location', json={'latitude': 1})
        malformed = self.client.post(
            '/api/location',
            data='{invalid',
            content_type='application/json',
        )

        self.assertEqual(missing.status_code, 400)
        self.assertEqual(malformed.status_code, 400)

    def test_post_rejects_out_of_range_coordinates_and_invalid_id(self):
        for values in (
            {'latitude': 91, 'longitude': 0, 'androidId': 'device-1'},
            {'latitude': 0, 'longitude': float('nan'), 'androidId': 'device-1'},
            {'latitude': 10**1000, 'longitude': 0, 'androidId': 'device-1'},
            {'latitude': 0, 'longitude': 0, 'androidId': ''},
        ):
            with self.subTest(values=values):
                response = self.client.post('/api/location', json=values)
                self.assertEqual(response.status_code, 400)


if __name__ == '__main__':
    unittest.main()
