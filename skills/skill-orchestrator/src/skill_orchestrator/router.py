"""Routing engine: task text → auditable skill plan.

Deterministic first: tech detection, domain scoring, mutual-exclusion
rules (engine A vs engine B), explicit selection, negative examples.
No external model required; a model may refine the plan but the plan
must stand without one.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .dependencies import Graph

# Domain detection: task tokens → skill ids. Identity-style (explicit),
# tech (project files/frameworks), role (task verbs).
TECH_SKILL_MAP = {
    "astro": "astro",
    "react": "react-nextjs", "next.js": "react-nextjs", "nextjs": "react-nextjs",
    "godot": "godot", ".tscn": "godot", ".tres": "godot",
    "defold": "defold-development", "game.project": "defold-development",
    "blender": "lowpoly-reference-to-blender", "glb": "lowpoly-reference-to-blender",
    "low-poly": "lowpoly-reference-to-blender", "lowpoly": "lowpoly-reference-to-blender",
    "voxel": None,  # engine decides; both game skills own voxel
}

DOMAIN_SKILLS = {
    "accessibility": ["accessibility"],
    "security": ["ultimate-security-hardening"],
    "testing": ["ultimate-testing-qa"],
    "seo": ["seo-performance"], "performance-web": ["seo-performance"],
    "i18n": ["ultimate-i18n-localization"], "localization": ["ultimate-i18n-localization"],
    "code-quality": ["ultimate-code-quality-refactoring"],
    "refactoring": ["ultimate-code-quality-refactoring"],
    "design": ["design-authenticity"], "ui": ["design-authenticity"],
    "writing": ["human-writing"], "prose": ["human-writing"],
    "fiction": ["story-writing"], "article": ["article-writing"],
    "asset-pipeline": ["game-asset-pipeline-shaders"],
}
DOMAIN_TOKENS = {
    "accessibility": ("accessib", "wcag", "barrier", "screenreader",
                      "screen reader", "keyboard nav", "a11y"),
    "security": ("security", "sicherhei", "owasp", "vulnerabilit", "xss",
                 "injection", "auth", "csp"),
    "testing": ("test", "qa", "e2e", "playwright", "vitest", "regression",
                 "quality gate", "abnahme"),
    "seo": ("seo", "lighthouse", "core web vitals", "lcp", "inp", "cls",
            "schema.org", "sitemap"),
    "performance-web": ("performance", "perf", "speed", "langsam", "slow",
                        "optimi"),
    "i18n": ("i18n", "locale", "localization", "übersetz", "translation",
             "mehrsprach"),
    "code-quality": ("refactor", "code smell", "tech debt", "technical debt",
                     "code qualität", "code-quality", "cleanup"),
    "design": ("design", "brand", "identity", "look", "optik",
               "landing page", "dashboard"),
    "writing": ("text", "prose", "blog", "copy", "documentation", "readme",
                "schreib", "writing"),
    "pixel-art": ("pixel art", "pixel-art", "pixelart", "brimframe", "sprite animation",
                  "sprite sheet", "spritesheet", "walk cycle", "laufanimation"),
    "asset3d": ("3d asset", "modell", "model ", "character", "mesh",
                "concept art", "reference image", "low-poly"),
    # runtime cost and import truth of exported assets (counts, draw calls, glTF)
    "asset-pipeline": ("draw call", "drawcall", "triangle count", "tri count",
                       "material count", "vram", "gltf", "glb valid",
                       "export size", "bone count", "skinning", "shader",
                       "texture compression", "colour space", "color space"),
    # one driver + vehicle pair from a reference sheet (Riff Racers pipeline);
    # a plain "kart" or "character" stays with the generic 3D asset skill
    "character-production": ("racing driver", "driver and kart",
                             "driver and their kart", "driver + kart",
                             "design lock", "seated pose", "driving animation",
                             "personality animation", "drivers/", "fahrer und kart"),
}
SPECIALIST_TERMS = {
    "game-audio-sound-design": ("game audio mixer", "adaptive music system", "game's audio files",
                                "sfx and voice volume", "geräusche und musik getrennt",
                                "game audio settings", "spielaudio", "soundeffekte im spiel"),
    "game-ai-behavior": ('npc decision', 'npc behavior', 'npc behaviour', 'npc-verhalten', 'gegner-ki', 'überholverhalten', 'enemy behavior', 'enemy behaviour', 'opponent ai'),
    "game-level-design": ('level design', 'leveldesign', 'level layout', 'levelaufbau',
                          'dungeon layout', 'dungeon-layout', 'puzzle room', 'rätselraum',
                          'combat arena', 'kampfarena', 'platformer level', 'plattformer-level',
                          'spielerführung', 'raumaufbau im spiel', 'streckenführung', 'rennstrecke', 'racing line', 'flight corridor'),
    "game-ui-ux": ('hud readability', 'hud-lesbarkeit', 'controller-navigation', 'gamepad focus', 'spielmenü', 'game hud'),
    "game-release-engineering": ('game release', 'game packaging', 'spielveröffentlichung', 'release-freigabe für unser spiel', 'spiel-release'),
    "architecture-review": ('architecture review', 'architecture decisions', 'architekturreview', 'modulgrenzen', 'module boundaries', 'dependency cycles', 'abhängigkeitszyklen'),
    "cross-platform-compatibility": ('plattformkompatibilität', 'os portability', 'windows-pfade', 'native launch coverage', 'cross-platform compatibility'),
    "systematic-debugging": ('root cause', 'minimal repro', 'ursache eingrenzen', 'fehlersuche', 'ursachenanalyse', 'sporadisch ab'),
    "game-feel-polish": ('game feel', 'jump timing', 'spielgefühl', 'schwammige steuerung', 'camera lag', 'floaty steering'),
    "game-qa-playtesting": ('spieltest', 'gameplay playtest', 'scripted replay', 'gameplay regression'),
    "game-design-balancing": ('game balance', 'encounter balance', 'balancing der belohnungen', 'schwierigkeitskurve', 'reward economy', 'progression curve', 'game balancing'),
    "game-performance-profiling": ('frame pacing', 'frame times', 'framezeit', 'fps-einbr', 'game performance', 'gpu frame time', 'game frame time'),
    "visual-regression-qa": ('visual regression', 'layoutabweichung', 'screenshot-vergleich', 'pixel diff'),
    "art-direction-consistency": ('art direction', 'stiltreue', 'stilbrüche', 'stilbruch', 'cross-asset consistency'),
    "dependency-maintenance": ('dependency upgrades', 'dependency updates', 'paketupdates', 'abhängigkeiten aktualisieren', 'lockfile drift'),
}
GAME_DOMAIN = ("game", "spiel", "level", "gameplay", "player", "npc",
               "tilemap", "genre", "platformer", "rpg", "shooter")
WEB_DOMAIN = ("website", "webseite", "site", "web app", "webapp", "spa",
              "landing", "frontend", "website")

# Mutual exclusion: only one game engine skill / web framework stack at a time
# unless the task explicitly names both.
EXCLUSIVE_GROUPS = [
    {"godot", "defold-development"},
    {"astro", "react-nextjs"},
]

# These order tasks already selected. They never add an unrelated skill.
HANDOFFS = (
    ("game-audio-sound-design", "game-qa-playtesting"),
    ("architecture-review", "dependency-maintenance"),
    ("game-level-design", "game-ai-behavior"),
    ("systematic-debugging", "game-performance-profiling"),
    ("game-performance-profiling", "game-feel-polish"),
    ("game-asset-pipeline-shaders", "art-direction-consistency"),
    ("game-design-balancing", "game-qa-playtesting"),
    ("game-level-design", "game-qa-playtesting"),
    ("game-ai-behavior", "game-qa-playtesting"),
    ("game-ui-ux", "game-qa-playtesting"),
    ("game-feel-polish", "game-qa-playtesting"),
    ("game-qa-playtesting", "game-release-engineering"),
    ("cross-platform-compatibility", "game-release-engineering"),
    ("game-performance-profiling", "game-release-engineering"),
    ("astro", "visual-regression-qa"),
    ("react-nextjs", "visual-regression-qa"),
)


BASE_SCORE = 10


@dataclass
class RouteChoice:
    skill: str
    score: int
    role: str            # primary | support | gate | dependency
    reason: str


@dataclass
class RoutingPlan:
    task: str
    tech: list[str]
    domains: list[str]
    selected: list[RouteChoice] = field(default_factory=list)
    considered_rejected: list[tuple[str, str]] = field(default_factory=list)
    order: list[str] = field(default_factory=list)
    quality_gates: list[str] = field(default_factory=list)
    expected_results: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "task": self.task,
            "tech_detected": self.tech,
            "domains_detected": self.domains,
            "selected": [{"skill": c.skill, "score": c.score,
                          "role": c.role, "reason": c.reason}
                         for c in self.selected],
            "considered_rejected": [{"skill": s, "why": w}
                                    for s, w in self.considered_rejected],
            "execution_order": self.order,
            "quality_gates": self.quality_gates,
            "expected_results": self.expected_results,
        }


FICTION_TASK = re.compile(r"\b(?:story bible|story[ -]?bibel|kapitelplan\w*|chapter outline|"
    r"(?:write|draft|continue|revise|plan|audit|check|schreib\w*|plan\w*|prüf\w*)\b[^.!?]{0,55}"
    r"\b(?:novel|fiction|novelle|roman|geschichte|story|chapter|kapitel))\b", re.I)
ARTICLE_TASK = re.compile(r"\b(?:write|draft|revise|plan|audit|fact.check|schreib\w*|überarbeit\w*|"
    r"verfass\w*|prüf\w*)\b[^.!?]{0,55}\b(?:artikel|article|devlog|blog post|blogbeitrag)\b", re.I)
NARRATIVE_CHECK = re.compile(r"\b(?:kontinuität|continuity)\b", re.I)


def detect(task: str) -> tuple[list[str], list[str]]:
    low = task.lower()
    tech = sorted(t for t, sid in TECH_SKILL_MAP.items()
                  if sid and (re.search(r"\b" + t + r"\b", low)
                              if t == "react" else t in low))
    domains = sorted({d for d, toks in DOMAIN_TOKENS.items()
                      if any(t in low for t in toks)})
    if (re.search(r"\b(driver|fahrer)\b", low)
            and re.search(r"reference sheet|referenzblatt|rigging|kart model|fahrermodell", low)):
        domains.append("character-production")
    # "design lock" is a production gate, not a request for visual design
    if "design" in domains and not any(
            t in low.replace("design lock", "") for t in DOMAIN_TOKENS["design"]):
        domains.remove("design")
    if re.search(r"\bui\b", low):
        domains.append("design")
    if ARTICLE_TASK.search(task):
        domains.extend(("article", "writing"))
    elif FICTION_TASK.search(task):
        domains.append("fiction")
        if NARRATIVE_CHECK.search(task):
            domains = [domain for domain in domains if domain != "writing"]
        else:
            domains.append("writing")
    if any(t in low for t in GAME_DOMAIN):
        domains.append("game")
    if any(t in low for t in WEB_DOMAIN if t != "spa") or re.search(r"\bspa\b", low):
        domains.append("web")
    return tech, sorted(set(domains))


def route(task: str, catalog: dict, graph: Graph,
          explicit: list[str] | None = None) -> RoutingPlan:
    tech, domains = detect(task)
    low = task.lower()
    skills = {s["id"]: s for s in catalog["skills"]}
    scores: dict[str, int] = {}
    reasons: dict[str, list[str]] = {}
    rejected: list[tuple[str, str]] = []

    def add(sid: str, pts: int, why: str):
        if sid not in skills:
            return
        scores[sid] = scores.get(sid, 0) + pts
        reasons.setdefault(sid, []).append(why)

    for sid, terms in SPECIALIST_TERMS.items():
        match = next((term for term in terms if term in low), None)
        if match:
            add(sid, BASE_SCORE + 25, f"specialist task '{match}'")

    game_specialist = any(s.startswith("game-") for s in scores)
    for t in tech:
        sid = TECH_SKILL_MAP.get(t)
        if sid:
            add(sid, BASE_SCORE + 20, f"tech '{t}' named in task")
    web_context = ("web" in domains or "web" in "".join(tech)
                   or {"astro", "react", "next.js", "nextjs"} & set(tech)
                   or "seo" in domains)
    asset_context = bool({"asset3d", "character-production", "game"} & set(domains))
    for d in domains:
        for sid in DOMAIN_SKILLS.get(d, []):
            if d == "testing" and game_specialist and not web_context and not re.search(
                    r"\b(playwright|vitest|web test)\b", low):
                continue
            if d in ("seo", "performance-web") and not web_context:
                continue  # web perf/seo skills must not hijack game tasks
            if d in ("design", "ui") and (asset_context or game_specialist) and not web_context:
                rejected.append((sid, "visual words in a game or asset task; "
                                      "web/UI design skill does not apply"))
                continue
            add(sid, BASE_SCORE + 5, f"domain '{d}' detected")
        if d == "web":
            for sid in ("astro", "react-nextjs"):
                add(sid, BASE_SCORE, "web domain (framework undecided)")
        if d == "pixel-art" and ("defold" in tech or "brimframe" in low):
            add("brimframe-pixel-art-animation-factory", BASE_SCORE + 40,
                "Defold pixel art and animation production")
        if d == "asset3d":
            add("lowpoly-reference-to-blender", BASE_SCORE + 5,
                "3D asset task")
        if d == "asset-pipeline":
            # counts, draw calls, glTF truth: the pipeline skill measures them
            add("game-asset-pipeline-shaders", 20,
                "runtime cost / export validation is this skill's domain")
        if d == "character-production":
            # owns gates and design lock, so it leads even when Blender is named
            add("forma-character-production", BASE_SCORE + 40,
                "driver + vehicle production from a reference sheet")

    for sid, s in skills.items():
        if sid.lower() in low and sid not in scores:
            add(sid, BASE_SCORE + 15, "skill id named in task")

    for x in explicit or []:
        add(x, 100, "explicitly selected")

    # Keep both stacks for explicit comparisons. An unrelated technology
    # (e.g. Blender) must never break a tie between unnamed engines.
    named = {TECH_SKILL_MAP[t] for t in tech} | set(explicit or [])
    for group in EXCLUSIVE_GROUPS:
        chosen = named & group
        if len(chosen) == 1:
            for other in sorted((group - chosen) & scores.keys()):
                rejected.append((other, f"project names {next(iter(chosen))}"))
                scores.pop(other)

    # caps: never select more than needed; support skills only alongside core
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    threshold = max(5, BASE_SCORE)
    selected = [RouteChoice(sid, sc, "primary" if sc >= BASE_SCORE + 15 else
                            "support" if sc >= threshold else "gate",
                            "; ".join(reasons.get(sid, [])))
                for sid, sc in ordered if sc >= threshold]
    if len(selected) > 8:
        for c in selected[8:]:
            rejected.append((c.skill, "cap: routing precision over coverage"))
        selected = selected[:8]

    # graph dependencies of selected
    need = {c.skill for c in selected}
    for c in list(selected):
        for dep in graph.explicit.get(c.skill, []):
            if dep in skills and dep not in need:
                selected.append(RouteChoice(dep, scores.get(dep, 0),
                                            "dependency",
                                            f"required by {c.skill}"))
                need.add(dep)

    plan = RoutingPlan(task=task, tech=tech, domains=domains,
                       selected=selected,
                       considered_rejected=list(
                           dict((s, w) for s, w in rejected).items()))
    role_rank = {"primary": 0, "support": 1, "gate": 2, "dependency": 1}
    order_names = [c.skill for c in sorted(
        selected, key=lambda c: (role_rank.get(c.role, 3), -c.score))]
    plan.order = graph.topo_order(order_names, HANDOFFS)
    gates = []
    if "ultimate-testing-qa" in need or any("testing" in d for d in domains):
        gates.append("functional test gate (testing skill or project runner)")
    if "accessibility" in need:
        gates.append("a11y gate: automated PASS is not conformance; manual+SR evidence")
    if "ultimate-security-hardening" in need:
        gates.append("security gate: findings confirmed before fix, re-scan after")
    if "seo-performance" in need:
        gates.append("perf gate: lab vs field separated, before/after measured")
    if not selected and re.search(r"\b(gameplay|runtime|engine|rust|bevy|unity|unreal)\b", low):
        gates.append("Inspect the project runtime and use its own build and test commands")
    plan.quality_gates = gates
    plan.expected_results = [
        f"{c.skill}: {c.role} contribution ({'implements' if c.role == 'primary' else 'supports' if c.role == 'support' else 'gates'} the task)"
        for c in selected]
    return plan
