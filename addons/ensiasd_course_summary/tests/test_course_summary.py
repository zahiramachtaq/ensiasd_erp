# -*- coding: utf-8 -*-
from odoo.tests import tagged
from odoo.tests.common import TransactionCase

SAMPLE = (
    "La programmation Python repose sur des structures de contrôle et des structures "
    "de données. Les variables permettent de stocker des valeurs en mémoire. Les listes "
    "et les dictionnaires sont des collections très utilisées. Une boucle for permet de "
    "parcourir une séquence. Les fonctions permettent de réutiliser du code. La gestion "
    "des exceptions évite l'arrêt brutal du programme. Enfin, les modules organisent le "
    "code en unités réutilisables. Ce chapitre présente également les bonnes pratiques de "
    "nommage et de documentation du code."
)


@tagged("post_install", "-at_install")
class TestCourseSummary(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env["ir.config_parameter"].sudo().set_param("ensiasd.ai_provider", "mock")
        cls.course = cls.env["ensiasd.course"].create({
            "name": "Test — Programmation Python",
            "filiere": "GI",
            "semester": "S1",
            "source_text": SAMPLE,
        })

    def test_generate_summary_mock(self):
        action = self.course.action_generate_summary()
        self.assertEqual(self.course.state, "done")
        self.assertEqual(len(self.course.summary_ids), 1)
        summary = self.course.summary_ids
        self.assertEqual(summary.status, "done")
        self.assertEqual(summary.provider, "mock")
        self.assertTrue(summary.summary_text)
        self.assertIn("Résumé", summary.summary_text)
        self.assertEqual(action.get("res_model"), "ensiasd.course.summary")

    def test_generate_without_source_raises(self):
        course = self.env["ensiasd.course"].create({
            "name": "Cours vide",
            "filiere": "GI",
        })
        with self.assertRaises(Exception):
            course.action_generate_summary()

    def test_student_cannot_write(self):
        student_group = self.env.ref(
            "ensiasd_course_summary.group_ensiasd_student")
        user = self.env["res.users"].create({
            "name": "Etudiant Test",
            "login": "etudiant.test@ensiasd.ma",
            "group_ids": [(6, 0, [student_group.id])],
        })
        course_as_student = self.course.with_user(user)
        # Lecture autorisée si visible
        self.assertTrue(course_as_student.read(["name"]))
        # Écriture interdite
        with self.assertRaises(Exception):
            course_as_student.write({"name": "Modifié"})
