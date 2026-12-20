"""Kidav and Kidakkal family tree - Android app written in Python with Kivy."""
from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex as hexc, platform

from familydata import BLOOD_GROUPS, GEN_NAMES, FamilyStore

DEEP = hexc("#173f30")
ACCENT = hexc("#f2a516")
BG = hexc("#f4f7f2")
INK = hexc("#14221c")
MUTE = hexc("#5a6b63")
GEN_COLORS = [hexc(c) for c in ("#1f6b4d", "#2f8a63", "#c9861a", "#b4533c", "#6b5bb0")]
Window.clearcolor = BG
Window.softinput_mode = "below_target"


def gen_color(g):
    return GEN_COLORS[min(g, len(GEN_COLORS)) - 1]


# ---------- small widgets ----------
class Text(Label):
    """A label that wraps and grows to fit its text."""
    def __init__(self, text="", size=15, color=INK, bold=False, **kw):
        super().__init__(text=text, font_size=sp(size), color=color, bold=bold,
                         halign="left", valign="middle", size_hint_y=None, markup=True, **kw)
        self.bind(width=lambda *_: setattr(self, "text_size", (self.width, None)),
                  texture_size=lambda *_: setattr(self, "height", self.texture_size[1] + dp(4)))


def btn(text, on_press, bg=DEEP, fg=(1, 1, 1, 1), **kw):
    kw.setdefault("height", dp(46))
    b = Button(text=text, background_normal="", background_color=bg, color=fg,
               font_size=sp(15), bold=True, size_hint_y=None, **kw)
    b.bind(on_press=lambda *_: on_press())
    return b


class Card(BoxLayout):
    def __init__(self, color=(1, 1, 1, 1), stripe=None, **kw):
        super().__init__(orientation="vertical", size_hint_y=None, padding=[dp(14), dp(10)],
                         spacing=dp(4), **kw)
        self.bind(minimum_height=self.setter("height"))
        with self.canvas.before:
            Color(*color)
            self._bg = RoundedRectangle(radius=[dp(12)])
            if stripe:
                Color(*stripe)
                self._st = RoundedRectangle(radius=[dp(12), 0, 0, dp(12)])
        self.bind(pos=self._draw, size=self._draw)
        self._stripe = stripe

    def _draw(self, *_):
        self._bg.pos, self._bg.size = self.pos, self.size
        if self._stripe:
            self._st.pos, self._st.size = self.pos, (dp(6), self.height)


def field(label, value="", multiline=False, input_type="text"):
    box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(2))
    box.add_widget(Text(label, size=13, color=MUTE, bold=True))
    ti = TextInput(text=value, multiline=multiline, font_size=sp(16), input_type=input_type,
                   size_hint_y=None, height=dp(80) if multiline else dp(44),
                   write_tab=False, padding=[dp(10), dp(10)])
    box.add_widget(ti)
    box.bind(minimum_height=box.setter("height"))
    return box, ti


def spinner_field(label, values, value):
    box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(2))
    box.add_widget(Text(label, size=13, color=MUTE, bold=True))
    sp_ = Spinner(text=value, values=values, size_hint_y=None, height=dp(44), font_size=sp(15),
                  background_normal="", background_color=hexc("#e3ebe5"), color=INK)
    box.add_widget(sp_)
    box.bind(minimum_height=box.setter("height"))
    return box, sp_


def share_text(text, title="Share"):
    """Open Android's share sheet (WhatsApp, Gmail ...). On a computer, copy instead."""
    if platform == "android":
        from jnius import autoclass, cast
        Intent = autoclass("android.content.Intent")
        String = autoclass("java.lang.String")
        activity = autoclass("org.kivy.android.PythonActivity").mActivity
        intent = Intent()
        intent.setAction(Intent.ACTION_SEND)
        intent.putExtra(Intent.EXTRA_TEXT, cast("java.lang.CharSequence", String(text)))
        intent.setType("text/plain")
        chooser = Intent.createChooser(intent, cast("java.lang.CharSequence", String(title)))
        activity.startActivity(chooser)
        return True
    Clipboard.copy(text)
    return False


# ---------- the app ----------
class FamilyApp(App):
    title = "Family tree"

    def build(self):
        self.store = FamilyStore(self.user_data_dir)
        self.view = "tree"
        self.search = ""
        root = BoxLayout(orientation="vertical")

        head = Card(color=DEEP)
        head.padding = [dp(16), dp(14)]
        self.title_lbl = Text(size=24, color=(1, 1, 1, 1), bold=True)
        self.count_lbl = Text(size=13, color=hexc("#cfe3d8"))
        head.add_widget(self.title_lbl)
        head.add_widget(self.count_lbl)
        root.add_widget(head)

        tabs = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(4), padding=[dp(6), dp(4)])
        self.tab_btns = {}
        for key, name in (("tree", "Tree"), ("gen", "Generations"), ("rel", "Relation"),
                          ("more", "More")):
            b = btn(name, lambda k=key: self.show(k), bg=(1, 1, 1, 1), fg=MUTE)
            b.height = dp(42)
            self.tab_btns[key] = b
            tabs.add_widget(b)
        root.add_widget(tabs)

        self.scroll = ScrollView(do_scroll_x=False)
        self.body = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8),
                              padding=[dp(12), dp(8), dp(12), dp(90)])
        self.body.bind(minimum_height=self.body.setter("height"))
        self.scroll.add_widget(self.body)
        root.add_widget(self.scroll)

        add = btn("+ Add person", lambda: self.edit(None, ""), bg=ACCENT, fg=hexc("#1b1300"))
        add.height = dp(54)
        root.add_widget(add)
        self.refresh()
        return root

    # ---------- screens ----------
    def show(self, view):
        self.view = view
        self.refresh()
        self.scroll.scroll_y = 1

    def refresh(self):
        s = self.store
        self.title_lbl.text = s.title
        counts = s.summary()
        self.count_lbl.text = f"{len(s.people)} people  |  " + "  ".join(
            f"Gen {g}: {counts.get(g, 0)}" for g in range(1, 6))
        for k, b in self.tab_btns.items():
            b.background_color = DEEP if k == self.view else (1, 1, 1, 1)
            b.color = (1, 1, 1, 1) if k == self.view else MUTE
        self.body.clear_widgets()
        if not s.people and self.view != "more":
            self.empty()
            return
        {"tree": self.tree_view, "gen": self.gen_view, "rel": self.rel_view,
         "more": self.more_view}[self.view]()

    def empty(self):
        c = Card()
        c.add_widget(Text("Start with the eldest", size=22, bold=True))
        c.add_widget(Text("Add the first-generation ancestor with husband or wife. Then add "
                          "children, grandchildren, great-grandchildren and "
                          "great-great-grandchildren.", color=MUTE))
        self.body.add_widget(c)

    def person_card(self, p, indent=0, show_parent=False, buttons=True):
        s = self.store
        g = s.generation(p)
        wrap = BoxLayout(size_hint_y=None, padding=[dp(indent), 0, 0, 0])
        c = Card(stripe=gen_color(g))
        c.padding = [dp(18), dp(10), dp(12), dp(10)]
        wrap.add_widget(c)
        c.bind(height=lambda *_: setattr(wrap, "height", c.height))
        c.add_widget(Text(f"[color=#{_hex(gen_color(g))}]Gen {g}[/color]  {_esc(p['name'])}",
                          size=18, bold=True))
        if p.get("spouse"):
            who = "Husband" if p.get("gender") == "Female" else "Wife"
            extra = f" | {_esc(p['spouse_job'])}" if p.get("spouse_job") else ""
            c.add_widget(Text(f"{who}: [b]{_esc(p['spouse'])}[/b]{extra}", color=MUTE))
        details = []
        for key, lab in (("job", "Work"), ("now", "Lives in"), ("home", "Native"),
                         ("blood", "Blood"), ("phone", "Ph")):
            if p.get(key):
                details.append(f"{lab}: {_esc(p[key])}")
        if details:
            c.add_widget(Text("  |  ".join(details), size=14))
        meta = []
        if p.get("born"):
            meta.append("Born " + _esc(p["born"]))
        if p.get("died"):
            meta.append("Died " + _esc(p["died"]))
        if show_parent and s.parents_text(p):
            meta.append(("Daughter" if p.get("gender") == "Female" else "Son") + " of "
                        + _esc(s.parents_text(p)))
        kids = s.children(p["id"])
        if kids:
            meta.append(f"{len(kids)} {'children' if len(kids) > 1 else 'child'}")
        if p.get("notes"):
            meta.append(_esc(p["notes"]))
        if meta:
            c.add_widget(Text(" | ".join(meta), size=13, color=MUTE))
        if buttons:
            row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
            row.add_widget(btn("+ Child", lambda: self.edit(None, p["id"]),
                               bg=hexc("#e3ebe5"), fg=INK, height=dp(40)))
            row.add_widget(btn("Edit", lambda: self.edit(p["id"]),
                               bg=hexc("#e3ebe5"), fg=INK, height=dp(40)))
            c.add_widget(row)
        return wrap

    def tree_view(self):
        box, ti = field("Search name, place, profession or blood group", self.search)
        ti.bind(text=lambda _, v: self._search(v))
        self.body.add_widget(box)
        q = self.search.strip().lower()
        for p in self.store.tree_order():
            if q and not any(q in (p.get(k) or "").lower()
                             for k in ("name", "spouse", "job", "now", "home", "blood",
                                       "spouse_job")):
                continue
            g = self.store.generation(p)
            self.body.add_widget(self.person_card(p, indent=0 if q else (g - 1) * 14,
                                                  show_parent=bool(q)))

    def _search(self, v):
        self.search = v
        # rebuild the list below the search box only
        for w in self.body.children[:-1]:
            self.body.remove_widget(w)
        q = v.strip().lower()
        for p in self.store.tree_order():
            if q and not any(q in (p.get(k) or "").lower()
                             for k in ("name", "spouse", "job", "now", "home", "blood",
                                       "spouse_job")):
                continue
            g = self.store.generation(p)
            self.body.add_widget(self.person_card(p, indent=0 if q else (g - 1) * 14,
                                                  show_parent=bool(q)))

    def gen_view(self):
        s = self.store
        top = max([5] + [s.generation(p) for p in s.people.values()])
        for g in range(1, top + 1):
            people = [p for p in s.tree_order() if s.generation(p) == g]
            if g > 5 and not people:
                continue
            name = GEN_NAMES[g - 1] if g <= len(GEN_NAMES) else f"{g}th"
            self.body.add_widget(Text(f"[color=#{_hex(gen_color(g))}]{name} generation[/color]"
                                      f"  ({len(people)})", size=20, bold=True))
            if not people:
                self.body.add_widget(Text("No one added yet.", color=MUTE))
            for p in people:
                self.body.add_widget(self.person_card(p, show_parent=True))

    def rel_view(self):
        s = self.store
        order = s.tree_order()
        names = [f"{p['name']} (Gen {s.generation(p)})" for p in order]
        ids = [p["id"] for p in order]
        c = Card()
        a_box, a = spinner_field("Person", names, names[0])
        b_box, b = spinner_field("How is this person related?", names,
                                 names[1] if len(names) > 1 else names[0])
        ans = Text("", size=18, bold=True)

        def calc(*_):
            ans.text = _esc(s.relation(ids[names.index(a.text)], ids[names.index(b.text)]))
        a.bind(text=calc)
        b.bind(text=calc)
        for w in (a_box, b_box, ans):
            c.add_widget(w)
        calc()
        self.body.add_widget(c)

    def more_view(self):
        s = self.store
        c = Card()
        c.add_widget(Text("Share and backup", size=20, bold=True))
        c.add_widget(Text("Each phone keeps its own copy of the family. To give someone your "
                          "copy, use Share backup and ask them to use Restore backup.",
                          color=MUTE, size=14))
        for label, action in (
                ("Share family list (WhatsApp)", lambda: self.share(s.to_text(), "Family list")),
                ("Share as Excel table (CSV text)", lambda: self.share(s.to_csv(), "Excel table")),
                ("Share backup", lambda: self.share(s.backup_text(), "Family backup")),
                ("Restore backup", self.restore),
                ("Rename family", self.rename)):
            c.add_widget(btn(label, action))
        self.body.add_widget(c)

    # ---------- actions ----------
    def share(self, text, title):
        if not share_text(text, title):
            self.toast("Copied. Paste it where you need it.")

    def toast(self, msg):
        p = Popup(title="", separator_height=0, size_hint=(0.85, None), height=dp(140),
                  content=Text(msg, size=16, color=(1, 1, 1, 1)))
        p.open()

    def rename(self):
        box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        f, ti = field("Family name", self.store.title)
        box.add_widget(f)
        pop = Popup(title="Rename family", content=box, size_hint=(0.92, None), height=dp(260))

        def ok():
            if ti.text.strip():
                self.store.title = ti.text.strip()
                self.store.save()
            pop.dismiss()
            self.refresh()
        box.add_widget(btn("Save", ok))
        pop.open()

    def restore(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        box.add_widget(Text("Paste the backup text you received. This replaces the family "
                            "on this phone.", size=14))
        ti = TextInput(text="", font_size=sp(14))
        box.add_widget(ti)
        msg = Text("", color=hexc("#c0392b"), size=14)
        box.add_widget(msg)
        pop = Popup(title="Restore backup", content=box, size_hint=(0.95, 0.8))

        def paste():
            ti.text = Clipboard.paste() or ""

        def ok():
            try:
                n = self.store.restore_text(ti.text)
            except (ValueError, AttributeError) as e:
                msg.text = f"Could not restore: {e}"
                return
            pop.dismiss()
            self.refresh()
            self.toast(f"Restored {n} people.")
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        row.add_widget(btn("Paste", paste, bg=hexc("#e3ebe5"), fg=INK))
        row.add_widget(btn("Restore", ok))
        box.add_widget(row)
        pop.open()

    def edit(self, pid, parent=""):
        s = self.store
        p = dict(s.get(pid)) if pid else {"parent": parent, "gender": "Male"}
        blocked = s.descendant_ids(pid) | {pid} if pid else set()
        choices = [x for x in s.tree_order() if x["id"] not in blocked]
        parent_names = ["None (first generation)"] + [
            f"{x['name']}{' & ' + x['spouse'] if x.get('spouse') else ''} (Gen {s.generation(x)})"
            for x in choices]
        parent_ids = [""] + [x["id"] for x in choices]

        form = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8),
                         padding=[dp(4), dp(4)])
        form.bind(minimum_height=form.setter("height"))
        widgets = {}

        def add_text(key, label, **kw):
            b, w = field(label, p.get(key, ""), **kw)
            widgets[key] = w
            form.add_widget(b)

        def add_spin(key, label, values, value):
            b, w = spinner_field(label, values, value)
            widgets[key] = w
            form.add_widget(b)

        add_text("name", "Name")
        add_spin("gender", "Gender", ["Male", "Female"], p.get("gender") or "Male")
        add_text("spouse", "Husband / wife")
        add_text("spouse_job", "Spouse's profession")
        cur = p.get("parent", "")
        add_spin("parent", "Child of", parent_names,
                 parent_names[parent_ids.index(cur)] if cur in parent_ids else parent_names[0])
        add_text("born", "Year of birth", input_type="number")
        add_text("died", "Date of death (if any)")
        add_text("job", "Profession")
        add_text("now", "Present location")
        add_text("home", "Permanent location (native place)")
        add_spin("blood", "Blood group", ["-"] + BLOOD_GROUPS[1:], p.get("blood") or "-")
        add_text("phone", "Phone", input_type="tel")
        add_text("notes", "Notes", multiline=True)
        err = Text("", color=hexc("#c0392b"), size=14)
        form.add_widget(err)

        outer = BoxLayout(orientation="vertical", spacing=dp(8))
        sv = ScrollView(do_scroll_x=False)
        sv.add_widget(form)
        outer.add_widget(sv)
        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        title = "Edit person" if pid else (
            f"Add child of {s.get(parent)['name']}" if parent and s.get(parent) else "Add person")
        pop = Popup(title=title, content=outer, size_hint=(0.96, 0.94), title_size=sp(18))

        def save():
            data = {k: w.text for k, w in widgets.items()}
            data["parent"] = parent_ids[parent_names.index(data["parent"])]
            if data["blood"] == "-":
                data["blood"] = ""
            if not data["name"].strip():
                err.text = "Please enter a name."
                return
            data["id"] = pid
            try:
                s.upsert(data)
            except ValueError as e:
                err.text = str(e)
                return
            pop.dismiss()
            self.refresh()

        armed = {"on": False}

        def delete():
            if s.children(pid):
                err.text = "Remove or move their children first."
                return
            if not armed["on"]:
                armed["on"] = True
                del_btn.text = "Tap again to delete"
                return
            s.delete(pid)
            pop.dismiss()
            self.refresh()

        row.add_widget(btn("Save", save))
        row.add_widget(btn("Cancel", pop.dismiss, bg=hexc("#e3ebe5"), fg=INK))
        if pid:
            del_btn = btn("Delete", delete, bg=hexc("#f6d5cf"), fg=hexc("#9b2c1f"))
            row.add_widget(del_btn)
        outer.add_widget(row)
        pop.open()


def _hex(c):
    return "".join(f"{int(v * 255):02x}" for v in c[:3])


def _esc(text):
    """Stop names with [ ] & from being read as Kivy markup."""
    return str(text).replace("&", "&amp;").replace("[", "&bl;").replace("]", "&br;")


if __name__ == "__main__":
    FamilyApp().run()
