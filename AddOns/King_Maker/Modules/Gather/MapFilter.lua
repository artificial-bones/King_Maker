local _, KM = ...
local ns = KM.Module("Gather")
local UI = KM.UI
local C = UI.C

-- The filter panel on the world map: a small button in the map's corner opens a panel with a tick for every node
-- type and every node name you have markers for (Copper, Thorium, Peacebloom, ...), with how many are on the map
-- you're looking at. Untick what you don't want to see; it's saved in the active profile (profile.hide, read by
-- ns.Visible), so a profile is a saved set of filters. The panel stays open (or closed) across map opens.
--
-- Forever's gamepad interface walks the map's frames from secure code, so nothing here writes into the map:
-- no AddOverlayFrame, no data provider, no OnShow/OnHide script on a frame under the map, and every frame is made
-- with no parent and only then moved under it (the gamepad interface follows frames created inside an open window).
-- The panel's OnUpdate only runs while it shows: it redraws when the map changes or the markers did (MapFilterDirty).

local W = 244               -- panel width
local HEAD, FOOT = 32, 66   -- title bar, the ticks and buttons at the bottom
local TYPE_H, NAME_H = 24, 19
local MAX_LIST = 380        -- tallest the list gets before it scrolls
local ICON = "Interface\\Icons\\Trade_Mining"

local button, panel
local headers, rows = {}, {}  -- type header rows (one per type), name rows (pooled)
local dirty, shownMap, everyZone = true, nil, false

-- A frame made with no parent, then moved under parent (see the top of the file).
local function under(parent, frameType)
    local f = CreateFrame(frameType or "Frame")
    if parent then f:SetParent(parent) end
    return f
end

local function container()
    return WorldMapFrame and (WorldMapFrame.ScrollContainer or WorldMapFrame)
end

-- Our frames sit on WorldMapFrame (as ShortestPathForever's map button does), anchored to the canvas container, raised
-- above the canvas once they're there: a frame takes its parent's strata and level when it's moved under it.
local function lift(f, above)
    f:SetFrameStrata("HIGH")
    local base = above and above.GetFrameLevel and above:GetFrameLevel() or 1
    f:SetFrameLevel(math.min(9000, base + 20))
end

local function viewedMap()
    return WorldMapFrame and WorldMapFrame.GetMapID and WorldMapFrame:GetMapID() or nil
end

local function changed()
    ns.Refresh()
    KM.Refresh("gathering")
end

---------------------------------------------------------------------------
-- What the panel lists
---------------------------------------------------------------------------

-- { [type] = { count = markers of that type listed, names = { { key, name, node, here, total }, ... } } }.
-- Names on mapID, or in every zone with "All zones" (and on a map with no markers, e.g. a continent).
function ns.FilterList(mapID, all)
    local byKey, onMap = {}, false
    for m, list in pairs(ns.db.nodes) do
        for _, node in ipairs(list) do
            if ns.TYPES[node.t] then
                local key = ns.NameKey(node.t, node.n)
                local e = byKey[key]
                if not e then
                    e = { key = key, t = node.t, name = node.n, node = node, here = 0, total = 0 }
                    byKey[key] = e
                end
                e.total = e.total + 1
                if m == mapID then e.here = e.here + 1; onMap = true end
            end
        end
    end
    all = all or not onMap
    local out = {}
    for _, t in ipairs(ns.TYPE_ORDER) do out[t] = { count = 0, names = {} } end
    for _, e in pairs(byKey) do
        if all or e.here > 0 then
            local g = out[e.t]
            table.insert(g.names, e)
            g.count = g.count + (all and e.total or e.here)
        end
    end
    for _, t in ipairs(ns.TYPE_ORDER) do
        table.sort(out[t].names, function(a, b)
            if (a.name == nil) ~= (b.name == nil) then return b.name == nil end -- unnamed last
            return (a.name or ""):lower() < (b.name or ""):lower()
        end)
    end
    return out, all
end

---------------------------------------------------------------------------
-- Rows
---------------------------------------------------------------------------

local function setTextColor(fs, c, dim)
    local k = dim and 0.45 or 1
    fs:SetTextColor(c[1] * k, c[2] * k, c[3] * k, 1)
end

-- A row: the whole line is clickable and works the tick.
local function makeRow(h)
    local r = under(nil, "Button")
    r:SetHeight(h)
    r.hover = UI.Fill(r, C.hover)
    r.hover:Hide()
    r.check = UI.Check(r, function(v) if r.onToggle then r.onToggle(v) end end)
    r.text = UI.Text(r, 12, C.text)
    r.count = UI.Text(r, 11, C.muted, "RIGHT")
    r.count:SetPoint("RIGHT", -6, 0)
    r.count:SetWidth(34)
    r:SetScript("OnEnter", function(self) self.hover:Show() end)
    r:SetScript("OnLeave", function(self) self.hover:Hide() end)
    r:SetScript("OnClick", function(self) self.check:GetScript("OnClick")(self.check) end)
    return r
end

local function typeHeader(t)
    local r = makeRow(TYPE_H)
    r.t = t
    r.check:SetPoint("LEFT", 6, 0)
    r.icon = r:CreateTexture(nil, "ARTWORK")
    r.icon:SetSize(16, 16)
    r.icon:SetPoint("LEFT", 28, 0)
    r.icon:SetTexture(ns.TYPES[t].icon)
    r.text:SetPoint("LEFT", r.icon, "RIGHT", 6, 0)
    r.text:SetText(ns.TYPES[t].label)
    r.count:SetPoint("RIGHT", -74, 0)
    r.onToggle = function(v) ns.S().show[t] = v; changed() end
    -- All / None: every name listed under this type
    local function setAll(show)
        local s = ns.S()
        if show then s.show[t] = true end
        for _, e in ipairs(r.names or {}) do s.hide[e.key] = (not show) or nil end
        changed()
    end
    r.all = UI.Button(r, "All", 32, 16, function() setAll(true) end, "ghost")
    r.all:SetPoint("RIGHT", -38, 0)
    r.all.label:SetFont(STANDARD_TEXT_FONT or "Fonts\\FRIZQT__.TTF", 10, "")
    UI.Tip(r.all, "Show every " .. ns.TYPES[t].label:lower() .. " name listed here.")
    r.none = UI.Button(r, "None", 34, 16, function() setAll(false) end, "ghost")
    r.none:SetPoint("RIGHT", -4, 0)
    r.none.label:SetFont(STANDARD_TEXT_FONT or "Fonts\\FRIZQT__.TTF", 10, "")
    UI.Tip(r.none, "Hide every " .. ns.TYPES[t].label:lower() .. " name listed here. Markers you add later with a new name still show.")
    return r
end

local function nameRow()
    local r = makeRow(NAME_H)
    r.check:SetPoint("LEFT", 22, 0)
    r.icon = r:CreateTexture(nil, "ARTWORK")
    r.icon:SetSize(14, 14)
    r.icon:SetPoint("LEFT", 44, 0)
    r.text:SetPoint("LEFT", r.icon, "RIGHT", 6, 0)
    r.text:SetPoint("RIGHT", r.count, "LEFT", -4, 0)
    r.onToggle = function(v)
        if r.key then ns.S().hide[r.key] = (not v) or nil; changed() end
    end
    return r
end

---------------------------------------------------------------------------
-- Drawing the panel
---------------------------------------------------------------------------

local function layout()
    if not (panel and ns.db) then return end
    dirty = false
    shownMap = viewedMap()
    local s = ns.S()
    s.hide = s.hide or {}
    local groups, all = ns.FilterList(shownMap, everyZone)
    local child = panel.scroll.child
    local y, used = 0, 0
    for _, t in ipairs(ns.TYPE_ORDER) do
        local g, h = groups[t], headers[t]
        local on = s.show[t] and true or false
        h.names = g.names
        h:ClearAllPoints()
        h:SetPoint("TOPLEFT", child, "TOPLEFT", 0, -y)
        h:SetPoint("RIGHT", child, "RIGHT", 0, 0)
        h.check:SetChecked(on)
        setTextColor(h.text, ns.TYPES[t].color, not on)
        h.count:SetText(g.count > 0 and KM.Commas(g.count) or "")
        h.all:SetShown(#g.names > 0)
        h.none:SetShown(#g.names > 0)
        h:Show()
        y = y + TYPE_H
        for _, e in ipairs(g.names) do
            used = used + 1
            local r = rows[used]
            if not r then
                r = nameRow()
                r:SetParent(child)
                rows[used] = r
            end
            r.key = e.key
            r:ClearAllPoints()
            r:SetPoint("TOPLEFT", child, "TOPLEFT", 0, -y)
            r:SetPoint("RIGHT", child, "RIGHT", 0, 0)
            local shown = not s.hide[e.key]
            r.check:SetChecked(shown)
            r.icon:SetTexture(ns.NodeIcon(e.node))
            r.icon:SetDesaturated(not (on and shown))
            r.text:SetText(e.name or ("Unnamed " .. ns.TYPES[t].label:lower()))
            setTextColor(r.text, C.text, not (on and shown))
            r.count:SetText(KM.Commas(all and e.total or e.here))
            r:Show()
            y = y + NAME_H
        end
        y = y + 4
    end
    for i = used + 1, #rows do rows[i]:Hide() end

    -- "Only show these names" (Gathering page or /gt only) filters on top of the ticks: say so, offer to clear it.
    local only = s.only and not s.only:match("^%s*$") and s.only or nil
    local noticeH = only and 22 or 0
    panel.notice:SetShown(only ~= nil)
    if only then panel.notice.text:SetText("Only: " .. only) end
    panel.scroll:ClearAllPoints()
    panel.scroll:SetPoint("TOPLEFT", 4, -(HEAD + noticeH))
    panel.scroll:SetPoint("BOTTOMRIGHT", -4, FOOT)

    panel.where:SetText(all and (everyZone and "All zones" or "No markers on this map: all zones")
        or (shownMap and ns.MapName(shownMap) or ""))
    panel.profile:SetLabel(ns.ActiveProfile())
    panel.shared:SetChecked(s.showShared)
    panel.minimap:SetChecked(s.minimap)
    panel.every:SetChecked(everyZone)

    local mapH = container() and container():GetHeight() or 0
    local room = mapH > 0 and math.max(120, mapH - HEAD - FOOT - noticeH - 60) or MAX_LIST
    local listH = math.min(y, MAX_LIST, room)
    panel:SetHeight(HEAD + noticeH + listH + FOOT)
    panel.scroll:SetContentHeight(y)
end

function ns.MapFilterDirty() dirty = true end

local function build()
    local p = under(nil, "Frame")
    p:SetSize(W, 300)
    p:SetFrameStrata("HIGH")
    p:EnableMouse(true)          -- clicks on the panel don't fall through to the map
    UI.Fill(p, C.bg)
    UI.Border(p, { 1, 1, 1, 0.10 })
    UI.GoldEdge(p)

    local title = UI.Text(p, 13, C.accent)
    title:SetPoint("TOPLEFT", 10, -8)
    title:SetText("Gathering")
    p.where = UI.Text(p, 10, C.muted)
    p.where:SetPoint("TOPLEFT", 10, -21)
    p.where:SetWidth(W - 120)
    p.close = UI.CloseButton(p, function() p:Hide(); if button then button:SetActive(false) end end)
    p.close:SetSize(18, 18)
    p.close:SetPoint("TOPRIGHT", -6, -6)
    p.profile = UI.Button(p, "", 84, 18, function(self) ns.ProfileMenu(self) end)
    p.profile:SetPoint("RIGHT", p.close, "LEFT", -4, 0)
    UI.Tip(p.profile, "Profile: each one keeps its own filters. Click to switch.")

    p.notice = under(p, "Frame")
    p.notice:SetPoint("TOPLEFT", 6, -HEAD)
    p.notice:SetPoint("TOPRIGHT", -6, -HEAD)
    p.notice:SetHeight(20)
    UI.Fill(p.notice, { C.warn[1], C.warn[2], C.warn[3], 0.10 })
    p.notice.text = UI.Text(p.notice, 11, C.warn)
    p.notice.text:SetPoint("LEFT", 6, 0)
    p.notice.text:SetPoint("RIGHT", -52, 0)
    local clear = UI.Button(p.notice, "Clear", 44, 16, function()
        ns.S().only = ""
        changed()
    end)
    clear:SetPoint("RIGHT", -2, 0)
    UI.Tip(clear, "Stop showing only these names (set on the Gathering page or with /gt only).")

    p.scroll = UI.Scroll(p)
    p.scroll.child:SetWidth(W - 8)
    for _, t in ipairs(ns.TYPE_ORDER) do
        headers[t] = typeHeader(t)
        headers[t]:SetParent(p.scroll.child)
    end

    local function tick(label, x, set, tip)
        local cb = UI.CheckLabel(p, label, function(v) set(v); changed() end, tip)
        cb.frame:SetPoint("BOTTOMLEFT", x, 38)
        return cb
    end
    p.shared = tick("Guild", 10, function(v) ns.S().showShared = v end, "Show markers shared by guildmates (and imports).")
    p.minimap = tick("Minimap", 78, function(v) ns.S().minimap = v end, "Show markers on the minimap too.")
    p.every = UI.CheckLabel(p, "All zones", function(v) everyZone = v; layout() end,
        "List names from every zone, not only the map you're looking at.")
    p.every.frame:SetPoint("BOTTOMLEFT", 158, 38)

    local showAll = UI.Button(p, "Show all", 84, 20, function()
        local s = ns.S()
        wipe(s.hide)
        for _, t in ipairs(ns.TYPE_ORDER) do s.show[t] = true end
        s.only = ""
        changed()
    end)
    showAll:SetPoint("BOTTOMLEFT", 8, 8)
    UI.Tip(showAll, "Tick every type and name again, and clear Only show these names.")
    local more = UI.Button(p, "More options", 110, 20, function() ns.OpenSettings() end)
    more:SetPoint("BOTTOMRIGHT", -8, 8)
    UI.Tip(more, "The Gathering page: profiles, auto-tagging, marker size, deleting markers, sharing codes.")

    local wait = 0
    p:SetScript("OnUpdate", function(_, elapsed)
        wait = wait + (elapsed or 0)
        if wait < 0.2 then return end
        wait = 0
        if dirty or viewedMap() ~= shownMap then layout() end
    end)
    p:Hide()
    p:SetParent(WorldMapFrame)
    lift(p, button)
    panel = p
end

---------------------------------------------------------------------------
-- The button in the map's corner
---------------------------------------------------------------------------

-- Where it goes by default: the map's top-right column, where Questie (Krowi_WorldMapButtons) and ShortestPath put
-- theirs, below whatever small buttons are anchored there (the top-left holds the zone menus). Only reads the map.
local function columnBottom()
    local c = container()
    local lowest = -2
    local function scan(...)
        for i = 1, select("#", ...) do
            local f = select(i, ...)
            if f ~= button and f ~= panel and type(f) == "table" and f.IsShown and f:IsShown() and f.GetPoint then
                local ok, point, _, _, x, y = pcall(f.GetPoint, f, 1)
                local w, h = f:GetWidth() or 0, f:GetHeight() or 0
                if ok and point == "TOPRIGHT" and type(x) == "number" and type(y) == "number" and x > -80 and y <= 0
                    and h > 0 and h < 60 and w < 60 and y - h < lowest then
                    lowest = y - h
                end
            end
        end
    end
    if c and c.GetChildren then scan(c:GetChildren()) end
    if c ~= WorldMapFrame and WorldMapFrame.GetChildren then scan(WorldMapFrame:GetChildren()) end
    return lowest - 4
end

local placedY
local function place()
    local pos, c = ns.db.ui.mapButtonPos, container()
    button:ClearAllPoints()
    if pos then
        button:SetPoint("TOPLEFT", c, "TOPLEFT", pos.x, pos.y)
    else
        placedY = columnBottom()
        button:SetPoint("TOPRIGHT", c, "TOPRIGHT", -4, placedY)
    end
    -- the panel opens toward the middle of the map
    if panel then
        panel:ClearAllPoints()
        local cw = c and c:GetWidth() or 0
        if pos and cw > 0 and pos.x < cw / 2 then
            panel:SetPoint("TOPLEFT", button, "TOPRIGHT", 4, 0)
        else
            panel:SetPoint("TOPRIGHT", button, "TOPLEFT", -4, 0)
        end
    end
end

-- /gt mapbutton status: what the game says about the button, for a bug report.
function ns.MapButtonStatus()
    if not WorldMapFrame then return KM.Print(ns, "Map button: there's no world map frame yet.") end
    if not button then
        return KM.Print(ns, "Map button: not built (" .. (ns.db.ui.mapButton and "on" or "off") .. ").")
    end
    local point, rel, _, x, y = button:GetPoint(1)
    KM.Print(ns, string.format("Map button: %s, %s, strata %s level %s (map level %s), %s %s %s, %dx%d, panel %s.",
        ns.db.ui.mapButton and "on" or "off", button:IsVisible() and "visible" or "not visible",
        tostring(button:GetFrameStrata()), tostring(button:GetFrameLevel()), tostring(WorldMapFrame:GetFrameLevel()),
        tostring(point), tostring(x), tostring(y), button:GetWidth() or 0, button:GetHeight() or 0,
        panel and panel:IsShown() and "open" or "closed"))
end

function ns.ToggleMapFilter()
    if not panel then return end
    if panel:IsShown() then
        panel:Hide()
    else
        layout()
        panel:Show()
    end
    button:SetActive(panel:IsShown())
end

local function makeButton()
    local b = under(nil, "Button")
    b:SetSize(28, 28)
    b:SetFrameStrata("HIGH")
    b.bg = UI.Fill(b, C.bg)
    b.edges = UI.Border(b, { 1, 1, 1, 0.18 })
    b.icon = b:CreateTexture(nil, "ARTWORK")
    b.icon:SetPoint("TOPLEFT", 3, -3)
    b.icon:SetPoint("BOTTOMRIGHT", -3, 3)
    b.icon:SetTexture(ICON)
    b.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
    function b:SetActive(on)
        for _, e in ipairs(self.edges) do UI.SetColor(e, on and C.accent or { 1, 1, 1, 0.18 }) end
    end
    b:RegisterForClicks("LeftButtonUp")
    b:SetScript("OnClick", function() UI.Click(); ns.ToggleMapFilter() end)
    -- Shift-drag moves it (it remembers where, relative to the map's top-left corner); /gt mapbutton reset puts it back.
    b:SetMovable(true)
    b:RegisterForDrag("LeftButton")
    b:SetScript("OnDragStart", function(self) if IsShiftKeyDown() then self.moving = true; self:StartMoving() end end)
    b:SetScript("OnDragStop", function(self)
        if not self.moving then return end
        self.moving = false
        self:StopMovingOrSizing()
        local c = container()
        local x, y = (self:GetLeft() or 0) - (c:GetLeft() or 0), (self:GetTop() or 0) - (c:GetTop() or 0)
        local cw, ch = c:GetWidth() or 0, c:GetHeight() or 0
        if cw > 0 then x = math.max(0, math.min(cw - 28, x)) end
        if ch > 0 then y = math.min(0, math.max(28 - ch, y)) end
        ns.db.ui.mapButtonPos = { x = math.floor(x + 0.5), y = math.floor(y + 0.5) }
        place()
    end)
    b:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:AddLine("Gathering filters", C.accent[1], C.accent[2], C.accent[3])
        GameTooltip:AddLine("Click: choose which nodes show on the map.", 1, 1, 1)
        GameTooltip:AddLine("Shift-drag: move this button.", 0.6, 0.6, 0.6)
        GameTooltip:AddLine("King Maker. /gt mapbutton off hides it.", 0.5, 0.5, 0.5)
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    -- While the map shows: once a second, step below any button another addon put in the column since.
    local wait = 0
    b:SetScript("OnUpdate", function(self, elapsed)
        wait = wait + (elapsed or 0)
        if wait < 1 then return end
        wait = 0
        if not ns.db.ui.mapButtonPos and not self.moving and columnBottom() ~= placedY then place() end
    end)
    b:SetParent(WorldMapFrame)
    lift(b, container())
    return b
end

-- Shows or hides the button (and the panel with it) from the account-wide setting.
function ns.UpdateMapButton()
    if not (ns.db and WorldMapFrame) then return end
    if ns.db.ui.mapButton and not button then
        button = makeButton()
        build()
        place()
        ns.mapButton, ns.mapPanel = button, panel -- for tests
    end
    if not button then return end
    place()
    button:SetShown(ns.db.ui.mapButton and true or false)
    if not ns.db.ui.mapButton and panel then panel:Hide(); button:SetActive(false) end
end

local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_LOGIN")
f:RegisterEvent("ADDON_LOADED") -- the world map may load on demand
f:SetScript("OnEvent", function(self, event, name)
    if event == "ADDON_LOADED" and name ~= "Blizzard_WorldMap" then return end
    if not (WorldMapFrame and ns.db) then return end
    self:UnregisterAllEvents()
    local ok, err = pcall(ns.UpdateMapButton)
    if not ok then KM.Print(ns, "The world map filter button couldn't be added: " .. tostring(err)) end
end)
