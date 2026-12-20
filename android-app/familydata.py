"""Family tree data: storage, generations and relationships (no UI code here)."""
import csv
import io
import json
import os
import time
import uuid

FIELDS = ["name", "gender", "spouse", "spouse_job", "parent", "born", "died",
          "job", "now", "home", "blood", "phone", "notes"]
BLOOD_GROUPS = ["", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
GEN_NAMES = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh"]


class FamilyStore:
    def __init__(self, folder):
        self.path = os.path.join(folder, "family.json")
        self.title = "Kidav and Kidakkal family tree"
        self.people = {}
        self.load()

    # ---------- saving ----------
    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            self.title = data.get("title") or self.title
            self.people = {p["id"]: p for p in data.get("people", []) if p.get("id")}
        except (OSError, ValueError):
            self.people = {}

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.backup_dict(), f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)

    def backup_dict(self):
        return {"title": self.title, "people": list(self.people.values())}

    def backup_text(self):
        return json.dumps(self.backup_dict(), ensure_ascii=False)

    def restore_text(self, text):
        """Replace everything with a backup. Raises ValueError if the text is not a backup."""
        data = json.loads(text)
        people = data.get("people")
        if not isinstance(people, list):
            raise ValueError("This is not a family tree backup.")
        clean = {}
        for p in people:
            if isinstance(p, dict) and p.get("id") and p.get("name"):
                clean[str(p["id"])] = {k: str(p.get(k, "") or "") for k in FIELDS + ["id"]}
                clean[str(p["id"])]["created"] = p.get("created", 0)
        self.people = clean
        self.title = str(data.get("title") or self.title)
        self.save()
        return len(clean)

    # ---------- editing ----------
    def upsert(self, person):
        pid = person.get("id") or uuid.uuid4().hex[:10]
        old = self.people.get(pid, {})
        rec = {k: str(person.get(k, "") or "").strip() for k in FIELDS}
        rec["id"] = pid
        rec["created"] = old.get("created") or time.time()
        if rec["parent"] and (rec["parent"] == pid or rec["parent"] in self.descendant_ids(pid)):
            raise ValueError("A person cannot be the child of their own descendant.")
        self.people[pid] = rec
        self.save()
        return pid

    def delete(self, pid):
        if self.children(pid):
            raise ValueError("Remove or move their children first.")
        self.people.pop(pid, None)
        self.save()

    # ---------- tree logic ----------
    def get(self, pid):
        return self.people.get(pid)

    def _sort_key(self, p):
        born = p.get("born", "")
        return (int(born) if born[:4].isdigit() else 9999, p.get("created", 0))

    def children(self, pid):
        return sorted((p for p in self.people.values() if p.get("parent") == pid),
                      key=self._sort_key)

    def roots(self):
        return sorted((p for p in self.people.values()
                       if not p.get("parent") or p["parent"] not in self.people),
                      key=self._sort_key)

    def descendant_ids(self, pid):
        out, stack = set(), [pid]
        while stack:
            for c in self.children(stack.pop()):
                if c["id"] not in out:
                    out.add(c["id"])
                    stack.append(c["id"])
        return out

    def chain(self, p):
        """The person, their parent, grandparent ... up to the eldest."""
        out, seen = [], set()
        while p and p["id"] not in seen:
            out.append(p)
            seen.add(p["id"])
            p = self.people.get(p.get("parent"))
        return out

    def generation(self, p):
        return len(self.chain(p))

    def tree_order(self):
        """Everyone, depth first, each with their generation."""
        out, seen = [], set()

        def walk(p):
            if p["id"] in seen:
                return
            seen.add(p["id"])
            out.append(p)
            for c in self.children(p["id"]):
                walk(c)
        for r in self.roots():
            walk(r)
        for p in self.people.values():
            walk(p)
        return out

    def parents_text(self, p):
        par = self.people.get(p.get("parent"))
        if not par:
            return ""
        return f"{par['name']} & {par['spouse']}" if par.get("spouse") else par["name"]

    # ---------- relationship ----------
    def relation(self, a_id, b_id):
        """Return a sentence saying what B is to A."""
        A, B = self.people.get(a_id), self.people.get(b_id)
        if not A or not B:
            return "Pick two people."
        if A is B:
            return "Same person."
        ca, cb = self.chain(A), self.chain(B)
        ids_b = [p["id"] for p in cb]
        dA = dB = -1
        for i, p in enumerate(ca):
            if p["id"] in ids_b:
                dA, dB = i, ids_b.index(p["id"])
                break
        if dA < 0:
            return f"{A['name']} and {B['name']} are on separate branches that are not joined in this tree."
        f = B.get("gender") == "Female"

        def g(m, w):
            return w if f else m

        def greats(n):
            return "great-" * max(0, n)
        if dA == 0:
            r = g("son", "daughter") if dB == 1 else greats(dB - 2) + g("grandson", "granddaughter")
        elif dB == 0:
            r = g("father", "mother") if dA == 1 else greats(dA - 2) + g("grandfather", "grandmother")
        elif dA == 1 and dB == 1:
            r = g("brother", "sister")
        elif dA == 1:
            r = ("" if dB == 2 else greats(dB - 3) + "grand-") + g("nephew", "niece")
        elif dB == 1:
            r = ("" if dA == 2 else greats(dA - 3) + "grand-") + g("uncle", "aunt")
        else:
            d, rm = min(dA, dB) - 1, abs(dA - dB)
            ords = ["", "first", "second", "third", "fourth", "fifth"]
            r = f"{ords[d] if d < len(ords) else str(d) + 'th'} cousin"
            if rm:
                r += " " + {1: "once", 2: "twice"}.get(rm, f"{rm} times") + " removed"
        top = ca[dA]
        path = " > ".join([p["name"] for p in ca[:dA + 1]] + [p["name"] for p in reversed(cb[:dB])])
        common = top["name"] + (f" & {top['spouse']}" if top.get("spouse") else "")
        return f"{B['name']} is {A['name']}'s {r}.\n\nLine: {path}\nCommon ancestor: {common}"

    # ---------- reports ----------
    COLUMNS = [("Generation", None), ("Name", "name"), ("Gender", "gender"),
               ("Husband / Wife", "spouse"), ("Spouse profession", "spouse_job"),
               ("Child of", None), ("Year of birth", "born"), ("Date of death", "died"),
               ("Profession", "job"), ("Present location", "now"),
               ("Permanent location", "home"), ("Blood group", "blood"),
               ("Phone", "phone"), ("Notes", "notes")]

    def rows(self):
        for p in self.tree_order():
            row = []
            for head, key in self.COLUMNS:
                if head == "Generation":
                    row.append(self.generation(p))
                elif head == "Child of":
                    row.append(self.parents_text(p))
                else:
                    row.append(p.get(key, ""))
            yield row

    def to_csv(self):
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow([h for h, _ in self.COLUMNS])
        w.writerows(self.rows())
        return buf.getvalue()

    def to_text(self):
        """A readable list for sharing on WhatsApp."""
        lines = [f"*{self.title}*", ""]
        for p in self.tree_order():
            g = self.generation(p)
            bits = [p["name"]]
            if p.get("spouse"):
                bits.append(f"{'wife' if p.get('gender') != 'Female' else 'husband'} {p['spouse']}")
            extra = [x for x in (p.get("job"), p.get("now"), p.get("blood"), p.get("phone")) if x]
            line = "  " * (g - 1) + f"{g}. " + ", ".join(bits)
            if extra:
                line += " (" + " | ".join(extra) + ")"
            lines.append(line)
        return "\n".join(lines)

    def summary(self):
        counts = {}
        for p in self.people.values():
            counts[self.generation(p)] = counts.get(self.generation(p), 0) + 1
        return counts
