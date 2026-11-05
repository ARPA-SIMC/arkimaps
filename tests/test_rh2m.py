# from __future__ import annotations
from arkimapslib.unittest import recipe_tests, RecipeTestCase


@recipe_tests("rh2m", models=("IFS", "Cosmo"))
class RH2MMixin(RecipeTestCase):
    def test_dispatch(self) -> None:
        pantry_reftime = "2021_1_10_0_0_0"
        self.fill_pantry(
            expected=[
                f"{self.model_name}_2d_{pantry_reftime}+12.grib",
                f"{self.model_name}_t2m_{pantry_reftime}+12.grib",
            ]
        )

        # Check that the right input was selected
        cpdec3h = self.kitchen.pantry.inputs.get("rh2m")
        for i in cpdec3h:
            if i.spec.model == "erg5":
                self.assertEqual(i.__class__.__name__, "Source")
            else:
                self.assertEqual(i.__class__.__name__, "VG6DTransform")

        orders = self.make_orders()
        self.assertEqual(len(orders), 1)

        self.assertProcessLogEqual(
            [
                "rh2m:VG6DTransform:vg6d_transform --output-variable-list=B13003 -"
                f" {self.model_name}_rh2m_2021_1_10_0_0_0+12.grib",
            ]
        )

        self.assertRenders(orders[0])

        self.assertMgribArgsEqual(orders[0], cosmo={}, ifs={})


@recipe_tests("rh2m", models=("ERG5",))
class RH2MERG5Mixin(RecipeTestCase):
    def test_dispatch(self) -> None:
        self.fill_pantry(step=24)

        # Check that the right input was selected
        cpdec3h = self.kitchen.pantry.inputs.get("rh2m")
        for i in cpdec3h:
            if i.spec.model == "erg5":
                self.assertEqual(i.__class__.__name__, "Source")
            else:
                self.assertEqual(i.__class__.__name__, "VG6DTransform")

        orders = self.make_orders()
        self.assertEqual(len(orders), 1)

        self.assertEqual(self.kitchen.pantry.process_log, [])

        self.assertRenders(orders[0], step=0)

        self.assertMgribArgsEqual(orders[0], erg5={})
