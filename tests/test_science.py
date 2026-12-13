"""解释科研派工脚本用到的有限指令。随机项取首个匹配，计时由用例模拟，不能代替游戏运行。"""

from unittest import TestCase
from test_mod import MOD, parse

defs = {}
for path in MOD.rglob("fc_science*.txt"):
    defs.update(parse(path))
event = defs["country_event"]


def obj(**kw):
    return dict(flags=set(), **kw)


def scientist(**kwargs):
    return obj(
        **(
            dict(
                leader_class="scientist",
                is_idle="yes",
                is_hidden="no",
                is_councilor="no",
                is_heir="no",
                is_ruler="no",
                is_event_leader="no",
            )
            | kwargs
        )
    )


def system():
    s = obj(fleet_in_system=[], is_surveyed="no", neighbor_system=[], accessible=True)
    s["star"] = obj(solar_system=s)
    return s


def debris(**ships):
    return obj(
        must_research="no", must_scavenge="no", ships=ships, solar_system=system()
    )


def ship(staffed=True, **kw):
    return obj(
        **(
            dict(
                is_ship_class="shipclass_science_ship",
                is_controlled_by="root",
                is_leased="no",
                is_fleet_idle="yes",
                is_mobile="yes",
                is_disabled="no",
                is_in_combat="no",
                is_being_repaired="no",
                is_upgrading="no",
                has_auto_move_target="no",
                has_fleet_order=None,
                solar_system=system(),
                leader=scientist(is_idle="no") if staffed else None,
                orders=[],
            )
            | kw
        )
    )


def setup(*ships, staff=False, unity=400):
    global root, targets
    targets = {}
    root = obj(
        owned_fleet=ships,
        available_debris=[],
        owned_leader=[s["leader"] for s in ships if s["leader"]],
        pool_leader=[],
        is_ai="no",
        unity=unity,
    )
    root["flags"].add("fc_science_active")
    if staff:
        root["flags"].add("fc_science_staffing")


def ref(k, c, p):
    head, *rest = k.split(".")
    if head == "root":
        r = root
    elif head == "prev":
        r = p
    elif head.startswith("event_target:"):
        r = targets[head.split(":")[1]]
    else:
        r = c.get(head)
    for key in rest:
        r = r[key]
    return r


def compare(n, v):
    if v.startswith(">="):
        return n >= int(v[2:])
    if v.startswith(">"):
        return n > int(v[1:])
    if v.startswith("<"):
        return n < int(v[1:])
    raise ValueError(v)


def check(b, c, p=None, mode=all):
    def one(k, v):
        if k == "NOT":
            return not check(v, c, p)
        if k == "AND":
            return check(v, c, p)
        if k == "OR":
            return check(v, c, p, any)
        if k.startswith("fc_"):
            return check(defs[k], c, p)
        if k.startswith("any_"):
            return any(check(v, x, c) for x in c[k[4:]])
        if k == "exists":
            return ref(v, c, p) is not None
        if k.endswith("_flag"):
            return v in c["flags"]
        if k == "is_same_value":
            return c is ref(v, c, p)
        if k == "is_surveyed":
            return c[k] == v["status"]
        if k == "can_access_system":
            return ref(v, c, p)["accessible"]
        if k == "num_ships_in_debris":
            return compare(c["ships"].get(v["ship_size"], 0), v["value"])
        if k == "resource_stockpile_compare":
            return compare(c[v["resource"]], v["value"])
        if k == "count_owned_leader":
            return compare(
                sum(check(v["limit"], leader, c) for leader in c["owned_leader"]),
                v["count"],
            )
        if isinstance(v, dict):
            return check(v, ref(k, c, p), c)
        return c[k] == v

    return mode(one(k, v) for k, v in b.items())


def run(b, c, p=None):
    taken = False
    for k, v in b.items():
        if k == "limit":
            continue
        if k.startswith("fc_"):
            run(defs[k], c, p)
        elif k in ("if", "else_if", "else"):
            if k == "if":
                taken = False
            if not taken and (k == "else" or check(v["limit"], c, p)):
                run(v, c, p)
                taken = True
        elif k.startswith(("every_", "random_")):
            for s in list(c[k.split("_", 1)[1]]):
                if check(v["limit"], s, c):
                    run(v, s, c)
                    if k.startswith("random_"):
                        break
        elif k == "save_event_target_as":
            targets[v] = c
        elif k.startswith("set_timed_"):
            c["flags"].add(v["flag"])
        elif k == "set_leader_flag":
            c["flags"].add(v)
        elif k == "remove_leader_flag":
            c["flags"].discard(v)
        elif k == "set_country_flag":
            c["flags"].add(v)

        elif k in ("remove_fleet_flag", "remove_country_flag"):
            c["flags"].discard(v)
        elif k == "log":
            continue
        elif k == "queue_actions":
            c["orders"].append(ref(v["move_to"], c, p))
        elif k == "assign_leader":
            if c.get("refuse"):
                continue
            assert not c["leader"]
            c["leader"] = ref(v, c, p)
            c["leader"]["is_idle"] = "no"
        elif k == "set_owner":
            if not c.get("failed"):
                root["owned_leader"].append(c)
                root["pool_leader"].remove(c)
        elif k == "recruitable":
            c[k] = v
        elif k == "add_resource":
            c["unity"] += int(v["unity"])
        elif k == "country_event":
            pulse()
        else:
            run(v, ref(k, c, p), c)


def pulse():
    if check(event["trigger"], root):
        run(event["immediate"], root)


class ScienceTest(TestCase):
    def test_dispatch(self):
        a, b = ship(), ship()
        setup(a, b)
        w = debris(battleship=1)
        root["available_debris"] = [debris(cruiser=2), w]
        front = system()
        for s in (a, b):
            s["solar_system"]["neighbor_system"] = [front]
        pulse()
        assert (
            len(a["orders"]) == len(b["orders"]) == 1
            and a["orders"][0] is w
            and b["orders"][0] is front["star"]
        )
        a["flags"].discard("fc_science_dispatched")
        a["solar_system"] = w["solar_system"]
        a["solar_system"]["neighbor_system"] = [system()]
        pulse()
        assert len(a["orders"]) == 1
        root["available_debris"] = []
        pulse()
        assert len(a["orders"]) == 2

    def test_targets(self):
        for ships, extra, expected in [
            ({}, {}, 0),
            ({"corvette": 8}, {}, 0),
            ({"cruiser": 2}, {}, 0),
            ({"cruiser": 3}, {}, 1),
            ({"battleship": 1}, {}, 1),
            ({"titan": 1}, {}, 1),
            ({}, dict(must_research="yes"), 1),
            ({"titan": 2}, dict(must_scavenge="yes"), 0),
        ]:
            a = ship()
            setup(a)
            root["available_debris"] = [debris(**ships) | extra]
            pulse()
            assert len(a["orders"]) == expected
        for invalid in [
            dict(is_in_combat="yes"),
            dict(is_fleet_idle="no"),
            dict(is_ship_class="other"),
            dict(has_fleet_order="auto_explore_order"),
            dict(is_being_repaired="yes"),
            dict(is_upgrading="yes"),
            dict(has_auto_move_target="yes"),
            dict(is_leased="yes"),
            dict(is_mobile="no"),
            dict(is_disabled="yes"),
        ]:
            a = ship(**invalid)
            setup(a)
            root["available_debris"] = [debris(titan=1)]
            pulse()
            assert not a["orders"]
        a = ship()
        setup(a)
        w = debris(titan=1)
        root["available_debris"] = [w]
        w["solar_system"]["accessible"] = False
        pulse()
        assert not a["orders"]
        w["solar_system"]["accessible"] = True
        w["solar_system"]["fleet_in_system"] = [obj(owner=obj(is_hostile="root"))]
        pulse()
        assert not a["orders"]

    def test_staffing(self):
        for staff, money, count, pool, result in [
            (False, 400, 0, True, 0),
            (True, 399, 0, True, 0),
            (True, 400, 0, True, 1),
            (True, 400, 3, True, 0),
            (True, 400, 2, True, 1),
            (True, 400, 0, False, 0),
        ]:
            a = ship(False)
            setup(a, staff=staff, unity=money)
            root["owned_leader"] = [scientist(is_idle="no") for _ in range(count)]
            if pool:
                root["pool_leader"] = [scientist()]
            root["available_debris"] = [debris(titan=1)]
            pulse()
            assert root["unity"] == money - result * 100 and len(a["orders"]) == result
        a, b = ship(False), ship(False)
        setup(a, b, staff=True, unity=1000)
        root["pool_leader"] = [scientist(), scientist()]
        pulse()
        assert root["unity"] == 1000
        root["available_debris"] = [debris(titan=1), debris(titan=2)]
        pulse()
        assert root["unity"] == 900 and len(a["orders"]) == 1 and not b["orders"]
        run(defs["fc_science_stop"]["effect"], root)
        assert "fc_science_staffing" not in root["flags"]
        run(defs["fc_science_start"]["effect"], root)
        run(defs["fc_science_staffing_start"]["effect"], root)
        assert root["unity"] == 900
        a = ship(False)
        setup(a, staff=True)
        x = scientist()
        root["owned_leader"] = [scientist(is_councilor="yes"), x]
        root["available_debris"] = [debris(titan=1)]
        pulse()
        assert root["unity"] == 400 and a["leader"] is x
        a = ship(False)
        setup(a, staff=True)
        x = scientist(failed=True)
        root["pool_leader"] = [x]
        root["available_debris"] = [debris(titan=1)]
        pulse()
        assert x["recruitable"] == "yes" and root["unity"] == 400 and not a["leader"]

    def test_priority_and_retry(self):
        a = ship()
        setup(a)
        d = debris(titan=1)
        low = debris(cruiser=3)
        root["available_debris"] = [low, d]
        pulse()
        assert a["orders"][0] is d
        a["solar_system"] = d["solar_system"]
        a["flags"].clear()
        a["solar_system"]["flags"].discard("fc_science_debris_claim@root")
        pulse()
        assert a["orders"][1] is low
        a = ship(False, refuse=True)
        setup(a, staff=True)
        root["pool_leader"] = [scientist()]
        root["available_debris"] = [debris(titan=1)]
        pulse()
        assert (
            not a["orders"]
            and root["unity"] == 400
            and "fc_science_staffing" in root["flags"]
        )
        a["refuse"] = False
        pending = root["owned_leader"][0]
        root["pool_leader"] = [scientist()]
        pulse()
        assert root["unity"] == 400 and not a["leader"]
        root["flags"].discard("fc_science_hire_cooldown")
        root["unity"] = 399
        pulse()
        assert not a["leader"] and root["unity"] == 399
        root["unity"] = 400
        pulse()
        assert root["unity"] == 300 and a["leader"] is pending and len(a["orders"]) == 1
        assert "fc_science_payment_pending" not in pending["flags"]
        assert len(root["pool_leader"]) == 1
        pulse()
        assert root["unity"] == 300
        a = ship()
        setup(a)
        d = debris(cruiser=3)
        root["available_debris"] = [d]
        pulse()
        a["solar_system"] = d["solar_system"]
        a["flags"].discard("fc_science_dispatched")
        a["solar_system"]["flags"].discard("fc_science_debris_claim@root")
        a["solar_system"]["neighbor_system"] = [system()]
        pulse()
        assert "fc_science_analysis_wait" in a["flags"] and len(a["orders"]) == 1
        a["flags"].discard("fc_science_analysis_wait")
        a["solar_system"]["flags"].discard("fc_science_debris_claim@root")
        next_wreck = debris(titan=1)
        next_wreck["solar_system"] = a["solar_system"]
        root["available_debris"].append(next_wreck)
        pulse()
        assert a["orders"][1] is next_wreck
