# from __future__ import annotations
import tempfile
from pathlib import Path
from unittest import TestCase

from arkimapslib import pantry
from arkimapslib.kitchen import ArkimetEmptyKitchen, Kitchen
from arkimapslib.unittest import Workdir, system_definitions


class TestEmptyKitchen(TestCase):
    def test_load_recipes(self) -> None:
        with Workdir() as workdir:
            workdir.add_yaml_file("test.yaml", {"recipe": []})
            workdir.add_yaml_file("test/test.yaml", {"recipe": []})
            kitchen = workdir.as_kitchen()

        r = kitchen.defs.recipes.get("test")
        self.assertEqual(r.name, "test")
        self.assertEqual(r.defined_in, "test.yaml")
        r = kitchen.defs.recipes.get("test/test")
        self.assertEqual(r.name, "test/test")
        self.assertEqual(r.defined_in, "test/test.yaml")

    def test_warn_about_ignored_recipe_files(self) -> None:
        with Workdir() as workdir:
            for filename in (
                "valid.yaml",
                "nested/typo.yml",
                "unknown.txt",
                "valid.md",
                "static/maps/layer.shp",
                ".DS_Store",
                ".git/HEAD",
            ):
                workdir.add_yaml_file(filename, {"recipe": []})
            with self.assertLogs("arkimaps.definitions", level="WARNING") as messages:
                kitchen = workdir.as_kitchen()

            self.assertEqual([recipe.name for recipe in kitchen.defs.recipes], ["valid"])
            self.assertCountEqual(
                [record.getMessage() for record in messages.records],
                [
                    f"{workdir.path / name}: ignoring file; recipe files must end in .yaml"
                    for name in ("nested/typo.yml", "unknown.txt")
                ],
            )

    def test_document_recipes(self) -> None:
        # Just generate documentation for all shipped recipes, to make sure
        # nothing raises exceptions
        definitions = system_definitions()
        kitchen = Kitchen(definitions=definitions)
        kitchen.pantry = pantry.EmptyPantry(inputs=definitions.inputs)
        default_flavour = kitchen.defs.flavours["default"]
        with tempfile.TemporaryDirectory() as workdir:
            kitchen.document_recipes(default_flavour, workdir)


class TestArkimetEmptyKitchen(TestCase):
    def test_merged_arki_query(self) -> None:
        definitions = system_definitions()
        kitchen = ArkimetEmptyKitchen(definitions=definitions)
        default_flavour = kitchen.defs.flavours["default"]
        merged = kitchen.get_merged_arki_query([default_flavour])
        self.assertIsNotNone(merged)
