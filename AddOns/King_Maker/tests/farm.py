# Farm (was Farm King), with Scanner and a stand-in QuestieDB: kill and loot attribution, empty kills, recent
# kills, values and filters, /fk mini (the Farm Tracker), the Mob Farming and White Items pages (list,
# tabs, item hunt, mob page, map pins), guild sync packing, the crown's quick actions, Home tile and settings.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from km import fresh, last, outputs

EXTRA = """
-- items: name, quality, vendor price, class, bind (1 = on pickup)
ITEM(2589, "Linen Cloth", { quality = 1, sell = 13, class = 7 })
ITEM(2318, "Light Leather", { quality = 1, sell = 15, class = 7 })
ITEM(4865, "Ruined Pelt", { quality = 0, sell = 5, class = 15 })
ITEM(6000, "Green Sword", { quality = 2, sell = 500, class = 2 })
ITEM(7000, "Soulbound Ring", { quality = 3, sell = 900, class = 4, bind = 1 })
ITEM(5000, "Quest Fang", { quality = 1, sell = 0, class = 12 })
ITEM(8000, "Rare Gem", { quality = 3, sell = 100, class = 7 })
PLAYER.map, PLAYER.x, PLAYER.y, PLAYER.level = 1429, 0.45, 0.62, 20
function G(npc, n) return "Creature-0-1-2-3-" .. npc .. "-" .. n end
-- You fight a mob (it has you on its threat list), then it dies on its nameplate.
function KILL(guid, name)
  UNITS.nameplate1 = { guid = guid, name = name, level = 2 }
  THREAT["player" .. guid] = 1; FIRE("UNIT_THREAT_LIST_UPDATE", "nameplate1"); THREAT["player" .. guid] = nil
  UNITS.nameplate1.dead = true; FIRE("UNIT_HEALTH", "nameplate1"); FIRE("NAME_PLATE_UNIT_REMOVED", "nameplate1")
  UNITS.nameplate1 = nil
end
-- A loot window: { { link or nil (coin), qty, { guid, qty, guid, qty } }, ... }
function FLOOT(window)
  local slots = {}
  for i, w in ipairs(window) do slots[i] = { link = w[1], qty = w[2], sources = w[3] } end
  OPEN_LOOT(slots)
end
-- Finders: a KM.UI button by its label, a check by its label, a sidebar entry, the search box.
function BTN(text) for _, f in ipairs(FRAMES) do if type(rawget(f, "label")) == "table" and f.label.text == text and f.SetLabel then return f end end end
function BTNS(text) local r = {} for _, f in ipairs(FRAMES) do if type(rawget(f, "label")) == "table" and f.label.text == text and f.SetLabel then r[#r+1] = f end end return r end
function CHECK(text) for _, f in ipairs(FRAMES) do if type(rawget(f, "label")) == "table" and f.label.text == text and f.SetChecked and rawget(f, "mark") then return f end end end
function SIDE(text) for _, f in ipairs(FRAMES) do if rawget(f, "entry") and f.shown ~= false and f.label.text and f.label.text:find(text, 1, true) then return f end end end
function SEARCHBOX() for _, f in ipairs(FRAMES) do if type(rawget(f, "hint")) == "table" and f.hint.text and f.hint.text:find("^Search") and f.SetAutoFocus then return f end end end
function TYPE(text) local e = SEARCHBOX(); e:SetText(text); e.scripts.OnTextChanged(e, true) end
"""

QUESTIE = """
-- A small QuestieDB: npc -> name, minLevel, maxLevel, rank, zoneID (area), friendlyToFaction, npcFlags, spawns
QNPC = {
  [299] = { "Young Wolf", 1, 2, 0, 12, nil, 0, { [12] = { { 40.5, 60.1 }, { 41.0, 61.2 } } } },
  [113] = { "Stonetusk Boar", 5, 6, 0, 12, nil, 0, { [12] = { { 50, 50 } } } },
  [500] = { "Riverpaw Gnoll", 10, 11, 1, 40, nil, 0, { [40] = { { 30, 30 } } } },
  [600] = { "Friendly Guard", 20, 20, 0, 12, "AH", 0, nil },
  [700] = { "Vendor Bob", 10, 10, 0, 12, nil, 128, nil },
  [1] = { "Waypoint (Only GM can see it)", 1, 1, 0, 0, nil, 0, nil },
}
QITEM = { [2318] = { 299, 113 }, [8000] = { 500 }, [2589] = { 500 } }
local function getter(field) return function(id) local n = QNPC[id]; if not n then return nil end; local v = n[field]; if v == nil and field ~= 6 and field ~= 8 then return 0 end; return v end end
NpcDB = { Exists = function(id) return QNPC[id] ~= nil end,
  GetAllIds = function() local t = {} for id in pairs(QNPC) do t[#t+1] = id end table.sort(t) return t end,
  name = getter(1), minLevel = getter(2), maxLevel = getter(3), rank = getter(4), zoneID = getter(5),
  friendlyToFaction = getter(6), npcFlags = getter(7), spawns = getter(8), subName = function() return nil end }
ItemDB = { GetAllIds = function() local t = {} for id in pairs(QITEM) do t[#t+1] = id end table.sort(t) return t end,
  npcDrops = function(id) return QITEM[id] end,
  name = function(id) return ({ [2318] = "Light Leather", [8000] = "Rare Gem", [2589] = "Linen Cloth" })[id] end }
LibQuestieDB = { Support = { Get = function(name) return { private = {
  areaIdToUiMapId = "return { [12] = 1429, [40] = 1436 }", areaIdToUiMapIdOverride = "return {}" } } end } }
"""


def load(questie=False, **kw):
    L, KM = fresh(only=["Scanner", "Farm", "Tracker"], extra=EXTRA + (QUESTIE if questie else "") + kw.pop("extra", ""), **kw)
    return L, KM, KM.mods.Farm


def texts(L):
    return list(L.eval("TEXTS()").values())


def ids(ns):
    return [e.id for e in ns.CurrentList().values()]


def row(ns, mode, id_):
    for r in ns.tables[mode].rows.values():
        if r.data and r.data.id == id_ and r.shown != False:
            return r


def mobs(L): return L.eval("FarmKingDB.mobs")


# ---------------------------------------------------------------- without QuestieDB
L, KM, ns = load()
fk = L.eval("SlashCmdList.FARMKING")
assert not ns.QuestieAvailable()
assert L.eval("FarmKing.API_VERSION") == 1
assert L.eval("FarmKingMinimapButton") is None and L.eval("FarmKingFrame") is None, "no window or button of its own"
assert L.eval("FarmKingDB.ui.button") is None
# nothing touches the combat log, which gets an addon blocked on Forever
assert not any(f.events["COMBAT_LOG_EVENT_UNFILTERED"] for f in L.eval("FRAMES").values())
# seeing a mob
L.execute('UNITS.target = { guid = G(299, 1), name = "Young Wolf", level = 2 }; FIRE("PLAYER_TARGET_CHANGED")')
m = mobs(L)[299]; assert m.name == "Young Wolf" and m.lmin == 2 and m.k == 0 and m.z[1429] == 1 and m.p[1] == "1429:0.450:0.620"
# kill and loot it: a pelt, two leather, 5 silver
L.execute('KILL(G(299, 1), "Young Wolf"); LOOTABLE[G(299, 1)] = true; RUN_TIMERS()')
assert mobs(L)[299].k == 0  # it has loot: counts when opened
L.execute('FLOOT({ { "|Hitem:4865:0|h", 1, { G(299, 1), 1 } }, { "|Hitem:2318:0|h", 2, { G(299, 1), 2 } }, { nil, 0, { G(299, 1), 500 } } })')
m = mobs(L)[299]; assert m.k == 1 and m.c == 500 and m.i[4865][1] == 1 and m.i[2318][2] == 2
# opening it again (or skinning it) changes nothing
L.execute('FLOOT({ { "|Hitem:2318:0|h", 3, { G(299, 1), 3 } } })'); assert mobs(L)[299].k == 1 and mobs(L)[299].i[2318][2] == 2
# looting two corpses in one window: each item goes to its own corpse
L.execute('FLOOT({ { "|Hitem:2318:0|h", 3, { G(299, 2), 1, G(299, 3), 2 } }, { nil, 0, { G(299, 2), 300, G(299, 3), 100 } } })')
m = mobs(L)[299]; assert m.k == 3 and m.c == 900 and m.i[2318][1] == 3 and m.i[2318][2] == 5
# a kill with nothing to loot counts (solo)
L.execute('KILL(G(299, 4), "Young Wolf"); RUN_TIMERS()'); assert mobs(L)[299].k == 4
# ...but not in a group, where someone else may have the loot
L.execute('GROUP = true; KILL(G(299, 5), "Young Wolf"); RUN_TIMERS(); GROUP = false'); assert mobs(L)[299].k == 4
# fishing and gathering nodes are ignored
L.execute('FISHING = true; FLOOT({ { "|Hitem:2589:0|h", 1, { G(299, 9), 1 } } }); FISHING = false')
L.execute('FLOOT({ { "|Hitem:2589:0|h", 1, { "GameObject-0-1-2-3-1731-9", 1 } } })')
assert mobs(L)[299].k == 4 and mobs(L)[1731] is None
# a split stack from one corpse is one drop
L.execute('FLOOT({ { "|Hitem:2589:0|h", 20, { G(113, 1), 20 } }, { "|Hitem:2589:0|h", 5, { G(113, 1), 5 } } })')
m = mobs(L)[113]; assert m.k == 1 and m.i[2589][1] == 1 and m.i[2589][2] == 25
# skinning a corpse you never looted (someone else's kill) adds nothing
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "cast-1", 8617); FLOOT({ { "|Hitem:2318:0|h", 1, { G(299, 50), 1 } } })')
assert mobs(L)[299].k == 4 and mobs(L)[299].i[2318][2] == 5
L.execute("GetTime = function() return 100 end")  # time moves on
# a mob someone else tagged isn't an empty kill of yours
L.execute('UNITS.target = { guid = G(299, 60), name = "Young Wolf", level = 2 }; UnitIsTapDenied = function() return true end; FIRE("PLAYER_TARGET_CHANGED")')
L.execute('KILL(G(299, 60), "Young Wolf"); RUN_TIMERS(); UnitIsTapDenied = function() return false end'); assert mobs(L)[299].k == 4
# counted as empty, then it turns out to have loot: the loot is added, the kill isn't counted again
L.execute('KILL(G(299, 61), "Young Wolf"); RUN_TIMERS()'); assert mobs(L)[299].k == 5
L.execute('FLOOT({ { nil, 0, { G(299, 61), 40 } } })'); assert mobs(L)[299].k == 5 and mobs(L)[299].c == 940
# counted corpses survive a /reload
assert L.eval("FarmKingDB.corpses[G(299, 1)]")
# a mob that dies near you without ever fighting you isn't your kill
L.execute('UNITS.nameplate2 = { guid = G(299, 62), name = "Young Wolf", level = 2, dead = true }; FIRE("UNIT_HEALTH", "nameplate2"); RUN_TIMERS(); UNITS.nameplate2 = nil')
assert mobs(L)[299].k == 5
# your pet's fight counts
L.execute('GUIDS.pet = "Pet-1-PET"; UNITS.pet = { guid = GUIDS.pet }; UNITS.target = { guid = G(113, 2), name = "Stonetusk Boar", level = 5 }')
L.execute('THREAT["pet" .. G(113, 2)] = 1; FIRE("UNIT_THREAT_LIST_UPDATE", "target"); UNITS.target.dead = true; FIRE("UNIT_FLAGS", "target"); RUN_TIMERS()')
L.execute('UNITS.pet = nil; GUIDS.pet = nil; UNITS.target = nil')
assert mobs(L)[113].k == 2
assert len(L.eval("FORBIDDEN")) == 0
print("TRACKING OK")

# Recent kills: each mob once, the latest first
assert list(L.eval("FarmKingDB.recent").values()) == [113, 299]
L.execute('KILL(G(299, 63), "Young Wolf"); RUN_TIMERS()')
assert list(L.eval("FarmKingDB.recent").values()) == [299, 113] and mobs(L)[299].k == 6
print("RECENT OK")
# fast auto-loot (Leatrix Plus, FasterLoot) empties the window before LOOT_OPENED: read at LOOT_READY
L.execute("""
LOOT, LOOTINFO = { { link = "|Hitem:2318:0|h", qty = 2, sources = { G(7777, 1), 2 } }, { qty = 0, sources = { G(7777, 1), 120 } } }, {}
FIRE("LOOT_READY", true)
LOOT, LOOTINFO = {}, {}
FIRE("LOOT_OPENED", true)
FIRE("LOOT_CLOSED")
""")
m = mobs(L)[7777]; assert m.k == 1 and m.c == 120 and m.i[2318][2] == 2, (m.k, m.c)
L.execute("FarmKingDB.mobs[7777] = nil; table.remove(FarmKingDB.recent, 1)")
# 2.21.2: how many is the slot's stack, not the source's number (Tainted Shrubbery: 3 Living Essence, the source said 1)
L.execute('FLOOT({ { "|Hitem:2589:0|h", 3, { G(248395, 1), 1 } } }); CLOSE_LOOT()')
m = mobs(L)[248395]; assert m.k == 1 and m.i[2589][1] == 1 and m.i[2589][2] == 3, (m.k, m.i[2589][1], m.i[2589][2])
# one stack from two corpses: shared by the sources' amounts, adding up to the stack (7 by 2:1 -> 5 and 2)
L.execute('FLOOT({ { "|Hitem:2589:0|h", 7, { G(248395, 2), 2, G(248395, 3), 1 } } }); CLOSE_LOOT()')
m = mobs(L)[248395]; assert m.k == 3 and m.i[2589][1] == 3 and m.i[2589][2] == 10, (m.k, m.i[2589][1], m.i[2589][2])
# herbing a corpse is ignored, but the gathering window ends with its loot window: the next corpse counts
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "cast-2", 2366); FLOOT({ { "|Hitem:2589:0|h", 4, { G(248395, 3), 2 } } }); CLOSE_LOOT()')
assert mobs(L)[248395].i[2589][2] == 10, "herb gathering on a corpse isn't a kill's loot"
L.execute('FIRE("UNIT_SPELLCAST_SUCCEEDED", "player", "cast-3", 2366); FLOOT({ { "|Hitem:2589:0|h", 1, { G(248395, 9), 1 } } }); CLOSE_LOOT()')
L.execute('FLOOT({ { "|Hitem:2589:0|h", 2, { G(248395, 4), 2 } } }); CLOSE_LOOT()')
m = mobs(L)[248395]; assert m.k == 4 and m.i[2589][2] == 12, (m.k, m.i[2589][2])
L.execute("FarmKingDB.mobs[248395] = nil; table.remove(FarmKingDB.recent, 1)")

# Value of a kill: AH price after the cut, vendor for grey and soulbound, nothing for quest items
L.execute("""
ScannerKingDB.prices[2318] = { p = 100, m = 120, t = ScannerKing.Now(), q = 5 }
ScannerKingDB.prices[6000] = { p = 9000, t = ScannerKing.Now() }
ScannerKingDB.prices[7000] = { p = 99999, t = ScannerKing.Now() }
""")
assert ns.ItemValue(2318)[0] == 120 * 0.95 and ns.ItemValue(4865)[0] == 5 and ns.ItemValue(7000)[0] == 900 and ns.ItemValue(5000)[0] == 0
assert ns.ItemValue(2589)[0] == 13  # no auction price: vendor
v = ns.Value(299)
# 6 kills: 940 coin, 5 leather, 1 pelt
assert v.kills == 6 and abs(v.coin - 940 / 6) < 1e-9
assert abs(v.gold - (940 / 6 + 5 / 6 * 114 + 1 / 6 * 5)) < 1e-6, v.gold
assert v.best == 2318
gpk, gk = L.eval("FarmKing.GoldPerKill(299)"); assert abs(gpk - v.gold) < 1e-9 and gk == 6
# filters: no coin, no grey
L.execute("FarmKingDB.filter.coin = false; FarmKingDB.filter.q0 = false")
assert abs(ns.Value(299).gold - 5 / 6 * 114) < 1e-6
L.execute("FarmKingDB.filter.coin = true; FarmKingDB.filter.q0 = true")
print("VALUE OK")

# The farm tracker is King Maker's Farm Tracker now (tracker.py tests it in full): /fk mini shows and hides it,
# and the kills Farm detects reach its session (the kills above started one by themselves: 3 actions in 5 minutes).
hud = L.eval("KingMakerFarmTracker")
assert hud is not None and hud.shown and L.eval("TrackerKingDB.ui.hud") is True, "the session that started showed it"
fk("mini"); assert not hud.shown
fk("mini"); assert hud.shown
assert hud.collapse and hud.close and hud.body, "a UI.HUD: collapse, close, body"
assert L.eval("TrackerKing.State()") == "running" and L.eval("TrackerKing.Live().auto") is True
kills = L.eval("TrackerKing.Live().kills"); assert kills >= 3, kills
L.execute('KILL(G(299, 64), "Young Wolf"); LOOTABLE[G(299, 64)] = true; FLOOT({ { nil, 0, { G(299, 64), 10000 } } }); LOOT_ALL(); RUN_TIMERS()')
live = L.eval("TrackerKingDB.live['Jay-Forever']")
assert live.kills == kills + 1 and live.mobs[299].c == 10000 and live.coin == 10000, (live.kills, live.mobs[299].c)
assert mobs(L)[299].c == 10940, "Farm's own lifetime numbers still count"
t = texts(L)
assert "Coin" in t and "Young Wolf" not in "".join(t), t
fk("mini off"); assert not hud.shown and L.eval("TrackerKingDB.ui.hud") is False
fk("mini on"); assert hud.shown
fk("mini"); assert not hud.shown
print("MINI OK")

# The Mob Farming page without QuestieDB: mobs you've seen; Best farms needs enough kills
fk("")
assert KM.IsShown("mobs") and not KM.errorShown, last(L)
assert any("No QuestieDB: mobs you've seen." in x for x in texts(L)) and L.eval('BTN("Min kills: 5")') is not None
assert ids(ns) == [299]  # the only mob with 5+ kills
assert row(ns, "mobs", 299) is not None
# 2.20.0: a redraw with nothing changed (an item's info arriving, a scan's progress) reuses the list; data rebuilds it
n = ns.listBuilds
L.execute('FIRE("GET_ITEM_INFO_RECEIVED", 2318); RUN_TIMERS()'); KM.Refresh(); KM.Refresh()
assert ns.listBuilds == n, (n, ns.listBuilds)
# data changes while the page is open wait for the throttle (one rebuild for a burst of loot), clicks don't
ns.Refresh(); ns.Refresh(); assert ns.listBuilds == n, "a data change waits for the throttle"
L.execute("RUN_TIMERS()"); assert ns.listBuilds == n + 1, (n, ns.listBuilds)
L.execute("RUN_TIMERS()"); assert ns.listBuilds == n + 1, "nothing left pending"
L.execute("FarmKingDB.filter.minKills = 10"); KM.Refresh()
assert ids(ns) == [] and "No mob has 10+ kills" in ns.tables.mobs.empty.text
for label in ("Min kills: 10", "Min kills: 25", "Min kills: 50"):
    L.execute('BTN("%s"):Click()' % label)
assert L.eval("FarmKingDB.filter.minKills") == 1
assert sorted(ids(ns)) == [113, 299], ids(ns)
b = L.eval('SIDE("Elwynn Forest")'); assert b and b.count.text == "2"
L.execute('SIDE("All mobs"):Click()'); assert len(ids(ns)) == 2
assert L.eval('SIDE("All mobs")').active, "the open tab is highlighted"
# the filter checks write the filter
L.execute('CHECK("Coin"):Click()'); assert L.eval("FarmKingDB.filter.coin") is False
L.execute('CHECK("Coin"):Click()'); assert L.eval("FarmKingDB.filter.coin") is True
# sorting by a column header
ns.tables.mobs.headers["kills"].scripts.OnClick(ns.tables.mobs.headers["kills"])
assert ids(ns) == [299, 113], ids(ns)  # 7 wolf kills, 2 boar kills, most first
ns.tables.mobs.headers["kills"].scripts.OnClick(ns.tables.mobs.headers["kills"])
assert ids(ns) == [113, 299], ids(ns)
# right-click: favorite
row(ns, "mobs", 113).Click(row(ns, "mobs", 113), "RightButton")
assert L.eval("FarmKingDB.fav[113]") is True
L.execute('SIDE("Favorites"):Click()'); assert ids(ns) == [113]
# Recent kills: the latest first
L.execute('SIDE("Recent kills"):Click()'); assert ids(ns) == [299, 113]
L.execute('KILL(G(113, 3), "Stonetusk Boar"); RUN_TIMERS()'); assert ids(ns) == [113, 299]
L.execute('SIDE("All mobs"):Click()')
# a mob's page, inside the window
r = row(ns, "mobs", 299); r.Click(r, "LeftButton")
assert ns.CurrentMob() == 299
t = texts(L)
assert "Young Wolf" in t and "GOLD PER KILL" in t and "< Back" in t and "Track on map" in t and "Light Leather" in "".join(t), t
assert "Seen at 9 spots." in t, [x for x in t if "spot" in x]
assert "Favorite" in "".join(t)
# its three tiles explain themselves on hover, the gold one with a coin / drops breakdown
tips = L.eval("""(function()
  local out = {}
  for _, f in ipairs(FRAMES) do
    if f.labelText == "Gold per kill" or f.labelText == "Coin per kill" or f.labelText == "Kills recorded" then
      GameTooltip.lines = {}
      if f.tip and f:GetScript("OnEnter") then f:RunScript("OnEnter") end
      out[f.labelText] = table.concat(GameTooltip.lines, "\\n")
    end
  end
  return out
end)()""")
assert len(list(tips.keys())) == 3, list(tips.keys())
assert all(tips[k].startswith(k) and len(tips[k]) > len(k) + 20 for k in tips.keys()), dict(tips)
assert "Coin|" in tips["Gold per kill"] and "Drops|" in tips["Gold per kill"], tips["Gold per kill"]
# track it: pins on the world map from where it was seen
L.execute('CHECK("Track on map"):Click()')
assert L.eval("FarmKingDB.track[299]")
pins = L.eval("(function() local n = 0 for _, f in ipairs(FRAMES) do if f.mob == 299 and f.shown then n = n + 1 end end return n end)()")
assert pins == 9, pins  # two sightings, seven kills
L.execute('BTN("< Back"):Click()')
assert ns.CurrentMob() is None and len(ids(ns)) == 2
L.execute('SIDE("Tracked on map"):Click()'); assert ids(ns) == [299]
L.execute('SIDE("All mobs"):Click()')
print("UI OK")

# Guild: ask, answer, and add a guildmate's kills without double counting
L.execute("SENT = {}")
L.execute('local b = BTNS("Ask guild"); b[#b]:Click(); RUN_TIMERS()')   # the list's (the mob page has its own)
req = [L.eval("SENT")[i].text for i in range(1, len(L.eval("SENT")) + 1) if L.eval("SENT")[i].prefix == "FarmKing1"]
assert len(req) == 1 and req[0][0] == "R" and list(ns.Unpack(req[0][1:]).values()) == [113, 299 - 113], req
# Amy asks us: we answer with our own data
L.execute("SENT = {}")
L.execute('FIRE("CHAT_MSG_ADDON", "FarmKing1", "' + req[0] + '", "GUILD", "Amy-Realm"); RUN_TIMERS()')
ans = [L.eval("SENT")[i].text for i in range(1, len(L.eval("SENT")) + 1) if L.eval("SENT")[i].prefix == "FarmKing1"]
blocks = [b for a in ans for b in ns.UnpackDrops(a[1:]).values()]
wolf = [b for b in blocks if b.id == 299][0]
assert wolf.k == 7 and wolf.c == 10940 and wolf.i[2318][1] == 3 and wolf.i[2318][2] == 5
# Bob answers with 6 kills of his own
bob = list(ns.PackDrops(L.eval("{ { id = 299, k = 6, c = 600, i = { [2318] = { 2, 2 } } } }")).values())[0]
for _ in range(2):  # twice: his latest replaces his earlier answer
    L.execute('FIRE("CHAT_MSG_ADDON", "FarmKing1", "' + bob + '", "GUILD", "Bob-Realm"); RUN_TIMERS()')
assert not any("Bob" in o for o in outputs(L)), "guild sharing is silent (2.20.1)"
v = ns.Value(299); assert v.kills == 13 and v.mine == 7 and v.mates == 1 and abs(v.coin - 11540 / 13) < 1e-9
L.execute("FarmKingDB.filter.guild = false"); assert ns.Value(299).kills == 7
L.execute("FarmKingDB.filter.guild = true")
# a long loot table splits into parts and comes back whole
big = "{ { id = 77, k = 100, c = 12345, i = {" + ",".join("[%d] = { %d, %d }" % (10000 + i * 37, i, i * 3) for i in range(1, 80)) + "} } }"
msgs = list(ns.PackDrops(L.eval(big)).values())
assert len(msgs) > 1 and all(len(m) <= 250 for m in msgs)
L.execute("FarmKingDB.guild = {}")
for m_ in msgs:
    L.execute('FIRE("CHAT_MSG_ADDON", "FarmKing1", "' + m_ + '", "GUILD", "Cat-Realm")')
L.execute("RUN_TIMERS()")
cat = L.eval("FarmKingDB.guild.Cat.mobs[77]")
assert cat.k == 100 and cat.c == 12345 and len(list(cat.i.keys())) == 79 and cat.i[10000 + 37 * 50][2] == 150
# a later part whose start was missed doesn't mix into old data
L.execute('FIRE("CHAT_MSG_ADDON", "FarmKing1", "' + msgs[-1] + '", "GUILD", "Dan-Realm"); RUN_TIMERS()')
assert L.eval("FarmKingDB.guild.Dan.mobs[77]") is None
# whispers aren't trusted
L.execute('FIRE("CHAT_MSG_ADDON", "FarmKing1", "' + bob + '", "WHISPER", "Eve-Realm"); RUN_TIMERS()')
assert L.eval("FarmKingDB.guild.Eve") is None
# /fk share off: no answers
fk("share off"); L.execute("SENT = {}")
L.execute('FIRE("CHAT_MSG_ADDON", "FarmKing1", "' + req[0] + '", "GUILD", "Amy-Realm"); RUN_TIMERS()')
assert len([1 for i in range(1, len(L.eval("SENT")) + 1) if L.eval("SENT")[i].prefix == "FarmKing1"]) == 0
fk("share on"); assert L.eval("FarmKingDB.answer") is True
# /fk forget guild
fk("forget guild"); assert L.eval("next(FarmKingDB.guild)") is None and "Forgot" in last(L)
print("GUILD OK")

# The crown: quick actions, tooltip line; Home tile; Settings section; slash leftovers
L.execute('KingMakerMinimapButton:Click("RightButton")')
for label in ("Mob Farming", "This zone's mobs", "Farm Tracker"):
    assert L.eval('MENU_ITEM("%s") ~= nil' % label), label
assert L.eval('MENU_ITEM("Farm tracker")') is None, "Farm's own tracker action is gone"
L.execute('MENU_ITEM("Farm Tracker").fn()'); assert hud.shown and L.eval("TrackerKingDB.ui.hud") is True
L.execute('KingMakerMinimapButton:Click("RightButton"); MENU_ITEM("Farm Tracker").fn()'); assert not hud.shown
KM.Show("home")
L.execute('KingMakerMinimapButton:Click("RightButton"); MENU_ITEM("This zone\'s mobs").fn()')
assert KM.CurrentPage() == "mobs" and L.eval('SIDE("This zone")').active
assert sorted(ids(ns)) == [113, 299]  # both seen in Elwynn
L.execute('KingMakerMinimapButton.scripts.OnEnter(KingMakerMinimapButton)')
assert any("kills recorded." in str(x) for x in L.eval("GameTooltip.lines").values())
KM.Show("home")
assert "FARMING NOW" in texts(L), "a session is live: the Farm Tracker's Home tile shows it"
KM.OpenSettings("farm")
assert not KM.errorShown, last(L)
t = texts(L); assert any("Settings > Farm Tracker" in x for x in t) and "Forget every guildmate's drop data" in t
fk("button"); assert "/km button" in last(L)
fk("status"); assert "mobs seen" in last(L)
fk("help"); assert any("/fk mini" in o and "/farm" in o for o in outputs(L))
fk("mob 299"); assert KM.CurrentPage() == "mobs" and ns.CurrentMob() == 299
assert not KM.errorShown, last(L)
print("SHELL OK")

# ---------------------------------------------------------------- with QuestieDB
L, KM, ns = load(questie=True)
fk = L.eval("SlashCmdList.FARMKING")
assert ns.QuestieAvailable() and not ns.QuestieReady()
fk("")
L.execute("RUN_TIMERS()")
assert ns.QuestieReady()
qm = ns.QuestieMobs()
assert qm[299] and qm[113] and qm[500] and not qm[600] and not qm[700] and not qm[1]  # hostile mobs only
assert list(ns.QuestieDrops(299).values()) == [2318] and sorted(ns.QuestieDrops(500).values()) == [2589, 8000]
info = ns.MobInfo(500); assert info.name == "Riverpaw Gnoll" and info.lmin == 10 and info.rank == "elite" and info.map == 1436
L.execute("FarmKingDB.filter.minKills = 1")
L.execute('SIDE("All mobs"):Click()')
assert sorted(ids(ns)) == [113, 299, 500]
L.execute('SIDE("Westfall"):Click()'); assert ids(ns) == [500]
assert any("QuestieDB: every mob." in x for x in texts(L))
# the gnoll's page lists drops nobody has seen yet, and its spawn points come from QuestieDB
r = row(ns, "mobs", 500); r.Click(r, "LeftButton")
t = texts(L)
assert "Riverpaw Gnoll |cffffd100(elite)|r" in t and "1 spawn points from QuestieDB." in t, t
assert t.count("|cff808080not seen|r") == 2
spots = ns.Spots(500)[0]; assert spots[1][1] == 1436 and abs(spots[1][2] - 0.3) < 1e-9
# killing a QuestieDB mob you've never targeted still works
L.execute('FLOOT({ { "|Hitem:8000:0|h", 1, { G(500, 1), 1 } } })')
assert mobs(L)[500].k == 1 and ns.Value(500).kills == 1
print("QUESTIEDB OK")

# Hunting an item: search items, pick one, every mob that drops it, highest level first
L.execute('KILL(G(299, 70), "Young Wolf"); LOOTABLE[G(299, 70)] = true; FLOOT({ { "|Hitem:2318:0|h", 1, { G(299, 70), 1 } } })')
L.execute('BTN("< Back"):Click()')
L.execute('BTN("Mobs"):Click()')
assert L.eval('BTN("Items")') is not None and ns.CurrentMode() == "mobs"
# item search waits for a pause in the typing: one search for "lea" + "leather", not one per keystroke
L.execute("RUN_TIMERS()"); KM.Refresh(); n = ns.listBuilds  # the loot above, applied
L.execute('TYPE("lea")'); L.execute('TYPE("leather")')
assert ns.listBuilds == n and ns.CurrentMode() == "mobs", "nothing searched while typing"
L.execute("RUN_TIMERS()")
assert ns.listBuilds == n + 1, (n, ns.listBuilds)
assert ns.CurrentMode() == "items" and ids(ns) == [2318], ids(ns)
t = texts(L); assert "DROPPED BY" in t and "BEST CHANCE" in t
assert any("Light Leather" in x for x in t) and "2" in t and "100%" in t, t
L.execute("SEARCHBOX():SetText('')")
r = row(ns, "items", 2318); r.Click(r, "LeftButton")
assert ns.CurrentMode() == "hunt" and ids(ns) == [113, 299], ids(ns)  # boar (5-6) above wolf (1-2)
t = texts(L); assert "SPAWNS" in t and "CHANCE" in t
assert any("dropped by 2 mobs, levels 1-6, 3 spawn points" in x for x in t), [x for x in t if "dropped" in x]
# its mob page, then back to the hunt
r = row(ns, "hunt", 299); r.Click(r, "LeftButton"); assert "Young Wolf" in texts(L) and ns.CurrentMob() == 299
L.execute('BTN("< Back"):Click()'); assert ids(ns) == [113, 299]
# a shift-clicked link in the search box hunts that item
L.execute("TYPE('|Hitem:8000::|h[Rare Gem]|h')")
assert ids(ns) == [500]
# other modules (Econ) open it straight on an item
KM.Toggle(False)
L.eval("FarmKing").ShowItem(2318); assert KM.IsShown("mobs") and ids(ns) == [113, 299]
# a tab goes back to mobs
L.execute('SIDE("All mobs"):Click()'); assert len(ids(ns)) == 3
print("HUNT OK")

# 2.20.0 performance: loot while the page is open waits for the throttle; seen mobs' info and spots are kept
# until their record changes; zooming the map only resizes the pins; session notes are pruned out of combat
KM.Show("mobs"); L.execute("RUN_TIMERS()"); KM.Refresh()
n, sb = ns.listBuilds, ns.sideBuilds
L.execute('KILL(G(299, 80), "Young Wolf"); LOOTABLE[G(299, 80)] = true; FLOOT({ { "|Hitem:2318:0|h", 1, { G(299, 80), 1 } } })')
L.execute('FLOOT({ { "|Hitem:2318:0|h", 1, { G(299, 81), 1 } } })')
KM.Refresh(); assert ns.listBuilds == n and ns.sideBuilds == sb, "a loot doesn't rebuild the open list at once"
L.execute("RUN_TIMERS()"); assert ns.listBuilds == n + 1 and ns.sideBuilds == sb + 1, (n, ns.listBuilds, sb, ns.sideBuilds)
same = L.eval("function(ns, id) return ns.MobInfo(id) == ns.MobInfo(id) end")
assert same(ns, 299), "a seen mob's info is kept"
before = L.eval("function(ns) return ns.MobInfo(299) end")(ns)
L.execute('UNITS.target = { guid = G(299, 90), name = "Young Wolf", level = 7 }; FIRE("PLAYER_TARGET_CHANGED")')
after = ns.MobInfo(299); assert after.lmax == 7 and before.lmax != 7, "seeing it again redoes its info"
spots_same = L.eval("function(ns, id) return ns.Spots(id) == ns.Spots(id) end")
L.execute('PLAYER.x, PLAYER.y = 0.61, 0.62; UNITS.target = { guid = G(4242, 1), name = "Lone Kobold", level = 3 }; FIRE("PLAYER_TARGET_CHANGED")')
assert spots_same(ns, 4242) and len(ns.Spots(4242)[0]) == 1, "spots are kept"
L.execute('PLAYER.x, PLAYER.y = 0.71, 0.72; UPTIME = UPTIME + 31; UNITS.target = { guid = G(4242, 2), name = "Lone Kobold", level = 3 }; FIRE("PLAYER_TARGET_CHANGED")')
sp = ns.Spots(4242)[0]; assert len(sp) == 2 and abs(sp[2][2] - 0.71) < 1e-9, "a new spot shows at once"
# zooming: same pins, only resized (no spot lookups)
ns.SetTracked(299, True); L.execute("WorldMapFrame:Show(); FIRE('PLAYER_LOGIN')"); ns.UpdateMapPins()
calls = L.eval("(function(ns) local n = 0; local old = ns.Spots; ns.Spots = function(...) n = n + 1 return old(...) end; return function() return n end, function() ns.Spots = old end end)")
cnt, restore = calls(ns)
L.execute("WorldMapFrame:OnCanvasScaleChanged()")
assert cnt() == 0, "a zoom doesn't look spots up again"
restore(); ns.SetTracked(299, False)
# out of combat, corpses over an hour old are forgotten (saved), along with the session's notes
L.execute("FarmKingDB.corpses['Creature-0-0-0-0-1-1'] = NOW - 4000; UPTIME = UPTIME + 120; FIRE('PLAYER_REGEN_ENABLED')")
assert L.eval("FarmKingDB.corpses['Creature-0-0-0-0-1-1']") is None
print("PERF OK")

# 2.18.0: White Items is gone
fk("white"); assert KM.CurrentPage() != "whites" and not KM.errorShown, last(L)
assert L.eval("FarmKing.IsDrop(2318)") and not L.eval("FarmKing.IsDrop(12345)")
print("DROPS OK")

# QuestieDB is read in slices of about 4 ms a frame (debugprofilestop), not a fixed count
L, KM, ns = load(questie=True, extra="CLOCK = 0; function debugprofilestop() CLOCK = CLOCK + 1 return CLOCK end")
L.eval("SlashCmdList.FARMKING")("")
steps = L.eval("(function() local n = 0 while #TIMERS > 0 and n < 100 do local fn = table.remove(TIMERS, 1) fn() n = n + 1 end return n end)()")
assert ns.QuestieReady() and steps >= 3, steps
qm = ns.QuestieMobs(); assert qm[299] and qm[500] and not qm[600]
assert sorted(ns.QuestieDrops(500).values()) == [2589, 8000]
print("QUESTIE BUDGET OK")

# Moving 1.x data in from a Farm_King stub folder: the shape is kept, the old button settings go
OLD = ("FarmKingDB = { mobs = { [299] = { k = 3, c = 90, i = { [2318] = { 1, 2 } }, z = {}, p = {}, name = 'Young Wolf' } }, "
       "ui = { button = true, buttonAngle = 115, mini = true, miniPos = { 'CENTER', 'CENTER', 10, 20 } }, filter = { minKills = 10 } }")
L, KM, ns = load(stubs={"Farm_King": OLD})
assert L.eval("KingMakerDB.moved.FarmKingDB") is not None
assert L.eval("FarmKingDB.mobs[299].k") == 3 and L.eval("FarmKingDB.filter.minKills") == 10 and L.eval("FarmKingDB.filter.q0") is True
assert L.eval("FarmKingDB.ui.button") is None and L.eval("FarmKingDB.ui.buttonAngle") is None
assert ns.db.mobs[299].k == 3 and ns.Value(299).kills == 3
L.execute('FIRE("PLAYER_LOGIN")')   # the tracker was on in 1.x: the Farm Tracker comes back where it was
hud = L.eval("KingMakerFarmTracker")
assert hud and hud.shown and hud.points[1][1] == "CENTER" and hud.points[1][4] == 10
assert L.eval("FarmKingDB.ui.mini") is None and L.eval("FarmKingDB.ui.miniPos") is None and L.eval("FarmKingDB.session") is None
print("MIGRATION OK")

print("farm: ok")
