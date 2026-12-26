#!/usr/bin/env python3
"""Wake word arbitration (tests/arbecho.py) by each way of scoring (arbitration_score, arb.h ARB_SCORE_*): two Echos in
one network, both with a stand-in front end (HASSMIC_FAKE_AFE) and wake word levels (HASSMIC_TEST_LEVEL).  The kitchen
Echo's word stood out of its room more (3000 against 2000), the living room's was louder (-55 dBFS against -56), but
over a louder room (-60 dBFS against -70).  The front end's way, a network where one Echo scores another way (both go
by the front end, and the log says which Echo it is), by loudness, by voice, the offset by voice; the setting itself
(three choices, exported, kept over a restart) and what the settings page shows of it."""
import asyncio, os, re
from arbecho import Echo, HA, Browser, check, until, start, run

key = os.urandom(32)
a = Echo("Echo Kitchen", 17061, 3000, net=(2, key), level="-56:-70")
b = Echo("Echo Living Room", 17062, 2000, net=(2, key), level="-55:-60")
a.env["HASSMIC_FAKE_AFE"] = "100:9999999:9999"       # 1000 * log10(10000000 / 10000) = 3000
b.env["HASSMIC_FAKE_AFE"] = "100:999999:9999"        # 2000
for e in (a, b): e.env["HASSMIC_ARB_RIVALS"] = "0"   # every member waited for: who answers depends on the scores alone


def member(e, of):
    """how e's settings page sees the other Echo"""
    m = (e.page.state() or {}).get("arbitration", {}).get("members", [])
    return next((x for x in m if x["node"] == of.node), {})


async def round_(why):
    """both hear it: which one answers, and what each logged meanwhile"""
    la, lb, na, nb = len(a.text()), len(b.text()), len(a.starts), len(b.starts)
    a.wake(); b.wake()
    await until(lambda: len(a.starts) > na or len(b.starts) > nb, 3); await asyncio.sleep(1)
    won = "a" if len(a.starts) == na + 1 and len(b.starts) == nb else "b" if len(b.starts) == nb + 1 and len(a.starts) == na else "?"
    for e, n in ((a, na), (b, nb)):
        if len(e.starts) > n: e.end_pipeline()
    await asyncio.sleep(0.5)
    return won, a.text()[la:], b.text()[lb:]


async def main():
    ha = HA([a, b])
    await start((a, b), ha)
    ok = await until(lambda: a.st("arbitration_peers") == 1 and b.st("arbitration_peers") == 1, 10)
    check(ok, "started in one network")

    s = next((x for x in a.page.state()["settings"] if x["name"] == "arbitration_score"), {})
    check(s.get("choices") == ["front_end", "loudness", "voice"] and s.get("value") == 0 and s.get("export") and s.get("group") == "Features",
          f"the setting: three ways, the front end's at first, exported like the mode: {s}")
    st = a.page.state()["arbitration"]
    check(st.get("score") == {"set": "front_end", "now": "front_end"} and member(a, b).get("score") == "front_end",
          f"the page: set and now the front end's, the other Echo's too: {st.get('score')}, {member(a, b)}")

    # 1. both the front end's way: as before, the kitchen's 3000 beats 2000
    await asyncio.sleep(1)
    won, ta, tb = await round_("front end")
    check(won == "a" and "wake: score 3000 from the front end (3000 from the mic stream)" in ta and "by loudness" not in ta,
          f"both by the front end: the word that stood out more answers, as before: {won}")

    # 2. the kitchen by loudness, the living room not: both go by the front end, the kitchen's log names the other
    check(a.page.set(arbitration_score="loudness").get("applied") == 1, "the kitchen Echo set to loudness")
    ok = await until(lambda: member(b, a).get("score") == "loudness", 5)
    check(ok and "arbitration: scores by loudness" in a.text(), "its beacon tells the other Echo at once; its log says so")
    check(a.page.state()["arbitration"]["score"] == {"set": "loudness", "now": "front_end"},
          f"its page: set to loudness, but the front end's now: {a.page.state()['arbitration']['score']}")
    won, ta, tb = await round_("mixed")
    check(won == "a" and f"wake: {b.node} scores by the front end, so this Echo does too" in ta
          and "arbitration: heard it, score 3000" in ta and "by loudness" not in ta,
          f"one Echo by loudness, the other not: both by the front end, 3000 against 2000: {won}")

    # 3. both by loudness: the living room's -55 dBFS beats -56
    check(b.page.set(arbitration_score="loudness").get("applied") == 1, "the living room Echo set to loudness too")
    ok = await until(lambda: member(a, b).get("score") == "loudness" and a.page.state()["arbitration"]["score"]["now"] == "loudness", 5)
    check(ok, "both by loudness: the kitchen's page says loudness now")
    won, ta, tb = await round_("loudness")
    check(won == "b" and "wake: score -5600 by loudness (3000 from the front end)" in ta and "arbitration: heard it, score -5500" in tb
          and "scores by the front end" not in ta, f"both by loudness: the louder word answers, the front end read all the same: {won}")

    # 4. both by voice: the living room's room was louder, -56.65 dBFS left of -55; the kitchen's -56.18 of -56
    a.page.set(arbitration_score="voice"); b.page.set(arbitration_score="voice")
    ok = await until(lambda: a.page.state()["arbitration"]["score"]["now"] == "voice" and b.page.state()["arbitration"]["score"]["now"] == "voice", 5)
    check(ok, "both by voice")
    won, ta, tb = await round_("voice")
    check(won == "a" and re.search(r"wake: score -56(1[789]) by voice \(3000 from the front end\)", ta)
          and re.search(r"arbitration: heard it, score -566[456]", tb), f"both by voice: less the room's noise, the kitchen's answers: {won}")

    # 5. by voice with an offset: +2 dB on the living room's Echo
    b.page.set(arbitration_offset=2); await asyncio.sleep(0.3)
    won, ta, tb = await round_("voice, offset")
    check(won == "b" and re.search(r"arbitration: heard it, score -546[456] \(offset \+2 dB\)", tb),
          f"by voice, +2 dB on the living room's Echo: it answers: {won}")
    b.page.set(arbitration_offset=0)

    # kept over a restart, in state/config like the mode
    check("arbitration_score=voice" in open(os.path.join(a.state, "config")).read(), "kept in state/config")
    try: await a.cli.disconnect()
    except Exception: pass
    a.proc.terminate(); a.proc.wait(); a.start(); await asyncio.sleep(0.5)
    a.page = Browser(a.web); check(a.page.login_with_button(a.proc), "the kitchen Echo restarted, its page logged in again")
    s = next((x for x in a.page.state()["settings"] if x["name"] == "arbitration_score"), {})
    check(s.get("value") == 2, f"after the restart: still by voice: {s.get('value')}")


run(main, [a, b])
