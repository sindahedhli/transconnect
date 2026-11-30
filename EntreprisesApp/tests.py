from rest_framework.test import APITestCase

from .models import Utilisateur, Entreprise


class JWTApiTests(APITestCase):
    """Cycle JWT : login -> Bearer -> refresh -> logout (blacklist)."""

    ENDPOINTS = ["entreprises", "vehicules", "expeditions", "offres"]

    def setUp(self):
        self.user = Utilisateur.objects.create_user(
            username="chargeur1", email="chargeur1@gmail.com", password="Pass12345!")
        Entreprise.objects.create(
            raison_sociale="ACME", matricule_fiscal="1234567/A/M/000", type_entreprise="chargeur",
            adresse="12 avenue Habib Bourguiba, Tunis", utilisateur=self.user)

    def login(self):
        r = self.client.post("/api/token/", {"username": "chargeur1", "password": "Pass12345!"}, format="json")
        self.assertEqual(r.status_code, 200)
        return r.data

    def test_sans_token_401(self):
        for ep in self.ENDPOINTS:
            self.assertEqual(self.client.get(f"/api/{ep}/").status_code, 401, ep)

    def test_racine_api_et_me_protegees(self):
        self.assertEqual(self.client.get("/api/me/").status_code, 401)
        tokens = self.login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        r = self.client.get("/api/me/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["user_id"], self.user.user_id)

    def test_login_logout_api(self):
        r = self.client.post("/api/login/", {"username": "chargeur1", "password": "Pass12345!"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["user"]["username"], "chargeur1")
        self.assertNotIn("password", r.data["user"])
        refresh = r.data["refresh"]
        # logout : refresh obligatoire, aucun Bearer nécessaire (usage navigateur)
        self.assertEqual(self.client.post("/api/logout/", {}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/logout/", {"refresh": refresh}, format="json").status_code, 200)
        # le refresh est révoqué : plus de renouvellement possible
        self.assertEqual(self.client.post("/api/token/refresh/", {"refresh": refresh}, format="json").status_code, 401)
        # rejouer le logout avec le même refresh -> 400
        self.assertEqual(self.client.post("/api/logout/", {"refresh": refresh}, format="json").status_code, 400)

    def test_boutons_login_logout_dans_api_navigable(self):
        r = self.client.get("/api/", HTTP_ACCEPT="text/html")
        self.assertContains(r, 'href="/api/login/"')
        r = self.client.get("/api/login/", HTTP_ACCEPT="text/html")
        self.assertContains(r, 'href="/api/logout/"', status_code=405)

    def test_racine_api_publique_avec_liens(self):
        r = self.client.get("/api/")
        self.assertEqual(r.status_code, 200)
        texte = str(r.data)
        for morceau in ("/api/login/", "/api/logout/", "/api/me/", "/api/expeditions/"):
            self.assertIn(morceau, texte)

    def test_login_renvoie_lien_logout(self):
        r = self.client.post("/api/login/", {"username": "chargeur1", "password": "Pass12345!"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.data["links"]["logout"].endswith("/api/logout/"))

    def test_mauvais_identifiants_401(self):
        r = self.client.post("/api/token/", {"username": "chargeur1", "password": "faux"}, format="json")
        self.assertEqual(r.status_code, 401)

    def test_token_invalide_401(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer abc.def.ghi")
        self.assertEqual(self.client.get("/api/expeditions/").status_code, 401)

    def test_avec_token_200(self):
        tokens = self.login()
        self.assertIn("access", tokens)
        self.assertIn("refresh", tokens)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        for ep in self.ENDPOINTS:
            self.assertEqual(self.client.get(f"/api/{ep}/").status_code, 200, ep)

    def test_refresh_verify_et_blacklist(self):
        tokens = self.login()
        r = self.client.post("/api/token/verify/", {"token": tokens["access"]}, format="json")
        self.assertEqual(r.status_code, 200)
        r = self.client.post("/api/token/refresh/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)
        nouveau_refresh = r.data["refresh"]          # ROTATE_REFRESH_TOKENS
        # l'ancien refresh est blacklisté après rotation
        r = self.client.post("/api/token/refresh/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(r.status_code, 401)
        # logout : le refresh courant est invalidé
        r = self.client.post("/api/token/blacklist/", {"refresh": nouveau_refresh}, format="json")
        self.assertEqual(r.status_code, 200)
        r = self.client.post("/api/token/refresh/", {"refresh": nouveau_refresh}, format="json")
        self.assertEqual(r.status_code, 401)

    def test_payload_user_id(self):
        import jwt
        tokens = self.login()
        payload = jwt.decode(tokens["access"], options={"verify_signature": False})
        self.assertEqual(payload["user_id"], self.user.user_id)
        self.assertEqual(payload["token_type"], "access")
        self.assertNotIn("password", payload)