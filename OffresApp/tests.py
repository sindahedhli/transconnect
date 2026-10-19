from decimal import Decimal
from unittest import mock

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from EntreprisesApp.models import Entreprise, Utilisateur
from ExpeditionsApp.models import Expedition
from OffresApp.models import Offre
from VehiculesApp.models import Vehicule

N = {'i': 0}


def make_entreprise(type_, adresse="12 avenue Habib Bourguiba, Tunis"):
    N['i'] += 1
    u = Utilisateur.objects.create_user(username=f"u{N['i']}", email=f"u{N['i']}@gmail.com",
                                        password="x", role=type_)
    return Entreprise.objects.create(raison_sociale=f"E{N['i']}", adresse=adresse,
                                     matricule_fiscal=f"{1000000 + N['i']}AAM000",
                                     type_entreprise=type_, gerant=u)


def make_vehicule(ent, type_='fourgon', cap=10000, dispo=True):
    N['i'] += 1
    return Vehicule.objects.create(immatriculation=f"TN{N['i']}", type_vehicule=type_,
                                   capacite_kg=cap, disponible=dispo, entreprise=ent)


def make_exp(ent, poids='500'):
    return Expedition.objects.create(ville_depart="Tunis", ville_arrivee="Sfax",
                                     poids_kg=Decimal(poids), date_souhaitee="2026-12-01",
                                     description="x", entreprise=ent)


class UtilisateurTests(TestCase):
    def test_user_id_format_et_compteur(self):
        a = Utilisateur.objects.create_user(username="a", email="a@gmail.com", password="x", role="chargeur")
        b = Utilisateur.objects.create_user(username="b", email="b@gmail.com", password="x", role="chargeur")
        yy = timezone.now().strftime('%y')
        self.assertEqual(a.user_id, f"{yy}user00")
        self.assertEqual(b.user_id, f"{yy}user01")

    def test_user_id_stable_a_la_resauvegarde(self):
        a = Utilisateur.objects.create_user(username="a", email="a@gmail.com", password="x", role="chargeur")
        old = a.user_id
        a.first_name = "Z"
        a.save()
        self.assertEqual(a.user_id, old)
        self.assertEqual(Utilisateur.objects.count(), 1)

    def test_compteur_remis_a_zero_chaque_annee(self):
        Utilisateur.objects.create_user(username="a", email="a@gmail.com", password="x", role="chargeur")
        futur = timezone.now().replace(year=2027)
        with mock.patch('EntreprisesApp.models.timezone.now', return_value=futur):
            c = Utilisateur.objects.create_user(username="c", email="c@gmail.com", password="x", role="chargeur")
        self.assertEqual(c.user_id, "27user00")

    def test_limite_100(self):
        yy = timezone.now().strftime('%y')
        Utilisateur.objects.bulk_create([
            Utilisateur(user_id=f"{yy}user{i:02d}", username=f"x{i}", email=f"x{i}@gmail.com", role="chargeur")
            for i in range(100)])
        with self.assertRaises(ValidationError):
            Utilisateur.objects.create_user(username="z", email="z@gmail.com", password="x", role="chargeur")

    def test_email_hors_gmail_refuse(self):
        with self.assertRaises(ValidationError):
            Utilisateur.objects.create_user(username="a", email="a@yahoo.com", password="x", role="chargeur")
        with self.assertRaises(ValidationError):
            Utilisateur.objects.create_user(username="a", email="a@notgmail.com", password="x", role="chargeur")


class EntrepriseTests(TestCase):
    def setUp(self):
        self.u = Utilisateur.objects.create_user(username="a", email="a@gmail.com", password="x", role="chargeur")

    def mk(self, **kw):
        d = dict(raison_sociale="R", adresse="x" * 20, matricule_fiscal="1234567AAM000",
                 type_entreprise="chargeur", gerant=self.u)
        d.update(kw)
        return Entreprise(**d)

    def test_matricule_formats_acceptes_et_normalises(self):
        for raw in ["1234567AAM000", "1234567/A/A/M/000", "1234567-a-a-m-000", "1234567 A A M 000"]:
            Entreprise.objects.all().delete()
            e = self.mk(matricule_fiscal=raw)
            e.save()
            self.assertEqual(e.matricule_fiscal, "1234567AAM000")

    def test_matricule_invalide(self):
        for bad in ["123456AAM000", "1234567AXM000", "1234567AAZ000", "1234567AAM00", "ABCDEFGAAM000"]:
            with self.assertRaises(ValidationError, msg=bad):
                self.mk(matricule_fiscal=bad).save()

    def test_doublon_matricule_via_separateurs(self):
        self.mk().save()
        u2 = Utilisateur.objects.create_user(username="b", email="b@gmail.com", password="x", role="chargeur")
        with self.assertRaises(ValidationError):
            self.mk(matricule_fiscal="1234567/A/A/M/000", gerant=u2).save()

    def test_adresse_min_20(self):
        with self.assertRaises(ValidationError):
            self.mk(adresse="x" * 19).save()
        self.mk(adresse="x" * 20).save()

    def test_type_entreprise_invalide(self):
        with self.assertRaises(ValidationError):
            self.mk(type_entreprise="autre").save()


class VehiculeTests(TestCase):
    def test_capacite_nulle_refusee(self):
        t = make_entreprise('transporteur')
        with self.assertRaises(ValidationError):
            Vehicule(immatriculation="A", type_vehicule="fourgon", capacite_kg=0, entreprise=t).save()

    def test_entreprise_doit_etre_transporteur(self):
        c = make_entreprise('chargeur')
        with self.assertRaises(ValidationError):
            make_vehicule(c)


class ExpeditionTests(TestCase):
    def test_reference_format_et_compteur(self):
        c = make_entreprise('chargeur')
        yy = timezone.now().strftime('%y')
        self.assertEqual(make_exp(c).reference, f"EXP-{yy}-00001")
        self.assertEqual(make_exp(c).reference, f"EXP-{yy}-00002")

    def test_reference_reset_annuel(self):
        c = make_entreprise('chargeur')
        make_exp(c)
        futur = timezone.now().replace(year=2027)
        with mock.patch('ExpeditionsApp.models.timezone.now', return_value=futur):
            self.assertEqual(make_exp(c).reference, "EXP-27-00001")

    def test_reference_stable_a_la_resauvegarde(self):
        c = make_entreprise('chargeur')
        e = make_exp(c)
        ref = e.reference
        e.description = "y"
        e.save()
        self.assertEqual(e.reference, ref)

    def test_limite_99999(self):
        c = make_entreprise('chargeur')
        yy = timezone.now().strftime('%y')
        e = make_exp(c)
        Expedition.objects.filter(pk=e.pk).update(reference=f"EXP-{yy}-99999")
        with self.assertRaises(ValidationError):
            make_exp(c)

    def test_poids_nul_refuse(self):
        c = make_entreprise('chargeur')
        for p in ['0', '-5']:
            with self.assertRaises(ValidationError):
                make_exp(c, p)

    def test_entreprise_doit_etre_chargeur(self):
        t = make_entreprise('transporteur')
        with self.assertRaises(ValidationError):
            make_exp(t)


class OffreTests(TestCase):
    def setUp(self):
        self.c = make_entreprise('chargeur')
        self.t = make_entreprise('transporteur')
        self.v = make_vehicule(self.t)
        self.exp = make_exp(self.c)

    def offre(self, **kw):
        d = dict(prix=Decimal('100'), delai_jours=2, expedition=self.exp, transporteur=self.t, vehicule=self.v)
        d.update(kw)
        return Offre.objects.create(**d)

    def test_offre_valide(self):
        self.assertEqual(self.offre().statut, 'proposee')

    def test_prix_et_delai(self):
        for kw in [dict(prix=Decimal('0')), dict(prix=Decimal('-1')), dict(delai_jours=0)]:
            with self.assertRaises(ValidationError):
                self.offre(**kw)

    def test_r1_transporteur_only(self):
        with self.assertRaises(ValidationError):
            self.offre(transporteur=self.c)

    def test_r2_vehicule_meme_entreprise(self):
        autre = make_vehicule(make_entreprise('transporteur'))
        with self.assertRaises(ValidationError):
            self.offre(vehicule=autre)

    def test_r3_expedition_publiee_only(self):
        for s in ['attribuee', 'en_cours', 'livree', 'annulee']:
            self.exp.statut = s
            self.exp.save()
            with self.assertRaises(ValidationError, msg=s):
                self.offre()

    def test_r4_pas_deux_proposees(self):
        self.offre()
        with self.assertRaises(ValidationError):
            self.offre()

    def test_r4_ok_apres_retrait_ou_autre_transporteur(self):
        o = self.offre()
        o.statut = 'retiree'
        o.save()
        self.offre()  # nouvelle offre possible
        t2 = make_entreprise('transporteur')
        self.offre(transporteur=t2, vehicule=make_vehicule(t2))

    def test_r4_contrainte_db(self):
        self.offre()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Offre.objects.bulk_create([Offre(prix=1, delai_jours=1, expedition=self.exp, transporteur=self.t, vehicule=self.v)])

    def test_r5_cascade(self):
        t2, t3 = make_entreprise('transporteur'), make_entreprise('transporteur')
        o1 = self.offre()
        o2 = self.offre(transporteur=t2, vehicule=make_vehicule(t2))
        o3 = self.offre(transporteur=t3, vehicule=make_vehicule(t3))
        o3.statut = 'retiree'
        o3.save()
        o1.statut = 'acceptee'
        o1.save()
        for o in (o1, o2, o3):
            o.refresh_from_db()
        self.exp.refresh_from_db()
        self.assertEqual(self.exp.statut, 'attribuee')
        self.assertEqual((o1.statut, o2.statut, o3.statut), ('acceptee', 'refusee', 'retiree'))

    def test_r5_resauvegarde_offre_acceptee_sans_erreur(self):
        o = self.offre()
        o.statut = 'acceptee'
        o.save()
        o.delai_jours = 5
        o.save()  # ne doit pas être bloqué par la règle 3 (expédition déjà attribuée)

    def test_acceptation_impossible_si_expedition_non_publiee(self):
        o = self.offre()
        Expedition.objects.filter(pk=self.exp.pk).update(statut='annulee')
        o.expedition.refresh_from_db()
        o.statut = 'acceptee'
        with self.assertRaises(ValidationError):
            o.save()

    def test_r6_vehicule_indisponible(self):
        v = make_vehicule(self.t, dispo=False)
        with self.assertRaises(ValidationError):
            self.offre(vehicule=v)

    def test_r6_ne_bloque_pas_les_mises_a_jour(self):
        o = self.offre()
        self.v.disponible = False
        self.v.save()
        o.refresh_from_db()
        o.statut = 'acceptee'
        o.save()

    def test_r7_compatibilite_poids(self):
        cas = [('camionnette', 1500, '1500', True), ('camionnette', 5000, '1501', False),
               ('fourgon', 5000, '3500', True), ('fourgon', 5000, '3501', False),
               ('camion_porteur', 30000, '19000', True), ('camion_porteur', 30000, '19001', False),
               ('semi_remorque', 30000, '26000', True), ('semi_remorque', 30000, '26001', False),
               ('semi_remorque', 5000, '5001', False),
               ('camion_porteur', 30000, '3499', False), ('camion_porteur', 30000, '3500', True),
               ('semi_remorque', 30000, '18999', False)]  # capacité réelle < poids
        for type_, cap, poids, ok in cas:
            t = make_entreprise('transporteur')
            v = make_vehicule(t, type_, cap)
            e = make_exp(self.c, poids)
            if ok:
                Offre.objects.create(prix=1, delai_jours=1, expedition=e, transporteur=t, vehicule=v)
            else:
                with self.assertRaises(ValidationError, msg=(type_, poids)):
                    Offre.objects.create(prix=1, delai_jours=1, expedition=e, transporteur=t, vehicule=v)

    def test_vehicule_supprime_offre_supprimee_cascade(self):
        o = self.offre()
        self.v.delete()
        self.assertFalse(Offre.objects.filter(pk=o.pk).exists())

    def test_date_proposition_figee(self):
        o = self.offre()
        d = o.date_proposition
        Offre.objects.filter(pk=o.pk).update(date_proposition="2020-01-01")
        o.refresh_from_db()
        o.delai_jours = 9
        o.save()
        o.refresh_from_db()
        self.assertEqual(str(o.date_proposition), "2020-01-01")
        self.assertNotEqual(d.isoformat(), "2020-01-01")