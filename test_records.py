import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from records import connect, report, save, remove
from streamlit.testing.v1 import AppTest


class TestRecords(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        save(self.db, 1, "Asha", [100,100,39])

    def test_threshold(self):
        self.assertEqual(report(self.db).Status.iloc[0], "Review")
        save(self.db,1,"Asha",[40,40,40],True)
        self.assertEqual(report(self.db).Status.iloc[0],"Pass")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            save(self.db,1,"B",[0,0,0])

    def test_validation(self):
        for row in [(0,"A",[1,2,3]), (2," ",[1,2,3]), (3,"A",[-1,0,101]), (3,"A",[1,2])]:
            with self.assertRaises(ValueError):
                save(self.db,*row)

    def test_delete(self):
        self.assertEqual(remove(self.db,1),1)
        self.assertTrue(report(self.db).empty)

    def test_persistence(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"test.db"
            db = connect(path)
            save(db,3,"D'Souza",[90,80,70])
            db.close()
            db = connect(path)
            self.assertEqual(report(db).Average.iloc[0],80)
            db.close()

    def test_dashboard(self):
        app = AppTest.from_file("app.py",default_timeout=15).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value,"6")
        app.text_input[1].input("Demo")
        app.button[0].click().run()
        self.assertEqual(app.metric[0].value,"7")
        app.text_input[0].input("Demo").run()
        self.assertEqual(len(app.dataframe[0].value),1)
        app.radio[0].set_value("Edit").run()
        self.assertFalse(app.exception)
        app.radio[0].set_value("Delete").run()
        app.checkbox[0].check().run()
        app.button[0].click().run()
        self.assertEqual(app.metric[0].value,"6")
