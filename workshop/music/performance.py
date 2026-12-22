"""형식 2 작품의 편성과 음악을 한 번에 해석한다. 엔진, 그래픽, rig가 같은 결과를 쓴다.

songs.json, players.json, 음악 지도, 계획을 읽기만 하고 고치지 않는다. 시간은 곡 시작부터의 초, 구간은 시작 포함, 끝 제외다.

follow는 그래픽이나 샷이 따를 소리다. 예: {"who": "P01", "instrument": "Guitar", "mode": "hit"}
  who를 적으면      그 사람으로 확인된 사건만 쓴다. instrument까지 적으면 둘 다 맞아야 한다. 없으면 비워 둔다
  who가 없으면      합주 전체. hit는 측정한 타격, sustain과 phrase는 scope가 ensemble인 사건이다
  mode              hit(기본)는 사건의 시작, sustain과 phrase는 end가 있는 사건의 구간, manual은 자동 반응 없음
candidates만 있거나 basis가 measured, inferred뿐인 사건은 누구인지 확인된 것이 아니므로 개인 반응에 쓰지 않는다.
지금의 원본으로 재고 귀가 들은 음악 지도가 있어야 연출할 수 있다.
"""
import json
import math
import re
from bisect import bisect_left, bisect_right
from pathlib import Path

SPANNED = ("sustain", "phrase")
MODES = ("hit", *SPANNED, "manual")
TAIL = 7                      # 샷이나 그래픽이 바뀌어도 앞 타격의 여운이 이어지도록 함께 넘기는 시간(초)
PERSON = re.compile(r"P[0-9]{2,}")           # 마스크 폴더 이름에도 쓰므로 P01 꼴(P와 숫자 두 자리 이상)만 받는다


def read(path):
    return json.loads(path.read_text()) if path.exists() else None


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def proven(basis):
    """사람을 지목할 수 있는 근거인지. measured와 inferred만으로는 안 되고, heard, seen이나 직접 쓴 설명은 된다."""
    return not set(re.findall(r"\w+", str(basis or "").lower())) <= {"measured", "inferred"}


def listing(root):
    """작품의 형식과 곡 목록. songs.json에 format이 하나도 없으면 옛 형식(1)이다."""
    items = read(root / "songs.json") or []
    found = [s.get("format") for s in items]
    if all(f is None for f in found):
        return 1, items
    if any(f != 2 for f in found):
        raise SystemExit(f"{root / 'songs.json'}: 모든 곡의 format이 2여야 한다. 옛 형식과 섞어 쓸 수 없다")
    return 2, items


def load(root, song, plan=None):
    """계획을 만들기 전이나 만드는 중에 쓴다. 옛 형식의 작품이면 음악 지도를 그대로 돌려준다."""
    root = Path(root).resolve()
    kind, items = listing(root)
    music = read(root / "music" / f"{song}.json") or {}
    return Performance(root, items, song, read(root / "players.json") or {}, music, plan or {}) if kind == 2 else music


class Performance:
    def __init__(self, root, items, song, players, music, plan):
        self.id, self.players = song, players
        mine = [s for s in items if s.get("song") == song]
        if len(mine) != 1:
            self._stop("songs.json", f"이 곡의 항목이 하나여야 한다(지금 {len(mine)}개)")
        item = mine[0]
        if item.get("lineupStatus") != "confirmed" or not item.get("players"):
            self._stop("songs.json", "참여자가 확정되지 않았다. players를 모두 채우고 lineupStatus를 confirmed로 바꾼 뒤 진행한다")
        self.lineup = item["players"]
        self._people(self.lineup, "songs.json players")
        self._source(root, item, music, plan)
        self.duration = sum(p["lastFrame"] - p["firstFrame"] for p in item["parts"]) * 1001 / 60000
        self.shown = self._visual(plan)
        self.credits = self.lineup if plan.get("credits") is None else self._people(plan["credits"], "plan.credits", plan.get("creditScope") == "ensemble")
        self._listening(music)
        self.moments = self._moments(music.get("moments") or [], plan.get("cues") or [])
        self.beats, self.downbeats, self.runs = self._grid(music)
        self.hits = sorted(({"t": h["t"], "strength": h.get("strength", 1)} for h in music.get("hits") or []), key=lambda h: h["t"])
        energy = music.get("energy") or {}
        self.energy = {"step": energy.get("step", .1), "all": energy.get("all") or []}
        self._made = {}
        for kind in ("shots", "layers"):
            for i, row in enumerate(plan.get(kind) or []):
                self.follow(row.get("follow"), f"plan.{kind}[{i}].follow")

    # 입력 확인 --------------------------------------------------------------
    def _stop(self, where, why):
        raise SystemExit(f"{self.id} {where}: {why}")

    def _people(self, value, where, everyone=False):
        """사람 ID 목록. 음악의 주체는 이 곡의 참여자만, everyone이면 작품 명단 전체를 받는다."""
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(w, str) for w in value) or len(set(value)) != len(value):
            self._stop(where, "사람 ID를 겹치지 않는 목록으로 적는다")
        for who in value:
            if not PERSON.fullmatch(who):
                self._stop(where, f"사람 ID는 P01, P02처럼 적는다: {who!r}. players.json의 키와 이 ID를 쓰는 곳을 함께 고친다. 이름과 악기는 label과 instruments에 적는다")
            if who not in self.players:
                self._stop(where, f"players.json에 없는 사람이다: {who}")
            p = self.players[who]
            names = p.get("instruments")
            if not p.get("label") or not isinstance(names, list) or not names or not all(isinstance(n, str) and n for n in names):
                self._stop("players.json", f"{who}에 label과 instruments 목록이 필요하다")
            if not everyone and who not in self.lineup:
                self._stop(where, f"이 곡의 참여자가 아니다: {who}. 참여자 누락인지 잘못된 지목인지 확인한다")
        return value

    def _plays(self, people, name, where):
        for who in people:
            if name not in self.players[who]["instruments"]:
                self._stop(where, f"{who}의 instruments에 없는 표기다: {name}")

    def _named(self, row, where):
        """행에 적힌 사람 모두. 어느 항목에 적었든 이 곡의 참여자여야 한다."""
        return [who for key in ("who", "people", "lead", "candidates") for who in self._people(row.get(key), f"{where}.{key}")]

    def _subject(self, row, where):
        """소리의 주체. 확인된 사람, 후보, 악기 표기가 이 곡의 명단과 맞는지 본다."""
        people, name = self._named(row, where), row.get("instrument")
        if name:
            self._plays(people, name, f"{where}.instrument")
            if not people and not any(name in self.players[p]["instruments"] for p in self.lineup):
                self._stop(f"{where}.instrument", f"이 곡의 명단에 없는 표기다: {name}")
        if row.get("scope") not in (None, "ensemble"):
            self._stop(f"{where}.scope", "ensemble만 쓸 수 있다")

    def _ranges(self, rows, where):
        last = 0
        for i, r in enumerate(rows or []):
            if not (number(r.get("from")) and number(r.get("to")) and last <= r["from"] < r["to"]):
                self._stop(f"{where}[{i}]", "from과 to를 시간순으로, 서로 겹치지 않게 적는다")
            last = r["to"]
        return rows or []

    def _source(self, root, item, music, plan):
        cut = lambda rows: [(p["file"], p["firstFrame"], p["lastFrame"]) for p in rows]
        if "parts" in plan and cut(plan["parts"]) != cut(item["parts"]):
            self._stop("plan.parts", "songs.json의 원본 구간과 다르다")
        if not music:
            self._stop("음악 지도", f"music/{self.id}.json이 없거나 비어 있다. map prepare와 map measure를 실행하고, 귀 담당이 곡을 들은 뒤 연출한다")
        from .map import source_key
        if music.get("sourceKey") != source_key(root, item):
            self._stop("음악 지도", "지금의 원본이나 구간으로 잰 값이 아니다. map measure를 다시 실행하고 청취와 연출 시점을 맞춘다")
        if not music.get("listened"):
            self._stop("음악 지도", "아직 들은 기록이 없다(listened가 비어 있다). 귀 담당이 music/listen/index.json의 MP3를 듣고 form, moments, roles, meter, listened를 채운 뒤 연출 시점을 맞춘다. stale은 참고만 한다")

    def _visual(self, plan):
        """화면에서 보호하거나 마스크로 쓰는 사람. 연주하지 않고 화면에만 있는 사람도 된다."""
        for who, p in (plan.get("players") or {}).items():
            self._people([who], "plan.players", True)
            if "label" in p or "instruments" in p:
                self._stop(f"plan.players.{who}", "이름과 악기는 players.json에서만 바꾼다")
            self._ranges(p.get("spans"), f"plan.players.{who}.spans")
        shown = set()
        for kind in ("layers", "cutout", "mend"):
            for i, row in enumerate(plan.get(kind) or []):
                if who := row.get("who"):
                    shown.update(self._people([who] if isinstance(who, str) else who, f"plan.{kind}[{i}].who", True))
        return shown

    def _listening(self, music):
        for i, f in enumerate(music.get("form") or []):
            self._named(f, f"music.form[{i}]")
        for i, r in enumerate(music.get("roles") or []):
            if not (number(r.get("from")) and number(r.get("to")) and r["from"] < r["to"]):
                self._stop(f"music.roles[{i}]", "to가 from보다 늦어야 한다")
            self._subject(r, f"music.roles[{i}]")

    # 해석 -------------------------------------------------------------------
    def _moment(self, m, where):
        at, end, strength = m.get("at"), m.get("end"), m.get("strength")
        if not number(at) or not 0 <= at <= self.duration:
            self._stop(where, f"at이 곡 안의 시각이 아니다: {at}")
        if end is not None and not (number(end) and end > at):
            self._stop(where, "end가 at보다 늦어야 한다")
        if strength is not None and not (number(strength) and 0 <= strength <= 1):
            self._stop(where, "strength는 0~1이다")
        self._subject(m, where)
        if sum(bool(m.get(k)) for k in ("who", "candidates", "scope")) > 1:
            self._stop(where, "확인된 사람(who), 후보(candidates), 합주 전체(scope)는 한 사건에 하나만 쓴다. 정정할 때 원래 값을 지우려면 who나 candidates는 [], scope는 null로 함께 적는다")
        if m.get("who") and not m.get("basis"):
            self._stop(where, "who를 지목한 근거를 basis에 적는다")
        return m

    def _moments(self, heard, cues):
        """귀가 적은 사건에 감독의 정정과 추가를 반영한다. 정정은 가리킨 사건 하나에서 적은 항목만 덮는다.

        basis도 적은 그대로 덮는다. measured만 적으면 who를 다시 적었든 아니든 개인 반응에 쓰지 않는다."""
        rows = {}
        for i, m in enumerate(heard):
            where = f"music.moments[{i}]"
            if not m.get("id") or m["id"] in rows:
                self._stop(where, f"곡 안에서 하나뿐인 id가 필요하다: {m.get('id')}")
            rows[m["id"]] = self._moment(m, where)
        originals, fixed = set(rows), set()
        for i, c in enumerate(cues):
            where, target, own = f"plan.cues[{i}]", c.get("targetMomentId"), c.get("id")
            if bool(target) == bool(own):
                self._stop(where, "정정은 targetMomentId, 새 사건은 id 가운데 하나만 적는다")
            if c.get("who") and not c.get("basis"):
                self._stop(where, "who를 지목한 근거를 basis에 적는다")
            if own:
                if own in rows:
                    self._stop(where, f"이미 있는 id다: {own}")
                rows[own] = self._moment(c, where)
                continue
            if target not in originals:
                self._stop(where, f"음악 지도에 없는 사건이다: {target}. 이 곡의 연결을 다시 정한다")
            if target in fixed:
                self._stop(where, f"같은 사건을 두 번 정정했다: {target}")
            fixed.add(target)
            given = {k: v for k, v in c.items() if k != "targetMomentId"}
            if c.get("who"):
                given = {"candidates": None, **given}
            rows[target] = self._moment({**rows[target], **given}, where)
        return sorted(rows.values(), key=lambda m: m["at"])

    def _grid(self, music):
        """귀가 믿을 수 있다고 적은 구간의 박과 첫 박, 이어진 박의 묶음. 기록이 없거나 free인 구간은 비운다.

        묶음은 쓸 수 있는 구간이 맞닿은 동안만 잇는다. 그 사이가 아무리 짧아도 free, 기록 없음, 빈 acceptedBeats에서 끊는다."""
        beats, bars, runs, end = [], [], [], None
        for i, m in enumerate(self._ranges(music.get("meter"), "music.meter")):
            where, trust, own, first = f"music.meter[{i}]", m.get("trust"), m.get("acceptedBeats"), m.get("acceptedDownbeats")
            if trust not in ("bar", "beat", "free"):
                self._stop(where, f"trust는 bar, beat, free 가운데 하나다: {trust}")
            if (own and trust == "free") or (first and trust != "bar"):
                self._stop(where, f"trust가 {trust}인 구간에서는 이 목록을 쓸 수 없다")
            if trust == "free":
                continue
            for name, xs in (("acceptedBeats", own or []), ("acceptedDownbeats", first or [])):
                if not all(number(t) and m["from"] <= t < m["to"] for t in xs) or any(b <= a for a, b in zip(xs, xs[1:])):
                    self._stop(f"{where}.{name}", "구간 안의 시각을 시간순으로 적는다")
            inside = lambda xs: [t for t in xs or [] if m["from"] <= t < m["to"]]
            mine = inside(music.get("beats")) if own is None else own
            beats += mine
            if own is None or own:
                if m["from"] != end:
                    runs.append([])
                runs[-1] += mine
                end = m["to"]
            if first is not None:
                known = {round(t, 3) for t in mine}
                if any(round(t, 3) not in known for t in first):
                    self._stop(f"{where}.acceptedDownbeats", "이 구간에서 쓰는 박 가운데서 고른다")
                bars += first
            elif trust == "bar" and own is None:
                bars += inside(music.get("downbeats"))
        return beats, bars, [r for r in runs if r]

    # 결과 -------------------------------------------------------------------
    def follow(self, value, where="follow"):
        """확인한 (사람, 악기, 방식)."""
        if value is not None and not isinstance(value, dict):
            self._stop(where, "{\"who\": \"P01\", \"instrument\": \"…\", \"mode\": \"hit\"}처럼 적는다")
        f = value or {}
        who, name, mode = f.get("who"), f.get("instrument"), f.get("mode") or "hit"
        if mode not in MODES:
            self._stop(where, f"mode는 {', '.join(MODES)} 가운데 하나다: {mode}")
        if who is not None:
            self._people([who], f"{where}.who")
            if name:
                self._plays([who], name, f"{where}.instrument")
        elif name:
            self._stop(where, "악기만으로는 소리를 고를 수 없다. who를 함께 적는다")
        return who, name, mode

    def select(self, follow=None):
        """follow가 고른 곡 전체의 사건 [{t, end?, strength}]. 시간순이고, 같은 순간에 겹친 기록은 하나로 합친다."""
        who, name, mode = key = self.follow(follow)
        if key not in self._made:
            rows = {}
            for m in self.moments if mode != "manual" and (who or mode != "hit") else []:
                if who:
                    wanted = who in (m.get("who") or []) and (not name or m.get("instrument") == name) and proven(m.get("basis"))
                else:
                    wanted = m.get("scope") == "ensemble" and m.get("basis") != "inferred"
                if not wanted or (mode in SPANNED and m.get("end") is None):
                    continue
                at, strength = (m["at"], m["end"] if mode in SPANNED else None), m.get("strength")
                rows[at] = max(rows.get(at, 0), 1 if strength is None else strength)
            made = [{"t": t, **({} if end is None else {"end": end}), "strength": s} for (t, end), s in sorted(rows.items())]
            self._made[key] = self.hits if mode == "hit" and not who else made
        return self._made[key]

    def between(self, follow, start, stop, before):
        """start~stop초에 영향을 주는 사건. before초 전의 여운과 이미 시작된 구간도 넣는다."""
        rows = self.select(follow)
        if rows and "end" in rows[0]:
            return [e for e in rows if e["t"] < stop and e["end"] > start - before]
        a, b = (bisect_left(rows, t, key=lambda e: e["t"]) for t in (start - before, stop))
        return rows[a:b]

    def shots(self, shots):
        """샷마다 엔진이 쓸 reactions를 붙인다. 전환 동안에는 앞 샷도 화면에 남으므로 그만큼 더 넣는다."""
        ends = [s["at"] + (s.get("transition") or {}).get("dur", 0) for s in shots[1:]] + [self.duration]
        return [{**s, "reactions": self.between(s.get("follow"), s["at"], end + .1, TAIL)} for s, end in zip(shots, ends)]

    def cue(self, follow, start, stop):
        """그래픽 하나가 받는 음악. 시간은 그래픽이 시작된 뒤의 초로 바꾼다.

        bake.py의 프레임 시각처럼 반올림하지 않아야 엔진과 같은 프레임에서 반응한다. beatRuns는 beat()가 박 사이를 이을 때만 쓴다."""
        since = lambda t: t - start
        lo, hi = start - .6, stop + .1
        near = lambda xs: [since(t) for t in xs if lo <= t <= hi]
        hits = [{k: v if k == "strength" else since(v) for k, v in e.items()} for e in self.between(follow, start, hi, TAIL)]
        runs = []
        for run in self.runs:
            if run[-1] >= lo and run[0] <= hi:         # beats의 범위에, 이어진 바로 앞뒤의 박을 하나씩 더한다
                a = min(bisect_left(run, lo), max(0, bisect_right(run, start) - 1))
                b = max(bisect_right(run, hi), bisect_left(run, stop) + 1)
                runs.append([since(t) for t in run[a:b]])
        return {"follow": {**(follow or {}), "mode": self.follow(follow)[2]}, "hits": hits, "beats": near(self.beats), "downbeats": near(self.downbeats), "beatRuns": runs}

    def record(self):
        """승인 비교에 넣을 편성. 다른 곡에만 나오는 사람은 넣지 않는다."""
        return {"format": 2, "lineup": sorted(self.lineup), "credits": self.credits, "people": {p: self.players[p] for p in {*self.lineup, *self.credits, *self.shown}}}
