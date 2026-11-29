#!/usr/bin/env python3
"""test_repetition_fidelity.py — repetition collapse, revision fidelity, English variant and the English pattern rules.
Run: python3 tests/test_repetition_fidelity.py   Verdict: PASS/FAIL. Fixtures are written for this test; no model output is stored here."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import hw_fidelity as fid  # noqa: E402
import hw_repetition as rep  # noqa: E402
import hw_variant as var  # noqa: E402
from hw_report import scores  # noqa: E402
from hw_rules import scan  # noqa: E402
from hw_text import words  # noqa: E402

FAILS = []


def check(name, cond):
    if not cond:
        FAILS.append(name)
        print(f"  FAIL {name}")
    return cond


TEST_E = ("In today's fast-paced digital world, it is important to note that remote work has fundamentally transformed the way we live and work. "
          "Furthermore, a rich tapestry of tools and technologies has emerged, unlocking unprecedented potential for teams around the globe. "
          "It is not just a trend, it is a paradigm shift. Companies that leverage these cutting-edge solutions can seamlessly foster collaboration, "
          "streamline workflows and drive meaningful engagement. However, it is crucial to remember that remote work also presents challenges. "
          "Employees may feel isolated, and managers must navigate the complexities of maintaining culture across distances. "
          "In conclusion, by embracing flexibility and investing in the right strategies, organizations can thrive in this ever-evolving landscape "
          "and delve into a brighter future of work.")
GOOD_REWRITE = ("Remote work has changed how we live and work. A wide range of tools and technologies has appeared, giving teams around the globe "
                "new possibilities. It is a real shift, not a passing trend. Companies that use these solutions well can collaborate more easily, "
                "streamline their workflows and keep people engaged. Remote work also brings challenges, though. Employees may feel isolated, and "
                "managers must work out how to maintain culture across distances. By staying flexible and investing in the right strategies, "
                "organizations can do well in this changing landscape and build a better way of working.")
STORY = ("Mira set the music box on the workbench and wound it once. The comb caught, released, and the tune stumbled over its fourth note.\n\n"
         "\"You could fix it, you know,\" her father said from the doorway.\n\n\"I'm not a mechanic.\"\n\n"
         "He shrugged. The kettle ticked on the stove behind him, and for a while neither of them spoke.\n\n"
         "***\n\nBy the time the light had gone she had the case open. The pin that carried the fourth note was bent, only a little, "
         "and she straightened it with the flat of a knife. The tune ran through to the end for the first time in thirty years.")

# ------------------------------------------------------------------------------------------------ repetition
loop = ("The workshop smelled of solder. Clara bent over the astrolabe and said nothing for a long while.\n\n\"Why won't you tell me?\" Jonas asked.\n\n"
        + "\n\n".join(["\"I'm not talking.\""] * 60))
r = rep.analyse(loop)
check("1 a line repeated 60 times is a collapse", r["verdict"] == "collapse" and r["collapse"])
check("2 the collapse names the repeated line", any("not talking" in e["text"].lower() for e in r["evidence"]))
check("3 the clean part before the loop is measured", r["clean_prefix_words"] is not None and 15 <= r["clean_prefix_words"] <= 40)
cycle = "\n".join(["She opened the door.", "The hall was empty.", "She closed the door.", "The hall was empty."] * 6 + ["Nothing moved."])
check("4 a block that cycles is a collapse", rep.analyse(cycle)["verdict"] == "collapse")
refrain = ("The river kept its own counsel.\n\nMara walked on. Nothing changed.\n\nThe bridge was old, and the planks sang under her boots as she crossed.\n\n"
           "Behind her the town went quiet. The river kept its own counsel.\n\nShe found the gate open and the yard empty, the well rope swaying.\n\n"
           "She drank, rinsed her face and sat on the step until the light failed. The river kept its own counsel.")
check("5 a deliberate refrain is not a collapse", rep.analyse(refrain)["verdict"] in ("clean", "refrain"))
check("6 scene breaks and a short repeated reply are not repetition", rep.analyse(STORY + "\n\n***\n\n\"What?\"\n\n\"Nothing.\"\n\n***\n\n\"What?\"")["verdict"] == "clean")
check("7 a normal story is clean", rep.analyse(STORY)["verdict"] == "clean")
check("8 the live check stops a runaway early", rep.live("A short start.\n" + "\"I'm not talking.\"\n" * 40) is not None)
check("9 the live check leaves ordinary text alone", rep.live(STORY * 3) is None)
check("10 scan() reports the collapse as a high finding and caps the score",
      any(f.rule == "collapse" for f in scan(loop, "en")) and scores(scan(loop, "en"), len(words(loop)))["overall"] <= 10)

# ------------------------------------------------------------------------------------------------ fidelity
ok = fid.compare(TEST_E, GOOD_REWRITE)
check("11 a faithful rewrite of Test E is accepted and counts as improved", ok["verdict"] == "accept" and ok["improved"])
check("12 it removed the clichés and added none", ok["patterns"]["weight_after"] < ok["patterns"]["weight_before"] and not ok["patterns"]["introduced"])
check("13 a number added to the rewrite is rejected", fid.compare(TEST_E, GOOD_REWRITE.replace("around the globe", "in 12 countries"))["verdict"] == "reject")
check("14 a name added to the rewrite is rejected", fid.compare(TEST_E, GOOD_REWRITE.replace("Remote work has changed", "Since Google Meet, remote work has changed"))["verdict"] == "reject")
short = "Remote work changed how we work. Teams have better tools. Some people feel isolated. Organizations should stay flexible."
res = fid.compare(TEST_E, short)
check("15 a large unrequested cut is rejected on length", res["verdict"] == "reject" and any(h["check"] == "length" for h in res["hard_failures"]))
check("15b a moderate cut from filler removal is only a warning", any(w["check"] == "length" for w in ok["warnings"]) and ok["verdict"] == "accept")
check("16 the same cut passes when no length is required", not any(h["check"] == "length" for h in fid.compare(TEST_E, short, max_length_deviation=None)["hard_failures"]))
shuffled = " ".join(reversed([s for s in GOOD_REWRITE.split(". ") if s])) + "."
check("17 reversing the order of the points is rejected", fid.compare(TEST_E, shuffled, max_length_deviation=0.4)["verdict"] == "reject")
same = fid.compare(STORY, STORY)
check("18 an unchanged good text is accepted, not improved, with no change", same["verdict"] == "accept" and not same["improved"] and same["changed_share"] == 0)
many = STORY.replace("Mira", "Mira").replace("set the music box on the workbench", "put the music box on the bench").replace("wound it once", "gave it one turn")
check("19 changes alone do not count as improvement", fid.compare(STORY, many)["improved"] is False)
dialogue_changed = STORY.replace("You could fix it, you know,", "You could repair it, surely,")
check("20 a changed line of dialogue is rejected when quotes are strict", fid.compare(STORY, dialogue_changed)["verdict"] == "reject")
check("21 it is only a warning when quotes may change", fid.compare(STORY, dialogue_changed, strict_quotes=False)["verdict"] == "accept")
looping = GOOD_REWRITE + "\n\n" + "\n\n".join(["Remote work also has costs, though."] * 8)
check("22 a revision that starts to loop is rejected", fid.compare(TEST_E, looping, max_length_deviation=None)["verdict"] == "reject")
check("23 the report is reproducible", fid.compare(TEST_E, GOOD_REWRITE) == ok)

# ------------------------------------------------------------------------------------------------ variant
check("24 mixed spelling is found", var.analyse("The colour of the harbor was grey, and she organized the neighbours.")["variant"] == "mixed")
check("25 one variant stays unremarkable", var.analyse("The color of the harbor faded. She organized the center.")["variant"] == "en-US")
check("26 grey is no evidence either way", var.analyse("A grey harbor and a color chart.")["variant"] == "en-US")
check("27 the linter reports mixed spelling for English only", any(f.rule == "variant-mix" for f in scan("The colour faded. She organized the neighbours and the harbor.", "en"))
      and not any(f.rule == "variant-mix" for f in scan("Die Farbe verblasste.", "de")))

# ------------------------------------------------------------------------------------------------ English patterns
rules = {f.rule for f in scan(TEST_E, "en")}
check("28 Test E: openers, promotion, conclusion and the uplifting ending are found", {"en-filler-opener", "en-promo", "conclusion", "inspirational-ending"} <= rules)
check("29 Test E scores far below a plain story", scores(scan(TEST_E, "en"), len(words(TEST_E)))["overall"] < 40 < scores(scan(STORY, "en"), len(words(STORY)))["overall"])
check("30 a good story gets no pattern findings", not [f for f in scan(STORY, "en") if f.rule not in ("rhythm",)])
check("31 one intensifier is fine, a stack is reported", not any(f.rule == "intensifier" for f in scan("It was very late and the road was quiet.", "en"))
      and any(f.rule == "intensifier" for f in scan("It was very late and she was really tired, truly absolutely exhausted, and extremely cold.", "en")))
check("32 one stock emotion is fine, a pair is reported", not any(f.rule == "emotion-cliche" for f in scan("Her heart pounded as she opened the door.", "en"))
      and any(f.rule == "emotion-cliche" for f in scan("Her heart pounded. A shiver ran down her spine and tears welled up.", "en")))
check("33 a self-answered question is reported only when it repeats", not any(f.rule == "rhetorical-question" for f in scan("What did it mean? It meant leaving.", "en"))
      and any(f.rule == "rhetorical-question" for f in scan("What did it mean? It meant leaving. And the cost? It was everything they had.", "en")))
check("34 the same phrases in German text raise no English rule", not any(f.rule.startswith("en-") for f in scan("Der Fluss hielt seine Gedanken für sich.", "de")))

print("VERDICT", "PASS" if not FAILS else "FAIL " + ", ".join(FAILS))
sys.exit(1 if FAILS else 0)
