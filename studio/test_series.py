"""Validate the public plan without Blender. Exercise actual imports if bpy is installed."""

import importlib.util
import unittest

import batch
import render


class SeriesTests(unittest.TestCase):
    def test_order_and_assets(self):
        plan = list(batch.TOPICS.values())
        self.assertEqual(
            [t["bank"] for t in plan[:16]],
            [9, 10, 11, 12, 13, 15, 16, 5, 4, 2, 17, 3, 21, 24, 26, 25],
        )
        for topic in plan:
            with self.subTest(topic=topic["slug"]):
                batch.validate(topic)
                for scene in topic["scenes"]:
                    self.assertTrue(
                        (render.ROOT / "series/previews" / (scene + ".jpg")).is_file()
                    )
                if topic["slug"] != "kakhovka":
                    self.assertEqual(topic["scenes"][0], "topic_" + topic["slug"])
                    self.assertEqual(render.read(topic["scenes"][0])["frames"], [1, 96])

    def test_reuse(self):
        self.assertEqual(batch.TOPICS[10]["scenes"], ["flood", "shore", "pour"])

    @unittest.skipUnless(importlib.util.find_spec("bpy"), "requires bpy")
    def test_collection_imports(self):
        import bpy
        from mathutils import Vector

        for name, asset in render.CAT.items():
            if not name.startswith("prop_"):
                continue
            with self.subTest(asset=name):
                bpy.ops.wm.read_factory_settings(use_empty=True)
                render.prop({"asset": name, "height": 1.0, "at": [0, 0, 0]})
                bpy.context.view_layer.update()
                objs = bpy.context.scene.objects
                self.assertFalse(any(o.type in {"CAMERA", "LIGHT"} for o in objs))
                self.assertIsNotNone(
                    bpy.data.collections[asset["collection"]].asset_data
                )
                heights = [
                    (o.matrix_world @ Vector(v)).z
                    for o in objs
                    if o.type == "MESH"
                    for v in o.bound_box
                ]
                self.assertAlmostEqual(min(heights), 0, places=4)
                self.assertAlmostEqual(max(heights), 1, places=4)


class EditTests(unittest.TestCase):
    def test_timeline(self):
        import roughcut

        name, spans = roughcut.timeline(1)
        self.assertEqual(name, "timeline")
        self.assertEqual(len(spans), 7)
        self.assertEqual(sum(end - start + 1 for _, start, end in spans), 936)
        with self.assertRaisesRegex(ValueError, "A3, A4, A5, A7"):
            roughcut.timeline(10)

    def test_editorial_export(self):
        import csv

        import episode
        import offsets

        pages = offsets.export()
        for path, text in pages.items():
            self.assertEqual(path.read_text(encoding="utf-8"), text, str(path))
        entries = list(csv.DictReader(pages[offsets.CSV].splitlines()))
        for topic in batch.TOPICS.values():
            shots = episode.load(
                render.ROOT.parent / "production" / topic["slug"] / "episode.json"
            )
            rows = [r for r in entries if r["slug"] == topic["slug"]]
            self.assertEqual([r["shot"] for r in rows], list(shots))
            for row in rows:
                a, b = shots[row["shot"]]["range"]
                self.assertEqual(
                    [int(row[k]) for k in ("in_frame", "out_frame")], [a * 24, b * 24]
                )
                self.assertTrue(row["voice"] and row["caption"])
