"""验证运行目录中的脚本结构、事件引用和界面文本。无需游戏或第三方包。"""

from pathlib import Path
from unittest import TestCase
import re

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod"
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|#[^\n]*|[{}]|[<>=!]+|[^\s{}<>=!#"]+')


class Block(dict):
    """保留同名 if、option、limit 等项的顺序，索引可取最后一项。"""

    def __init__(self, pairs):
        super().__init__(pairs)
        self.pairs = pairs

    def items(self):
        return iter(self.pairs)

    def all(self, key):
        return [v for k, v in self.pairs if k == key]


def parse(path):
    text = path.read_text(encoding="utf-8-sig")
    tokens = [s for s in TOKEN.findall(text) if not s.startswith("#")]

    def read(start):
        pairs = []
        i = start
        while i < len(tokens) and tokens[i] != "}":
            key = tokens[i]
            if key == "events" and tokens[i + 1 : i + 3] == ["=", "{"]:
                end = tokens.index("}", i + 3)
                pairs.append((key, tokens[i + 3 : end]))
                i = end + 1
                continue
            op, val = tokens[i + 1 : i + 3]
            if op not in ("=", ">", "<", ">=", "<="):
                raise ValueError(f"{path}: {tokens[i : i + 4]}")
            i += 3
            if val == "{":
                val, i = read(i)
            elif val == "}":
                raise ValueError(f"{path}: {key} 缺值")
            elif op != "=":
                val = op + val
            else:
                val = val.strip('"')
            pairs.append((key, val))
        if (i < len(tokens)) != bool(start):
            raise ValueError(f"{path}: 括号不匹配")
        return Block(pairs), i + 1

    return read(0)[0]


def walk(block):
    for key, val in block.items():
        yield key, val
        if isinstance(val, Block):
            yield from walk(val)


scripts = {p: parse(p) for p in MOD.rglob("*.txt")}


def entries(folder):
    for p, data in scripts.items():
        if p.parent.name == folder:
            yield from data.items()


class ModTest(TestCase):
    def test_events(self):
        events = {}
        for p, data in scripts.items():
            if p.parent.name != "events":
                continue
            for kind, value in data.items():
                if kind == "namespace":
                    continue
                self.assertIn(kind, ("country_event", "planet_event", "fleet_event"))
                key = value["id"]
                self.assertTrue(key.startswith(data["namespace"] + "."))
                self.assertNotIn(key, events)
                events[key] = kind
        hooks = {
            "on_monthly_pulse_country": "country_event",
            "on_entering_battle": "country_event",
            "on_planet_transfer": "planet_event",
            "on_planet_ownerless": "planet_event",
            "on_district_queued": "planet_event",
        }
        for key, value in entries("on_actions"):
            for event in value["events"]:
                self.assertEqual(events[event], hooks[key], event)
        for data in scripts.values():
            for key, val in walk(data):
                if key in ("country_event", "planet_event", "fleet_event"):
                    self.assertEqual(events[val["id"]], key)

    def test_scripted_calls(self):
        definitions = dict(entries("scripted_effects")) | dict(
            entries("scripted_triggers")
        )
        for data in scripts.values():
            for key, val in walk(data):
                if key.startswith("fc_") and (isinstance(val, str) or key not in data):
                    self.assertIn(key, definitions)
                    if isinstance(val, Block):
                        required = set(
                            re.findall(r"\$([A-Z]+)\$", str(definitions[key].pairs))
                        )
                        self.assertEqual(required, set(val), key)
                self.assertNotIn(
                    key,
                    (
                        "clear_country_flag",
                        "clear_fleet_flag",
                        "clear_star_flag",
                        "on_deactivated",
                        "monthly_income",
                        "upgrade_building",
                        "any_fleet",
                        "every_fleet",
                    ),
                )

    def test_localisation(self):
        keys = set()
        for path in MOD.rglob("*.yml"):
            self.assertTrue(path.read_bytes().startswith(b"\xef\xbb\xbf"))
            for key in re.findall(
                r"(?m)^\s*([\w.]+):\d*", path.read_text(encoding="utf-8-sig")
            ):
                if key == "l_simp_chinese":
                    continue
                self.assertNotIn(key, keys)
                keys.add(key)
        for folder, prefix in (
            ("edicts", "edict_"),
            ("decisions", ""),
            ("static_modifiers", ""),
        ):
            for key, _ in entries(folder):
                for suffix in ("", "_desc"):
                    self.assertIn(prefix + key + suffix, keys)
        for kind, data in entries("events"):
            if kind == "namespace" or "hide_window" in data:
                continue
            for key in [
                data["title"],
                data["desc"],
                *[opt["name"] for opt in data.all("option")],
            ]:
                self.assertIn(key, keys)

    def test_deployment(self):
        for _, data in entries("scripted_effects"):
            if not isinstance(data, Block):
                continue
            for _, block in walk(data):
                if isinstance(block, Block) and "fc_deploy_selected" in block:
                    self.assertEqual(
                        block["limit"]["fc_deployment_ready"],
                        block["fc_deploy_selected"],
                    )
        for key, data in entries("edicts"):
            if key.startswith("fc_edict_rapid_deploy_"):
                self.assertEqual(
                    data["allow"]["fc_deployment_ready"],
                    data["effect"]["fc_deploy_selected"],
                )
        for _, data in entries("events"):
            if isinstance(data, Block):
                for opt in data.all("option"):
                    if "fc_deploy_selected" in opt:
                        self.assertEqual(
                            opt["allow"]["fc_deployment_ready"],
                            opt["fc_deploy_selected"],
                        )

    def test_api(self):
        commands = {
            k for k, _ in entries("scripted_effects") if k.startswith("fc_ai_cmd_")
        }
        manual = (ROOT / "docs/AI_INTERFACE.md").read_text(encoding="utf-8")
        self.assertEqual(commands, set(re.findall(r"fc_ai_cmd_\w+", manual)))
        for file in (ROOT / "README.md", MOD / "README.md"):
            for link in re.findall(r"\]\(([^)#]+)", file.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((file.parent / link).exists(), link)

    def test_patrol_guards(self):
        effects = dict(entries("scripted_effects"))
        patrol = next(
            d
            for k, d in entries("events")
            if k == "country_event" and d["id"] == "fc_patrol.1"
        )
        filters = patrol["immediate"]["if"]["every_owned_fleet"]["limit"]
        self.assertEqual(filters["is_fleet_idle"], "yes")
        self.assertEqual(filters["has_auto_move_target"], "no")
        self.assertEqual(
            {item["has_fleet_flag"] for item in filters.all("NOT")},
            {"fc_patrol_sent", "fc_patrol_paused"},
        )
        self.assertEqual(patrol["immediate"]["else"]["fc_cancel_patrol"], "yes")
        steps = effects["fc_advance_patrol"].all("if")
        beacons = [step["root"]["random_owned_planet"]["limit"] for step in steps]
        self.assertEqual(
            [b["has_planet_flag"] for b in beacons],
            [f"fc_beacon_{i}@root" for i in (3, 1, 2, 3)],
        )
        self.assertTrue(all(b["fc_valid_waypoint"] == "yes" for b in beacons))
        self.assertTrue(
            all(
                step["limit"]["NOT"]["has_fleet_flag"] == "fc_patrol_sent"
                for step in steps[1:]
            )
        )
        self.assertNotIn(
            "clear_orders", [key for key, _ in walk(effects["fc_deploy_selected"])]
        )

    def test_reinforcement_guards(self):
        effects = dict(entries("scripted_effects"))
        event = next(
            d
            for k, d in entries("events")
            if k == "country_event" and d["id"] == "fc_reinforce.1"
        )
        limits = event["immediate"]["every_owned_fleet"]["else_if"]["limit"]
        base = limits["solar_system.starbase"]
        self.assertEqual(base["is_owned_by"], "root")
        self.assertEqual(base["controller"]["is_same_value"], "root")
        self.assertEqual(base["has_starbase_module"], "shipyard")
        self.assertEqual(limits["NOT"]["has_fleet_flag"], "fc_reinforced_recently")
        rules = effects["fc_reinforce_fleet"]
        self.assertEqual(len(rules.all("if")), 1)
        hulls = []
        for branch in [rules["if"], *rules.all("else_if")]:
            choice = branch["fc_replace_hull"]
            hulls.append(choice["HULL"])
            guard = branch["limit"]
            self.assertIn("count_used_naval_cap", guard)
            self.assertEqual(
                guard["owner"]["any_owned_design"]["is_ship_size"], choice["HULL"]
            )
            self.assertEqual(
                guard["owner"]["resource_stockpile_compare"]["value"],
                ">=" + choice["PRICE"],
            )
        self.assertEqual(
            hulls, ["battleship", "cruiser", "destroyer", "frigate", "corvette"]
        )
        recipient = effects["fc_replace_hull"]["owner"]["random_owned_design"][
            "event_target:fc_recipient"
        ]
        self.assertEqual(
            recipient["if"]["limit"]["check_variable"]["value"], "<trigger:num_ships"
        )
        self.assertEqual(recipient["if"]["owner"]["add_resource"]["alloys"], "-$PRICE$")

    def test_build_cooldown_and_history(self):
        effects = dict(entries("scripted_effects"))
        triggers = dict(entries("scripted_triggers"))
        events = {d["id"]: d for k, d in entries("events") if k != "namespace"}
        self.assertIn("fc_build_record_history", events["fc_build.1"]["immediate"])
        self.assertNotIn("fc_build_record_history", events["fc_build.2"]["immediate"])
        self.assertNotIn("fc_build_record_history", effects["fc_auto_build_cycle"])
        self.assertEqual(
            effects["fc_build_district"]["set_timed_planet_flag"]["days"], "1"
        )
        self.assertEqual(
            events["fc_planet.2"]["trigger"]["has_planet_flag"], "fc_build_pending"
        )
        self.assertEqual(
            events["fc_planet.2"]["immediate"]["set_timed_planet_flag"],
            {"flag": "fc_build_recent", "days": "360"},
        )
        expand = triggers["fc_planet_can_expand"]
        self.assertEqual(expand["is_occupied_flag"], "no")
        floor = expand["owner"]["resource_stockpile_compare"]["value"]
        warning = triggers["fc_empire_minerals_warn"]["OR"][
            "resource_stockpile_compare"
        ]["value"]
        self.assertLess(int(floor.removeprefix(">=")), int(warning.removeprefix("<")))
        self.assertEqual(
            effects["fc_smart_build_starbase"]["if"]["limit"]["count_starbase_modules"],
            {"include_being_constructed": "yes", "count": "0"},
        )

    def test_panel_matches_edicts(self):
        options = {
            option["name"]: option
            for kind, event in entries("events")
            if kind == "country_event" and event["id"].startswith("fc_panel.")
            for option in event.all("option")
        }
        for name, edict in entries("edicts"):
            if name == "fc_edict_panel":
                continue
            with self.subTest(edict=name):
                costs = edict["resources"]["cost"]
                key = (
                    name.replace("fc_edict_", "fc_panel_") if costs else "edict_" + name
                )
                option = options[key]
                self.assertEqual(option["trigger"].pairs, edict["potential"].pairs)
                self.assertEqual(
                    option.get("add_resource", {}),
                    {k: "-" + v for k, v in costs.items()},
                )
                allowed = option.get("allow", Block([]))
                self.assertEqual(
                    {
                        r["resource"]: r["value"]
                        for r in allowed.all("resource_stockpile_compare")
                    },
                    {k: ">=" + v for k, v in costs.items()},
                )
                self.assertEqual(
                    [
                        (k, v)
                        for k, v in allowed.items()
                        if k != "resource_stockpile_compare"
                    ],
                    edict.get("allow", Block([])).pairs,
                )
                self.assertEqual(
                    [
                        (k, v)
                        for k, v in option.items()
                        if k not in ("name", "trigger", "allow", "add_resource")
                    ],
                    edict["effect"].pairs,
                )
