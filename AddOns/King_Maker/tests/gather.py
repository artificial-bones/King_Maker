# Gather (was Gather King), with Scanner and without it: /gt marking, undo, delete, auto-tagging from harvests,
# pin counts and menus, profiles, guild sync, fade and hide-near, new Forever gatherables, loot stats, prices via
# Scanner, /gt ledger (the Farm Tracker now), the Gathering page, the crown's quick actions and settings, export/import and
# the 1.x migrations.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from km import fresh, last, outputs

EXTRA = """
-- Finders: a KM.UI button by its label (optionally only inside root), a check by its label.
function UNDER(f, root) while f do if f == root then return true end f = f.parent end return false end
function BTN(text, root) for _, f in ipairs(FRAMES) do if type(rawget(f, "label")) == "table" and f.label.text == text and f.SetLabel and (not root or UNDER(f, root)) then return f end end end
function BTNS(text) local r = {} for _, f in ipairs(FRAMES) do if type(rawget(f, "label")) == "table" and f.label.text == text and f.SetLabel then r[#r+1] = f end end return r end
function CHECK(text) for _, f in ipairs(FRAMES) do if type(rawget(f, "label")) == "table" and f.label.text == text and f.SetChecked and rawget(f, "mark") then return f end end end
function DELBTN(text, scope) for _, f in ipairs(FRAMES) do if rawget(f, "scope") == scope and f.label.text == text then return f end end end
function PIN(name) for _, f in ipairs(FRAMES) do if f.node and f.node.n == name then return f end end end
"""


def load(only=("Scanner", "Gather", "Tracker"), **kw):
    L, KM = fresh(only=list(only), extra=EXTRA + kw.pop("extra", ""), **kw)
    return L, KM, KM.mods.Gather


def fonts(L, prefix):
    fs = L.eval("FONTS")
    for i in range(len(fs), 0, -1):
        t = fs[i].text
        if t and prefix in t and fs[i].shown != False:
            return t


def texts(L):
    return list(L.eval("TEXTS()").values())


L, KM, ns = load()
gt = L.eval("SlashCmdList.GATHERKING")
def nodes(): return L.eval("#(GatherKingDB.nodes[1423] or {})")
assert L.eval("GatherKingMinimapButton") is None, "no minimap button of its own"
assert L.eval("SETTINGS.panels['Gather King']") is None, "no Blizzard settings panel of its own"
assert L.eval("GatherKingDB.ui.button") is None and L.eval("GatherKingDB.version") == 4
gt("mine (thorium)")
assert nodes() == 1
n = L.eval("GatherKingDB.nodes[1423][1]"); assert n.n == "Thorium" and n.item == 10620 and n.t == "mine"
gt("mine thorium"); assert "already marked" in last(L); assert nodes() == 1
L.execute("PLAYER.x = 0.50")
gt("herb black lotus"); assert nodes() == 2
assert L.eval("GatherKingDB.nodes[1423][2].n") == "Black Lotus"
L.execute("PLAYER.x = 0.60")
gt("mine dark iron ore"); assert L.eval("GatherKingDB.nodes[1423][3].n") == "Dark Iron"
L.execute("PLAYER.x = 0.70")
gt("fish"); assert L.eval("GatherKingDB.nodes[1423][4].n") is None
gt("fish weird pool name"); assert L.eval("GatherKingDB.nodes[1423][4].n") == "Weird Pool Name"
L.execute("PLAYER.x = 0.80")
gt("peacebloom"); assert L.eval("GatherKingDB.nodes[1423][5].t") == "herb"
assert L.eval("PINS.world") == 5 and L.eval("PINS.mini") == 5
# pins use the ring texture from King Maker's own folder, and keep the 1.x HereBeDragons owner key
assert L.eval("(function() for _, f in ipairs(FRAMES) do if f.hollow then return f.hollow.texture end end end)()") == "Interface\\AddOns\\King_Maker\\Textures\\ring"
assert L.eval("(function() for f, e in pairs(WORLD) do return e.ref end end)()") == "gather_king"
gt("hide fish"); assert L.eval("PINS.world") == 4
gt("show all"); assert L.eval("PINS.world") == 5
gt("undo"); assert nodes() == 4
L.execute("PLAYER.x = 0.701")
gt("remove"); assert nodes() == 3
gt("list"); assert "marker(s) in Eastern Plaguelands" in L.eval("OUTPUT[#OUTPUT - 3]")
# auto-record
L.execute("PLAYER.x = 0.30")
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 2575); LOOT = {"|cff|Hitem:2776::|h[Gold Ore]|h|r", "|Hitem:7909|h"}; FIRE("LOOT_OPENED")')
assert L.eval("GatherKingDB.nodes[1423][4].n") == "Gold"
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 7620); FIRE("LOOT_OPENED")'); assert nodes() == 4
gt("auto off")
L.execute("PLAYER.x = 0.20")
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 2366); FIRE("LOOT_OPENED")'); assert nodes() == 4
# right-click menu on a world map pin
L.execute("PLAYER.x = 0.302"); gt("mine gold")  # duplicate of auto-added gold, stays 4
assert nodes() == 4
pin = L.eval("PIN('Gold')")
pin.scripts.OnMouseUp(pin, "RightButton"); menu = L.eval("MENU")
assert [menu[i].text for i in range(1, len(menu) + 1)] == ["Delete this node"]
menu[1].fn(); assert nodes() == 3
gt("undo"); assert nodes() == 4
gt("clear zone"); assert nodes() == 4  # no chat command for bulk delete
# the Gathering page replaces the settings panel: bulk deletes live there
gt("settings"); assert KM.CurrentPage() == "gathering" and not KM.errorShown, last(L)
L.execute('DELBTN("Mining", "zone"):Click()'); assert "Delete Mining markers in Eastern Plaguelands" in L.eval("POPUPS[#POPUPS].arg1")
assert nodes() == 1
gt("undo"); assert nodes() == 4
L.execute('DELBTN("All types", "all"):Click()'); assert nodes() == 0 and "EVERY zone" in L.eval("POPUPS[#POPUPS].arg1")
gt("undo"); assert nodes() == 4
L.execute("PLAYER.x = 0.5"); gt("delete nearby"); assert nodes() == 3
L.execute("SHIFT = true")
pin = L.eval("PIN('Gold')")
pin.scripts.OnMouseUp(pin, "RightButton"); assert nodes() == 2
# profiles: switch, filters, per-profile recording
L.execute("SHIFT = false"); gt("auto on")
gt("profile new Thorium run"); assert L.eval("GatherKingDB.active") == "Thorium run"
gt("only thorium"); assert L.eval("PINS.world") == 1  # only the Thorium marker shows
gt("profile default"); assert L.eval("GatherKingDB.active") == "Default" and L.eval("PINS.world") == 2
gt("profile thorium run"); assert L.eval("PINS.world") == 1
gt("only all"); assert L.eval("PINS.world") == 2
gt("only mithril, dark iron"); assert L.eval("PINS.world") == 1
L.execute("GatherKingDB.profiles['Thorium run'].record.herb = false; PLAYER.x = 0.9")
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 2366); LOOT = {"|Hitem:2447|h"}; FIRE("LOOT_OPENED")'); assert nodes() == 2
gt("profile Default")
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 2366); FIRE("LOOT_OPENED")'); assert nodes() == 3
gt("profile delete Default"); assert "can't be deleted" in last(L) and L.eval("GatherKingDB.profiles.Default") is not None
gt("profile delete thorium run"); assert L.eval("GatherKingDB.profiles['Thorium run']") is None
gt("profile"); assert "Profiles (active: Default)" in L.eval("OUTPUT[#OUTPUT - 1]")
KM.Show("gathering"); assert not KM.errorShown, last(L)
gt("opacity 30"); assert abs(L.eval("GatherKingDB.profiles.Default.minimapAlpha") - 0.3) < 1e-9
gt("opacity 5"); assert abs(L.eval("GatherKingDB.profiles.Default.minimapAlpha") - 0.3) < 1e-9
print("MARKERS OK")

# ---- guild sync ----
L.execute("RUN_TIMERS(); SENT = {}")
L.execute("PLAYER.x = 0.11"); gt("mine copper")
L.execute("RUN_TIMERS()")
sent = L.eval("SENT"); assert len(sent) == 1 and sent[1].chan == "GUILD" and sent[1].text.startswith("N1423,m,1100,6210,Copper"), sent[1].text
# receive two new markers from a guildmate, one duplicate
L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "N1423,h,2000,2000,Peacebloom;1423,m,1100,6210,Copper;1440,f,5000,5000,", "GUILD", "Bob-Realm")')
L.execute("RUN_TIMERS()"); assert "Bob" not in last(L), "guild sharing is silent (2.20.1)"
before = nodes()
assert L.eval("#GatherKingDB.nodes[1440]") == 1
shared = L.eval("(function() for _, n in ipairs(GatherKingDB.nodes[1423]) do if n.from == 'Bob' then return n end end end)()")
assert shared.n == "Peacebloom" and shared.item == 2447
# deleted markers don't come back via sync
L.execute("PLAYER.x = 0.2; PLAYER.y = 0.2"); gt("delete nearby")
assert nodes() == before - 1
L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "N1423,h,2001,2001,Peacebloom", "GUILD", "Bob-Realm")'); L.execute("RUN_TIMERS()")
assert nodes() == before - 1
# but marking it yourself again works, and undo clears the tombstone
gt("herb peacebloom"); assert nodes() == before
# hide shared per profile
w = L.eval("PINS.world"); gt("profile new Mine only"); L.execute("GatherKingDB.profiles['Mine only'].showShared = false"); gt("size 16")
assert L.eval("PINS.world") == w - 1, (L.eval("PINS.world"), w)
gt("profile Default")
# old hello (gather_king 1.x): a claim on the guild channel, then our list whispered back, once
def sent_list():
    s = L.eval("SENT"); return [s[i] for i in range(1, len(s) + 1)]
def heard(text, sender, chan="GUILD"):
    L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "%s", "%s", "%s")' % (text, chan, sender))
def all_nodes():
    return sum(len(L.eval("GatherKingDB.nodes")[m]) for m in L.eval("GatherKingDB.nodes").keys())
def n_entries(msgs):
    return sum(len(m.text[1:].split(";")) for m in msgs if m.text.startswith("N"))
L.execute("SENT = {}")
heard("H", "Amy-Realm"); L.execute("RUN_TIMERS()")
sent = sent_list(); assert sent[0].chan == "GUILD" and sent[0].text == "CAmy", sent[0].text
assert all(m.chan == "WHISPER" and m.target == "Amy-Realm" for m in sent[1:])
assert n_entries(sent) == all_nodes(), n_entries(sent)
L.execute("SENT = {}"); heard("H", "Amy-Realm"); L.execute("RUN_TIMERS()"); assert len(sent_list()) == 0
# a guildmate said they're answering: we stay quiet
L.execute("SENT = {}"); heard("H", "Zed-Realm"); heard("CZed", "Bob-Realm"); L.execute("RUN_TIMERS()"); assert len(sent_list()) == 0
# own messages ignored, sync off ignores incoming
L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "N1450,m,100,100,Tin", "GUILD", "Jay-Realm")'); assert L.eval("GatherKingDB.nodes[1450]") is None
gt("sync off"); L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "N1450,m,100,100,Tin", "GUILD", "Bob-Realm")'); assert L.eval("GatherKingDB.nodes[1450]") is None
gt("sync on"); L.execute("RUN_TIMERS()")

# fingerprints: sync now (and login, and every half hour) posts one short message, not the list
L.execute("SENT = {}"); gt("sync now"); L.execute("RUN_TIMERS()")
sent = sent_list(); assert len(sent) == 1 and sent[0].chan == "GUILD" and sent[0].text.startswith("Q"), sent
fp = sent[0].text[1:]
assert "Asked guildmates online" in last(L)
# the same fingerprint from a guildmate: nobody answers
L.execute("SENT = {}"); heard("Q" + fp, "Bob-Realm"); L.execute("RUN_TIMERS()"); assert len(sent_list()) == 0
# a brand-new member gets the whole list straight away, split under the size limit
L.execute("for i = 1, 60 do table.insert(GatherKingDB.nodes[1423], { t = 'mine', n = 'Thorium', x = i / 100, y = 0.9 }) end")
L.execute("SENT = {}"); heard("Q0:0", "Newt-Realm"); L.execute("RUN_TIMERS()")
sent = sent_list(); assert sent[0].text == "CNewt" and len(sent) > 4
assert all(m.chan == "WHISPER" and m.target == "Newt-Realm" and len(m.text) <= 240 for m in sent[1:])
assert n_entries(sent) == all_nodes()
# the same two lists aren't compared twice in a session
L.execute("SENT = {}"); heard("Q0:0", "Newt-Realm"); L.execute("RUN_TIMERS()"); assert len(sent_list()) == 0

# answering someone with a different list: our fingerprint per zone, then their W asks for zones
L.execute("SENT = {}"); heard("Q5:abc", "Cal-Realm"); L.execute("RUN_TIMERS()")
sent = sent_list(); assert sent[0].text == "CCal" and sent[-1].text == "E" and sent[-1].target == "Cal-Realm"
zones = ";".join(m.text[1:] for m in sent if m.text.startswith("R"))
assert "1423:" in zones and "1440:" in zones and not any(m.text.startswith("N") for m in sent)
L.execute("SENT = {}"); heard("W1440", "Cal-Realm", "WHISPER"); L.execute("RUN_TIMERS()")
sent = sent_list(); assert n_entries(sent) == L.eval("#GatherKingDB.nodes[1440]") and sent[0].text.startswith("N1440,")
# a W from someone we aren't answering is ignored
L.execute("SENT = {}"); heard("W1423", "Eve-Realm", "WHISPER"); L.execute("RUN_TIMERS()"); assert len(sent_list()) == 0

# asking: a guildmate's zone fingerprints come back; we send our markers where they differ and ask for theirs
L.execute("SENT = {}"); gt("sync now"); L.execute("RUN_TIMERS(); SENT = {}")
z1440 = ns.SyncFingerprint()[0][1440]
def b36(n):
    s = ""
    while True:
        n, d = divmod(int(n), 36); s = "0123456789abcdefghijklmnopqrstuvwxyz"[d] + s
        if n == 0: return s
heard("R1440:%s:%s;1423:1:1" % (b36(z1440.n), b36(z1440.h)), "Dee-Realm", "WHISPER")
heard("R1999:3:zz", "Dee-Realm", "WHISPER"); heard("E", "Dee-Realm", "WHISPER"); L.execute("RUN_TIMERS()")
sent = sent_list()
assert sent[0].text == "W1423,1999" and sent[0].target == "Dee-Realm", sent[0].text
assert n_entries(sent) == L.eval("#GatherKingDB.nodes[1423]") and all(m.text.startswith(("N1423,", "W", "S")) for m in sent)
# zone fingerprints nobody asked for are ignored
L.execute("SENT = {}"); heard("R1999:3:zz", "Eve-Realm", "WHISPER"); heard("E", "Eve-Realm", "WHISPER"); L.execute("RUN_TIMERS()")

# the same node marked by two people settles on the smaller coordinates, so both lists match
L.execute("GatherKingDB.nodes[1460] = { { t = 'herb', n = 'Peacebloom', x = 0.5012, y = 0.5 } }")
before_fp = ns.SyncFingerprint()[1]
heard("N1460,h,5030,5000,Peacebloom", "Bob-Realm"); L.execute("RUN_TIMERS()")
assert L.eval("GatherKingDB.nodes[1460][1].x") == 0.5012 and ns.SyncFingerprint()[1] == before_fp
heard("N1460,h,5000,5001,Peacebloom", "Bob-Realm"); L.execute("RUN_TIMERS()")
assert L.eval("#GatherKingDB.nodes[1460]") == 1 and L.eval("GatherKingDB.nodes[1460][1].x") == 0.5
# a deleted spot settles too, and still counts in the fingerprint
L.execute("GatherKingDB.deleted[1461] = { { t = 'mine', x = 0.3002, y = 0.3 } }")
heard("N1461,m,3000,3000,Copper", "Bob-Realm"); L.execute("RUN_TIMERS()")
assert L.eval("GatherKingDB.nodes[1461]") is None and L.eval("GatherKingDB.deleted[1461][1].x") == 0.3
assert ns.SyncFingerprint()[0][1461].n == 1
print("SYNC OK")

# ---- harvest fade + hide near ----
gt("opacity 100"); L.execute("PLAYER.x = 0.6; PLAYER.y = 0.6"); gt("mine thorium")
def pins_for(name):
    return L.eval("(function() local r = {} for _, f in ipairs(FRAMES) do if f.node and f.node.n == '%s' and f.node.x == 0.6 and f.node.y == 0.6 then r[#r+1] = f end end return r end)()" % name)
mm = [p for p in pins_for("Thorium").values() if p.isMinimap]; wmp = [p for p in pins_for("Thorium").values() if not p.isMinimap]
assert mm[0].alpha == 1 and wmp[0].alpha == 1
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 2575); LOOT = {"|Hitem:10620|h"}; LOOTINFO = {}; FIRE("LOOT_OPENED")')
mm = [p for p in pins_for("Thorium").values() if p.isMinimap]; wmp = [p for p in pins_for("Thorium").values() if not p.isMinimap]
assert abs(wmp[0].alpha - 0.4) < 1e-9 and abs(mm[0].alpha - 0.4) < 1e-9, (wmp[0].alpha, mm[0].alpha)
# auto off still stamps harvests on existing markers
gt("auto off"); L.execute("NOW = NOW + 600"); gt("size 16")
assert pins_for("Thorium")[1].alpha == 1
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 2575); FIRE("LOOT_OPENED")'); assert abs(pins_for("Thorium")[1].alpha - 0.4) < 1e-9
gt("auto on")
L.execute("NOW = NOW + 600; DIST = 5"); gt("size 16")
mm = [p for p in pins_for("Thorium").values() if p.isMinimap]; wmp = [p for p in pins_for("Thorium").values() if not p.isMinimap]
assert mm[0].alpha == 0 and mm[0].mouse == False and wmp[0].alpha == 1
L.execute("DIST = 100"); gt("button"); assert "/km button" in last(L)
print("FADE/NEAR OK")

# ---- new Forever gatherables ----
L.execute("PLAYER.map = 1451; PLAYER.x = 0.3; PLAYER.y = 0.3")
gt("mine small obsidian chunk"); assert L.eval("GatherKingDB.nodes[1451][1].n") == "Obsidian"
L.execute("PLAYER.x = 0.4")
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 2366); LOOT = {"|Hitem:249399|h", "|Hitem:248823|h"}; LOOTINFO = {{"Frilled Lichen", 2}, {"Marefoil", 1}}; FIRE("LOOT_OPENED")')
n2 = L.eval("GatherKingDB.nodes[1451][2]"); assert n2.n == "Marefoil" and n2.item == 248823 and n2.t == "herb", (n2.n, n2.item)
L.execute("PLAYER.x = 0.5")
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 2575); LOOT = {"|Hitem:249391|h", "|Hitem:2835|h", "|Hitem:999999|h"}; LOOTINFO = {{"Pyrite", 2}, {"Rough Stone", 1}, {"Mystery Ore", 1}}; FIRE("LOOT_OPENED")')
n3 = L.eval("GatherKingDB.nodes[1451][3]"); assert n3.n == "Mystery" and n3.item == 999999, (n3.n, n3.item)
# unknown names keep their icon through export/import
c, _ = ns.ExportCode(1451); assert "Mystery,999999" in c and "Marefoil,248823" not in c, c
L.execute("PLAYER.map = 1423")
print("NEW GATHERABLES OK")
# Small / Rich / Heavy Thorium: the vein's name comes with the cast, since Small and Rich both give Thorium Ore
def mine_at(x, target, loot):
    L.execute("PLAYER.x = %s; PLAYER.y = 0.7" % x)
    if target is not None:
        L.execute('FIRE("UNIT_SPELLCAST_SENT", "player", "%s", "g", 2575)' % target)
    L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 2575); LOOT = %s; LOOTINFO = {}; FIRE("LOOT_OPENED")' % loot)
def node_at(x):
    for n in L.eval("GatherKingDB.nodes[1452]").values():
        if abs(n.x - x) < 1e-9 and abs(n.y - 0.7) < 1e-9: return n
L.execute("PLAYER.map = 1452")
mine_at(0.61, "Rich Thorium Vein", '{"|Hitem:10620|h"}'); assert node_at(0.61).n == "Rich Thorium", node_at(0.61).n
mine_at(0.62, "Small Thorium Vein", '{"|Hitem:10620|h"}'); assert node_at(0.62).n == "Small Thorium"
# Heavy Thorium from loot alone, even if Thorium Ore comes first
mine_at(0.63, None, '{"|Hitem:10620|h", "|Hitem:248815|h"}'); assert node_at(0.63).n == "Heavy Thorium" and node_at(0.63).item == 248815
# no name with the cast: plain Thorium; the next harvest with a name upgrades it, and a vague one never downgrades it
mine_at(0.64, None, '{"|Hitem:10620|h"}'); assert node_at(0.64).n == "Thorium"
mine_at(0.64, "Rich Thorium Vein", '{"|Hitem:10620|h"}'); assert node_at(0.64).n == "Rich Thorium" and not node_at(0.64).alt
mine_at(0.64, None, '{"|Hitem:10620|h"}'); assert node_at(0.64).n == "Rich Thorium"
# an old Thorium marker learns which vein it is even with auto-recording off
gt("auto off"); L.execute("table.insert(GatherKingDB.nodes[1452], { t = 'mine', n = 'Thorium', item = 10620, x = 0.65, y = 0.7 })")
mine_at(0.65, "Small Thorium Vein", '{"|Hitem:10620|h"}'); assert node_at(0.65).n == "Small Thorium"
gt("auto on")
# a spot that spawns both: the tooltip says so
mine_at(0.62, "Rich Thorium Vein", '{"|Hitem:10620|h"}'); assert node_at(0.62).n == "Rich Thorium"
# a guildmate's vaguer name doesn't replace ours; a more exact one does
L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "N1452,m,6100,7000,Thorium", "GUILD", "Bob-Realm")'); assert node_at(0.61).n == "Rich Thorium"
L.execute("table.insert(GatherKingDB.nodes[1452], { t = 'mine', n = 'Thorium', item = 10620, x = 0.66, y = 0.7 })")
L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "N1452,m,6600,7000,Rich Thorium", "GUILD", "Bob-Realm")'); assert node_at(0.66).n == "Rich Thorium"
# pins: Rich and Heavy get their own ring colour, Small keeps the mining colour; the tooltip tells them apart
L.execute("NOW = NOW + 7200"); gt("size 16")
def pin(x):
    return L.eval("(function() for _, f in ipairs(FRAMES) do if f.node and not f.isMinimap and math.abs(f.node.x - %s) < 1e-9 and f.node.y == 0.7 then return f end end end)()" % x)
mining = ns.TYPES.mine.color
assert pin(0.62).ring.color[1] == 1.0 and abs(pin(0.62).ring.color[2] - 0.42) < 1e-9, "Rich Thorium: orange ring"
assert abs(pin(0.65).ring.color[2] - mining[2]) < 1e-9, "Small Thorium: mining ring"
assert abs(pin(0.63).ring.color[3] - 1.0) < 1e-9 and pin(0.63).icon.texture == 100000 + 248819, "Heavy Thorium: blue ring, Fel Crystal icon"
assert pin(0.62).icon.texture == 100000 + 12363 and pin(0.65).icon.texture == 100000 + 10620, "Rich: Arcane Crystal, Small: Thorium Ore"
assert node_at(0.63).item == 248815, "prices still come from the ore"
def tip(x):
    L.execute("GameTooltip.lines = {}"); f = pin(x); f.scripts.OnEnter(f); return [str(v) for v in L.eval("GameTooltip.lines").values()]
assert any("Rich Thorium Vein: Mining 255" in s for s in tip(0.61))
assert any("Small Thorium Vein: Mining 230" in s for s in tip(0.65))
assert any("Heavy Thorium Vein" in s for s in tip(0.63))
assert any("Also spawns here: Small Thorium" in s for s in tip(0.62))
assert not any("Also spawns here" in s for s in tip(0.64)), "plain Thorium isn't listed as another spawn"
L.execute("GatherKingDB.nodes[1452] = nil; PLAYER.map = 1423")
print("THORIUM OK")

# Forever's 17 Dec 2026 hotfix: a high-level herb can also give a Black Lotus; that never names the node
def herb_at(x, target, loot):
    L.execute("PLAYER.x = %s; PLAYER.y = 0.8" % x)
    if target is not None:
        L.execute('FIRE("UNIT_SPELLCAST_SENT", "player", "%s", "g", 2366)' % target)
    L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 2366); LOOT = %s; LOOTINFO = {}; FIRE("LOOT_OPENED")' % loot)
def herb_node(x):
    for n in L.eval("GatherKingDB.nodes[1452]").values():
        if abs(n.x - x) < 1e-9 and abs(n.y - 0.8) < 1e-9: return n
L.execute("PLAYER.map = 1452")
herb_at(0.31, None, '{"|Hitem:13463|h", "|Hitem:13468|h"}'); assert herb_node(0.31).n == "Dreamfoil", herb_node(0.31).n
herb_at(0.31, None, '{"|Hitem:13468|h", "|Hitem:13463|h"}'); assert herb_node(0.31).n == "Dreamfoil" and not herb_node(0.31).alt
assert L.eval("GatherKingDB.nodes[1452][1].stats.items[13468].n") == 2, "the bonus lotus still counts in the loot stats"
herb_at(0.32, None, '{"|Hitem:13468|h"}'); assert herb_node(0.32).n == "Black Lotus", "a lotus alone is a Black Lotus"
herb_at(0.33, "Black Lotus", '{"|Hitem:13468|h", "|Hitem:13463|h"}'); assert herb_node(0.33).n == "Black Lotus", "the cast target wins"
herb_at(0.34, None, '{"|Hitem:248823|h", "|Hitem:13468|h"}'); assert herb_node(0.34).n == "Marefoil"
L.execute("GatherKingDB.nodes[1452] = nil; PLAYER.map = 1423")
print("BONUS LOTUS OK")

# ---- loot stats ----
L.execute("PLAYER.map = 1451; PLAYER.x = 0.4; PLAYER.y = 0.3; SENT = {}")
for loot, info in [('{"|Hitem:248823|h", "|Hitem:249399|h"}', '{{"Marefoil", 1, 2}, {"Frilled Lichen", 2, 1}}'),
                   ('{"|Hitem:248823|h"}', '{{"Marefoil", 1, 3}}'),
                   ('{"|Hitem:248823|h", "|Hitem:268415|h"}', '{{"Marefoil", 1, 1}, {"Commonplace Herb Seeds", 1, 1}}')]:
    L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 2366); LOOT = %s; LOOTINFO = %s; FIRE("LOOT_OPENED")' % (loot, info))
node = L.eval("GatherKingDB.nodes[1451][2]"); assert node.n == "Marefoil"
# the earlier auto-tag harvest of this node counts too: 4 harvests
assert node.stats.h == 4 and node.stats["items"][248823].n == 4, node.stats.h
L.execute("RUN_TIMERS()")
sent = [L.eval("SENT")[i].text for i in range(1, len(L.eval("SENT")) + 1)]
stat_msgs = [t for t in sent if t.startswith("S")]
assert stat_msgs and "1451,h,4000,3000,4," in stat_msgs[-1], stat_msgs
# Bob's numbers for the same node: stored under Bob and replaced, not added
for msg in ["S1451,h,4001,3001,10,248823:10:25/249424:1:1", "S1451,h,4000,3000,12,248823:12:30/249424:2:2"]:
    L.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "%s", "GUILD", "Bob-Realm")' % msg)
total, mine, items = ns.CombinedStats(L.eval("GatherKingDB.nodes[1451][2]"))
assert total == 16 and mine == 4, (total, mine)
assert items[1].id == 248823 and items[1].n == 16 and items[1].q == 30 + L.eval("GatherKingDB.nodes[1451][2].stats.items[248823].q"), items[1].q
assert ns.ItemName(249424) == "Rosecap" and ns.ItemName(248823) == "Marefoil"
# tooltip renders
pin = L.eval("PIN('Marefoil')")
pin.scripts.OnEnter(pin); assert any("Harvested 16 times (you: 4, guild: 12)" in str(x) for x in L.eval("GameTooltip.lines").values())
pin.scripts.OnLeave(pin)
L.execute("PLAYER.map = 1423")
print("LOOT STATS OK")

# ---- auction prices, through the Scanner module ----
L.execute("RUN_TIMERS(); AH_PRICES = { [248823] = 12345, [249424] = 50000, [2318] = 600 }")
L.execute('FIRE("AUCTION_HOUSE_SHOW"); RUN_TIMERS()')
gt("scan"); L.execute("RUN_TIMERS()")
# no browse search in this stand-in, so Scanner looks up what Gather watches one by one
assert 100 < L.eval("AH_QUERIES") < 200, L.eval("AH_QUERIES")
assert L.eval("AH_ASKED[10620]") and L.eval("AH_ASKED[249391]") and L.eval("AH_ASKED[2318]") and L.eval("AH_ASKED[10940]") and not L.eval("AH_ASKED[6358]")
assert L.eval("ScannerKingDB.prices[248823].p") == 12345 and L.eval("GatherKingDB.prices") is None
assert ns.FormatMoney(12345) == "|cffffd7001g|r |cffc7c7cf23s|r |cffeda55f45c|r"
p, t = ns.Price(248823); assert p == 12345
pin = L.eval("PIN('Marefoil')")
pin.scripts.OnEnter(pin); assert any("per harvest" in str(x) for x in L.eval("GameTooltip.lines").values())
# Gather doesn't send prices itself
assert not any(L.eval("SENT")[i].prefix == "GatherKing1" and L.eval("SENT")[i].text.startswith("P") for i in range(1, len(L.eval("SENT")) + 1))
L.execute("ScannerKingDB.prices[248823] = { p = 12345, t = 2000000000 }")
print("PRICES OK")

# ---- /gt ledger: the farming ledger box is the Farm Tracker now (tracker.py tests it in full) ----
led = L.eval("KingMakerFarmTracker")
assert led and led.shown and led.collapse and led.close and led.body, "harvesting started a session, which showed it"
assert L.eval("TrackerKing.State()") == "running" and L.eval("TrackerKing.Live().auto") is True
assert L.eval("GatherKingDB.ledger") is None and L.eval("GatherKingDB.ui.ledger") is None
gt("ledger reset"); assert L.eval("TrackerKing.State()") == "idle" and "Saved the session to the Farming Ledger" in last(L)
assert L.eval("#TrackerKingDB.sessions") == 1, "nothing is lost on reset any more"
L.execute('ITEM(248823, "Marefoil", { quality = 1, sell = 0, class = 7 }); ITEM(6358, "Oily Blackmouth", { quality = 1, sell = 1, class = 7 })')
gt("ledger timer"); assert L.eval("TrackerKing.State()") == "running", "timer while idle starts a session"
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "g", 2366); OPEN_LOOT({"|Hitem:248823|h"}, {{"Marefoil", 1, 4}}); LOOT_ALL(); RUN_TIMERS()')
live = L.eval("TrackerKingDB.live['Jay-Forever']")
assert live.src.herb.i[248823] == 4 and abs(live["items"][248823].v - 12345 * 0.95 * 4) <= 1, live["items"][248823].v  # one value rule: after the cut
assert any("Marefoil|r x4" in x for x in texts(L))
# fishing catches go in the session without making a node
before = L.eval("#GatherKingDB.nodes[1423]")
L.execute('FISHING = true; OPEN_LOOT({"|Hitem:6358|h"}, {{"Oily Blackmouth", 1, 3}}); LOOT_ALL(); FISHING = false; RUN_TIMERS()')
assert L.eval("TrackerKingDB.live['Jay-Forever'].src.fish.i[6358]") == 3 and L.eval("TrackerKingDB.live['Jay-Forever'].src.fish.n") == 1
assert L.eval("#GatherKingDB.nodes[1423]") == before
gt("ledger timer"); assert L.eval("TrackerKing.State()") == "paused"
gt("ledger timer"); assert L.eval("TrackerKing.State()") == "running"
gt("ledger off"); assert L.eval("TrackerKingDB.ui.hud") is False and not led.shown
gt("ledger on"); assert led.shown
# x closes it (the session keeps recording), /gt ledger brings it back
L.execute("KingMakerFarmTracker.close:Click()"); assert L.eval("TrackerKingDB.ui.hud") is False and "/farm shows it again" in last(L)
assert L.eval("TrackerKing.State()") == "running"
gt("ledger on")
# the material lists Gather keeps for its scans (the tracker's Prices tab that showed them went in 2.18.0)
herbs = [ns.ItemName(i) for i in ns.LedgerMaterials("herb").values()]
mines = [ns.ItemName(i) for i in ns.LedgerMaterials("mine").values()]
assert "Marefoil" in herbs and "Rosecap" in herbs and "Thorium" not in " ".join(herbs) and "Pyrite" in mines and "Rough Stone" in mines
assert [ns.ItemName(i) for i in ns.MaterialList("cloth").values()][:2] == ["Linen Cloth", "Wool Cloth"]
assert "Nexus Crystal" in [ns.ItemName(i) for i in ns.MaterialList("ench").values()]
assert L.eval('BTN("Prices", KingMakerFarmTracker)') is None
print("LEDGER OK")

# ---- the Gathering page ----
KM.Show("gathering")
assert not KM.errorShown, last(L)
assert "Using: |cfff0c44dDefault|r" in texts(L)
assert any("markers in" in x and "harvests recorded" in x for x in texts(L)), [x for x in texts(L) if "markers" in x]
# profiles: switch by button, create from the box, delete
L.execute('for _, f in ipairs(FRAMES) do if rawget(f, "profile") == "Mine only" then f:Click() end end')
assert L.eval("GatherKingDB.active") == "Mine only"
L.execute('for _, f in ipairs(FRAMES) do if rawget(f, "profile") == "Default" then f:Click() end end')
assert L.eval("GatherKingDB.active") == "Default"
L.execute('for _, f in ipairs(FRAMES) do if type(rawget(f, "hint")) == "table" and f.hint.text == "New profile name" then f:SetText("Herbs") end end')
L.execute('BTN("Create"):Click()'); assert L.eval("GatherKingDB.active") == "Herbs" and L.eval("GatherKingDB.profiles.Herbs.size") == 16
L.execute('BTN("Delete this profile"):Click()'); assert L.eval("GatherKingDB.profiles.Herbs") is None and L.eval("GatherKingDB.active") == "Default"
# per-type show and the display steppers
w = L.eval("PINS.world")
L.execute('CHECK("Show markers on the minimap"):Click()'); assert L.eval("GatherKingDB.profiles.Default.minimap") is False and L.eval("PINS.mini") == 0
L.execute('CHECK("Show markers on the minimap"):Click()'); assert L.eval("PINS.mini") > 0
size = L.eval("GatherKingDB.profiles.Default.size")
L.execute('for _, f in ipairs(FRAMES) do if rawget(f, "label") and f.label.text == "+" and f.SetLabel then f:Click() break end end')
assert L.eval("GatherKingDB.profiles.Default.size") == size + 2
# only these names: typed and applied with Enter
L.execute('for _, f in ipairs(FRAMES) do if type(rawget(f, "hint")) == "table" and f.hint.text and f.hint.text:find("thorium, mithril") then f:SetText("copper"); f.scripts.OnEnterPressed(f) end end')
assert L.eval("GatherKingDB.profiles.Default.only") == "copper" and L.eval("PINS.world") < w
gt("only all"); assert L.eval("PINS.world") == w
# the Farm Tracker tick on the page
L.execute('CHECK("Show the Farm Tracker"):Click()'); assert L.eval("TrackerKingDB.ui.hud") is False
L.execute('CHECK("Show the Farm Tracker"):Click()'); assert L.eval("TrackerKingDB.ui.hud") is True
# export / import from the page
L.execute('BTN("Export all"):Click()')
box = L.eval('(function() for _, f in ipairs(FRAMES) do if type(rawget(f, "hint")) == "table" and f.hint.text == "Export a code, or paste one here" then return f end end end)()')
code, n = ns.ExportCode()
assert box.text == code and code.startswith("GK1:") and n == sum(len(list(L.eval("GatherKingDB.nodes")[m].values())) for m in L.eval("GatherKingDB.nodes").keys())
zcode, zn = ns.ExportCode(1440); assert zn == 1
L.execute('BTN("Import"):Click()'); assert "Imported 0 new marker(s)" in last(L)
print("PAGE OK")

# ---- the crown and the Settings section ----
L.execute('KingMakerMinimapButton:Click("RightButton")')
for label in ("Gathering", "Farm Tracker", "Switch gathering profile"):
    assert L.eval('MENU_ITEM("%s") ~= nil' % label), label
assert L.eval('MENU_ITEM("Farming ledger")') is None
KM.Show("home")
L.execute('MENU_ITEM("Gathering").fn()'); assert KM.CurrentPage() == "gathering"
L.execute('KingMakerMinimapButton:Click("RightButton"); MENU_ITEM("Farm Tracker").fn()'); assert L.eval("TrackerKingDB.ui.hud") is False and not led.shown
L.execute('KingMakerMinimapButton:Click("RightButton"); MENU_ITEM("Farm Tracker").fn()'); assert L.eval("TrackerKingDB.ui.hud") is True and led.shown
L.execute('KingMakerMinimapButton:Click("RightButton"); MENU_ITEM("Switch gathering profile").fn(); RUN_TIMERS()')
assert L.eval("MENU_TITLE") == "Gathering profile"
menu = L.eval("MENU"); names = [menu[i].text for i in range(1, len(menu) + 1)]
assert names == ["Default", "Mine only", "Open the Gathering page"], names
assert L.eval('MENU_ITEM("Default").selected') is True
L.execute('MENU_ITEM("Mine only").fn()'); assert L.eval("GatherKingDB.active") == "Mine only"
gt("profile Default")
L.execute('KingMakerMinimapButton.scripts.OnEnter(KingMakerMinimapButton)')
assert any("gathering markers. Profile: Default." in str(x) for x in L.eval("GameTooltip.lines").values())
KM.OpenSettings("gather"); assert not KM.errorShown, last(L)
t = texts(L); assert "Open the Gathering page" in t and "Sync markers with my guild" in t
L.execute('BTN("Open the Gathering page"):Click()'); assert KM.CurrentPage() == "gathering"
gt("bogus"); assert any("Unknown command 'bogus'" in o for o in outputs(L))
gt(""); assert any("/gt settings" in o for o in outputs(L))
assert not KM.errorShown, last(L)
print("SHELL OK")

# ---- migration from the single-settings format, without the Scanner module ----
L2, KM2, ns2 = load(only=["Gather", "Tracker"], seed='GatherKingDB = { version = 1, nodes = {}, settings = { show = { mine = true, herb = false, fish = true, treasure = true }, minimap = false, auto = true, size = 20, minimapAlpha = 0.5 }, ui = { button = true, buttonAngle = 30 } }')
assert L2.eval("GatherKingDB.profiles.Default.size") == 20 and L2.eval("GatherKingDB.profiles.Default.show.herb") == False
assert L2.eval("GatherKingDB.profiles.Default.record.mine") == True and L2.eval("GatherKingDB.settings") is None
assert L2.eval("GatherKingDB.ui.button") is None and L2.eval("GatherKingDB.ui.buttonAngle") is None
# without Scanner, Gather still works and says where scanning went
L2.eval("SlashCmdList.GATHERKING")("scan"); assert "Scanner King" in last(L2)
assert ns2.Price(2770) is None and ns2.FormatMoney(10000) == "|cffffd7001g|r"
KM2.Show("gathering"); assert not KM2.errorShown, last(L2)
L2.eval("SlashCmdList.GATHERKING")("ledger on")
L5, KM5, ns5 = load(only=["Gather"])
L5.eval("SlashCmdList.GATHERKING")("ledger"); assert "isn't loaded" in last(L5), "without the Farm Tracker /gt ledger says so"
print("MIGRATION OK")

# prices scanned by gather_king 1.x move into the Scanner on first login
L3, KM3, ns3 = load(seed='GatherKingDB = { version = 3, nodes = {}, prices = { [2770] = { p = 450, t = 1700000000 } }, pricesScanned = 1700000000 }')
assert L3.eval("ScannerKingDB.prices[2770].p") == 450 and L3.eval("GatherKingDB.prices") is None
assert ns3.Price(2770)[0] == 450
print("PRICE MOVE OK")

# version 4: markers a bonus lotus renamed get their herb back; herb stats start over (old ones kept in statsOld)
L8, KM8, ns8 = load(seed="""GatherKingDB = { version = 3, nodes = { [1452] = {
  { t = 'herb', n = 'Black Lotus', item = 13468, x = 0.1, y = 0.1, alt = { Dreamfoil = true },
    stats = { h = 6, items = { [13463] = { n = 6, q = 14 }, [13468] = { n = 1, q = 1 } } } },
  { t = 'herb', n = 'Black Lotus', item = 13468, x = 0.2, y = 0.2, alt = { Sungrass = true },
    stats = { h = 2, items = { [13468] = { n = 2, q = 2 }, [8838] = { n = 1, q = 3 } } } },
  { t = 'herb', n = 'Black Lotus', item = 13468, x = 0.3, y = 0.3, alt = { ['Golden Sansam'] = true },
    stats = { h = 3, items = { [13468] = { n = 3, q = 3 } } }, guild = { Bob = { h = 1, items = { [13464] = { n = 1, q = 2 } } } } },
  { t = 'mine', n = 'Copper', item = 2770, x = 0.4, y = 0.4, stats = { h = 1, items = { [2770] = { n = 1, q = 2 } } } },
} } }""")
g = lambda i: L8.eval("GatherKingDB.nodes[1452][%d]" % i)
assert L8.eval("GatherKingDB.version") == 4
assert g(1).n == "Dreamfoil" and g(1).item == 13463 and g(1).alt is None, (g(1).n, g(1).alt)
assert g(2).n == "Black Lotus" and g(2).alt.Sungrass, "Sungrass gets no bonus lotus: a real Black Lotus spot"
assert g(3).n == "Black Lotus", "gave the lotus more often than Golden Sansam: stays"
assert g(1).stats is None and g(1).statsOld.h == 6 and g(3).guild is None
assert g(4).stats.h == 1 and g(4).statsOld is None, "mining stats untouched"
print("HERB HOTFIX MIGRATION OK")

# export / import into another account
added = ns2.ImportCode(code); assert added == n, (added, n)
assert ns2.ImportCode(code) == 0
assert ns2.ImportCode("garbage") == 0
assert L2.eval("GatherKingDB.nodes[1423][1].from") == "an import"
assert ns2.ImportCode(c) == 0  # already imported with the full export above
m = L2.eval("(function() for _, n in ipairs(GatherKingDB.nodes[1451]) do if n.n == 'Mystery' then return n end end end)()"); assert m.item == 999999
print("EXPORT/IMPORT OK")

# moving 1.x data in from a gather_king stub folder: markers come along; the ledger becomes a "Carried over" session
# in the Farming Ledger and the Farm Tracker shows where the ledger box was
OLD = ("GatherKingDB = { version = 3, active = 'Herbs', nodes = { [1423] = { { t = 'herb', n = 'Peacebloom', x = 0.5, y = 0.5, item = 2447 } } }, "
       "profiles = { Default = {}, Herbs = { show = { herb = true, mine = false } } }, ui = { button = false, buttonAngle = 99, ledger = true, ledgerPos = { 'TOP', 'TOP', 5, -5 } }, "
       "ledger = { items = { [2447] = 7 }, timed = {}, timer = { running = true, elapsed = 60, startedAt = 5 } } }")
L4, KM4, ns4 = load(stubs={"gather_king": OLD})
assert L4.eval("KingMakerDB.moved.GatherKingDB") is not None
assert L4.eval("GatherKingDB.active") == "Herbs" and L4.eval("GatherKingDB.profiles.Herbs.size") == 16
assert L4.eval("GatherKingDB.ui.button") is None and L4.eval("GatherKingDB.ledger") is None and L4.eval("GatherKingDB.ui.ledger") is None
assert L4.eval("PINS.world") == 1
old = L4.eval("TrackerKingDB.sessions[1]")
assert old.legacy is True and old.src.herb.i[2447] == 7 and old.act == 60 and old.name.startswith("Carried over"), old.act
led4 = L4.eval("KingMakerFarmTracker"); assert led4.shown and led4.points[1][1] == "TOP"
print("STUB MOVE OK")

# 2.20.0 performance: the twice-a-second pass only touches pins that can change; minimap pins only on your continent;
# a new, renamed or deleted marker redraws only its own pins; sync batches add theirs; deleted spots are indexed
PERF = """
LibStub("HereBeDragons-2.0").GetWorldCoordinatesFromZone = function(_, x, y, map) return x, y, map == 1440 and 1 or 0 end
local P = LibStub("HereBeDragons-Pins-2.0")
CALLS = { vec = 0, clear = 0 }
local vec, clear = P.GetVectorToIcon, P.RemoveAllWorldMapIcons
P.GetVectorToIcon = function(...) CALLS.vec = CALLS.vec + 1 return vec(...) end
P.RemoveAllWorldMapIcons = function(...) CALLS.clear = CALLS.clear + 1 return clear(...) end
"""
L6, KM6, ns6 = load(only=["Gather"], extra=PERF)
gt6 = L6.eval("SlashCmdList.GATHERKING")
L6.execute("PLAYER.map, PLAYER.x, PLAYER.y = 1423, 0.2, 0.2"); gt6("mine thorium")
L6.execute("PLAYER.x = 0.4"); gt6("herb peacebloom")
L6.execute("PLAYER.x = 0.6"); gt6("mine copper")
assert L6.eval("PINS.world") == 3 and L6.eval("PINS.mini") == 3 and L6.eval("CALLS.clear") <= 1, "added one by one, no rebuild"
L6.execute("CALLS.vec = 0; ADVANCE(1)")
assert L6.eval("CALLS.vec") == 3, "hide-near checks the rings on your map"
L6.execute("PLAYER.map = 1429; CALLS.vec = 0; ADVANCE(1)")
assert L6.eval("CALLS.vec") == 0, "nothing to check away from them"
# a harvest fades its pins; the clock unfades them, also with the world map closed and opened again
L6.execute("PLAYER.map, PLAYER.x = 1423, 0.6")
L6.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "guid", 2575); LOOT = {"|Hitem:2770|h"}; LOOTINFO = {}; FIRE("LOOT_OPENED")')
cu = L6.eval("(function() local r = {} for _, f in ipairs(FRAMES) do if f.node and f.node.n == 'Copper' then r[f.isMinimap and 'mm' or 'wm'] = f end end return r end)()")
assert abs(cu.wm.alpha - 0.4) < 1e-9 and abs(cu.mm.alpha - 0.4) < 1e-9
L6.execute("WorldMapFrame:Hide(); NOW = NOW + 600; ADVANCE(1)")
assert cu.mm.alpha == 1 and abs(cu.wm.alpha - 0.4) < 1e-9, "world pins wait while the map is closed"
L6.execute("WorldMapFrame:Show(); ADVANCE(1)")
assert cu.wm.alpha == 1 and not cu.wm.icon.desaturated, "and catch up when it opens"
# guild sync: only the new markers get pins; one on another continent gets no minimap pin
L6.execute("GatherKingDB.sync.guild = true; IN_GUILD = true; CALLS.clear = 0")
w, m = L6.eval("PINS.world"), L6.eval("PINS.mini")
L6.execute('FIRE("CHAT_MSG_ADDON", "GatherKing1", "N1423,h,7000,7000,Peacebloom;1440,m,5000,5000,Copper", "GUILD", "Bob-Realm"); RUN_TIMERS()')
assert L6.eval("PINS.world") == w + 2 and L6.eval("PINS.mini") == m + 1, (L6.eval("PINS.world"), L6.eval("PINS.mini"))
assert L6.eval("CALLS.clear") == 0, "no full rebuild for a sync batch"
# a rename redraws that marker; a delete takes its pins away
L6.execute("PLAYER.x, PLAYER.y = 0.2, 0.2"); gt6("mine rich thorium")
assert L6.eval("PIN('Rich Thorium')") is not None and L6.eval("PIN('Thorium')") is None and L6.eval("PINS.world") == w + 2
gt6("delete nearby"); assert L6.eval("PINS.world") == w + 1 and L6.eval("CALLS.clear") == 0
# deleted spots: an index, same answers (the first match settles), still in the fingerprint
L6.execute("""local l = {} for i = 1, 3000 do l[i] = { t = 'herb', x = (i % 100) / 100, y = math.floor(i / 100) / 100 } end
  l[#l + 1] = { t = 'mine', x = 0.5003, y = 0.5 }; l[#l + 1] = { t = 'mine', x = 0.5001, y = 0.5 }
  GatherKingDB.deleted[1451] = l""")
assert ns6.MergeShared(1451, "mine", 0.5, 0.5, "Copper", "Bob") is False
assert L6.eval("GatherKingDB.deleted[1451][3001].x") == 0.5 and L6.eval("GatherKingDB.deleted[1451][3002].x") == 0.5001
assert ns6.MergeShared(1451, "mine", 0.9, 0.9, "Copper", "Bob") is True
assert ns6.MergeShared(1451, "herb", 0.33, 0.12, "Peacebloom", "Bob") is False
assert ns6.SyncFingerprint()[0][1451].n == 3003
assert not KM6.errorShown, last(L6)
print("PERF OK")

# ---- the filter panel on the world map ----
L7, KM7, ns7 = load(extra="""
function MROW(text) for _, f in ipairs(FRAMES) do local t = rawget(f, "text") if type(t) == "table" and t.text == text and rawget(f, "check") and f.shown ~= false and UNDER(f, GMAP.mapPanel) then return f end end end
""")
gt7 = L7.eval("SlashCmdList.GATHERKING")
L7.globals().GMAP = ns7
L7.execute("PLAYER.map, PLAYER.x, PLAYER.y = 1423, 0.2, 0.2"); gt7("mine copper")
L7.execute("PLAYER.x = 0.3"); gt7("mine copper")
L7.execute("PLAYER.x = 0.4"); gt7("mine tin")
L7.execute("PLAYER.x = 0.5"); gt7("herb peacebloom")
L7.execute("PLAYER.x = 0.6"); gt7("fish")
L7.execute("PLAYER.map, PLAYER.x = 1440, 0.5"); gt7("herb black lotus")
L7.execute("PLAYER.map = 1423")
assert L7.eval("PINS.world") == 6
btn, panel = ns7.mapButton, ns7.mapPanel
assert btn is not None and panel is not None and L7.eval("GatherKingDB.ui.mapButton") is True
# Forever's gamepad map code: nothing written into the map, no show/hide scripts on frames under it
assert L7.eval("GMAP.mapButton.parent == WorldMapFrame and GMAP.mapPanel.parent == WorldMapFrame")
assert btn.strata == "HIGH" and panel.strata == "HIGH" and btn.level > L7.eval("CANVAS:GetFrameLevel()")
# in the map's top-right column, below another addon's button there (Questie / ShortestPath put theirs there)
assert btn.point[1] == "TOPRIGHT" and L7.eval("GMAP.mapButton.point[2] == CANVAS") and btn.point[5] == -6, list(btn.point.values())
L7.execute("OTHER = CreateFrame('Button', nil, CANVAS); OTHER:SetSize(32, 32); OTHER:SetPoint('TOPRIGHT', CANVAS, 'TOPRIGHT', -4, -2); ADVANCE(1)")
assert btn.point[5] == -38, btn.point[5]
L7.execute("OTHER:Hide(); ADVANCE(1)"); assert btn.point[5] == -6
gt7("mapbutton status"); assert "Map button: on, visible, strata HIGH" in last(L7), last(L7)
assert L7.eval("WorldMapFrame.overlayFrames") is None and L7.eval("WorldMapFrame.dataProviders") is None
assert not panel.IsShown(panel)
btn.Click(btn); assert panel.IsShown(panel)
L7.execute("""for _, f in ipairs(FRAMES) do if UNDER(f, GMAP.mapPanel) or f == GMAP.mapButton then
  assert(not f.scripts.OnShow and not f.scripts.OnHide, "no OnShow/OnHide under the map") end end""")
# lists what's on the map you're looking at, with counts; unnamed markers too; other zones' names not
cu = L7.eval("MROW('Copper')"); assert cu is not None and cu.count.text == "2" and cu.check.checked
assert L7.eval("MROW('Tin')") is not None and L7.eval("MROW('Peacebloom')") is not None
assert L7.eval("MROW('Unnamed fishing')") is not None
assert L7.eval("MROW('Black Lotus')") is None
assert L7.eval("MROW('Mining')").count.text == "3"
# untick a name: its pins go, saved in the profile
cu.Click(cu)
assert L7.eval("GatherKingDB.profiles.Default.hide['mine:copper']") is True and L7.eval("PINS.world") == 4
assert not L7.eval("MROW('Copper')").check.checked
cu.Click(cu); assert L7.eval("GatherKingDB.profiles.Default.hide['mine:copper']") is None and L7.eval("PINS.world") == 6
# a whole type off and on
herb = L7.eval("MROW('Herb')"); herb.Click(herb)
assert L7.eval("GatherKingDB.profiles.Default.show.herb") is False and L7.eval("PINS.world") == 4
herb.Click(herb); assert L7.eval("PINS.world") == 6
# None / All on a type: the names listed
mining = L7.eval("MROW('Mining')")
mining.none.Click(mining.none); assert L7.eval("PINS.world") == 3
assert L7.eval("GatherKingDB.profiles.Default.hide['mine:tin']") is True
mining.all.Click(mining.all); assert L7.eval("PINS.world") == 6
# All zones lists the other zones' names; looking at another map lists that map's
ev = panel.every; ev.Click(ev); L7.execute("ADVANCE(1)")
assert L7.eval("MROW('Black Lotus')") is not None
ev.Click(ev); assert L7.eval("MROW('Black Lotus')") is None
L7.execute("PLAYER.map = 1440; ADVANCE(1)")
assert L7.eval("MROW('Black Lotus')") is not None and L7.eval("MROW('Copper')") is None
L7.execute("PLAYER.map = 1423; ADVANCE(1)")
# a marker added while it's open shows up
L7.execute("PLAYER.x = 0.7"); gt7("mine silver"); L7.execute("ADVANCE(1)")
assert L7.eval("MROW('Silver')") is not None
# filters belong to the profile: a new one copies them, switching back restores
L7.eval("MROW('Tin')").Click(L7.eval("MROW('Tin')")); assert L7.eval("PINS.world") == 6
gt7("profile new Copper only"); assert L7.eval("GatherKingDB.profiles['Copper only'].hide['mine:tin']") is True
L7.execute("ADVANCE(1)"); assert panel.profile.label.text == "Copper only"
L7.eval("MROW('Silver')").Click(L7.eval("MROW('Silver')"))
gt7("profile Default"); assert L7.eval("GatherKingDB.profiles.Default.hide['mine:silver']") is None and L7.eval("PINS.world") == 6
# "Only show these names" shows as a notice with Clear
gt7("only copper"); L7.execute("ADVANCE(1)")
assert panel.notice.IsShown(panel.notice) and "copper" in panel.notice.text.text
L7.execute("BTN('Clear', GMAP.mapPanel):Click()"); assert L7.eval("GatherKingDB.profiles.Default.only") == ""
L7.execute("ADVANCE(1)"); assert not panel.notice.IsShown(panel.notice)
# Show all resets everything
L7.execute("GatherKingDB.profiles.Default.show.fish = false; GatherKingDB.profiles.Default.hide['herb:peacebloom'] = true")
L7.execute("BTN('Show all', GMAP.mapPanel):Click()")
assert L7.eval("next(GatherKingDB.profiles.Default.hide)") is None and L7.eval("GatherKingDB.profiles.Default.show.fish") is True
assert L7.eval("PINS.world") == 7
# Shift-drag moves the button and it remembers where
btn.left, btn.top = 120, 600
L7.execute("CANVAS.left, CANVAS.top = 0, 700; SHIFT = true")
btn.scripts.OnDragStart(btn); btn.scripts.OnDragStop(btn)
assert L7.eval("GatherKingDB.ui.mapButtonPos.x") == 120 and L7.eval("GatherKingDB.ui.mapButtonPos.y") == -100
assert btn.point[1] == "TOPLEFT" and panel.point[1] == "TOPLEFT", "moved to the left half: the panel opens to its right"
gt7("mapbutton reset"); assert L7.eval("GatherKingDB.ui.mapButtonPos") is None and btn.point[1] == "TOPRIGHT"
assert panel.point[1] == "TOPRIGHT"
L7.execute("SHIFT = false")
# the panel closes with its own x; /gt mapbutton off hides the lot
panel.close.Click(panel.close); assert not panel.IsShown(panel)
btn.Click(btn); assert panel.IsShown(panel)
gt7("mapbutton off"); assert not btn.IsShown(btn) and not panel.IsShown(panel) and L7.eval("GatherKingDB.ui.mapButton") is False
gt7("mapbutton on"); assert btn.IsShown(btn)
KM7.Show("gathering"); assert L7.eval("CHECK('Filter button on the world map (all profiles)')").checked
assert not KM7.errorShown, last(L7)
print("MAP FILTER OK")

print("gather: ok")
