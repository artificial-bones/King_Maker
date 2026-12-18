local _, KM = ...
local ns = KM.Module("Gather")

local HBDPins = LibStub("HereBeDragons-Pins-2.0")
local REF = "gather_king"   -- the HereBeDragons owner key stays the 1.x name
local MASK = "Interface\\CharacterFrame\\TempPortraitAlphaMask"
local RING = "Interface\\AddOns\\King_Maker\\Textures\\ring"

local pool = {}
local active = {}

local function onEnter(self)
    local node = self.node
    local info = ns.TYPES[node.t]
    self:SetAlpha(1)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    local c = ns.NodeColor(node)
    GameTooltip:AddLine(node.n or info.label, c[1], c[2], c[3])
    if node.n then GameTooltip:AddLine(info.label, 1, 1, 1) end
    local note = ns.NodeNote(node)
    if note then GameTooltip:AddLine(note, 1, 1, 1, true) end
    if node.alt then
        local also = {}
        for name in pairs(node.alt) do
            if name ~= node.n and not ns.IsVaguer(name, node.n) then table.insert(also, name) end
        end
        table.sort(also)
        if #also > 0 then GameTooltip:AddLine("Also spawns here: " .. table.concat(also, ", "), 0.8, 0.8, 0.8, true) end
    end
    GameTooltip:AddLine(ns.MapName(self.mapID) .. "  " .. ns.FormatCoords(node.x, node.y), 0.8, 0.8, 0.8)
    if node.from then
        GameTooltip:AddLine("Shared by the guild", 0.4, 0.8, 1) -- 2.20.1: never a guildmate's name
    end
    if node.lastHarvest then
        local mins = math.floor((time() - node.lastHarvest) / 60)
        GameTooltip:AddLine("Harvested " .. (mins < 1 and "just now" or (mins .. " min ago")), 0.8, 0.8, 0.8)
    end
    local total, mine, items = ns.CombinedStats(node)
    if total > 0 then
        local who = (mine == total) and "" or (" (you: " .. mine .. ", guild: " .. (total - mine) .. ")")
        GameTooltip:AddLine("Harvested " .. total .. " time" .. (total == 1 and "" or "s") .. who, 1, 0.82, 0)
        local worth, oldest, priced = 0, nil, false
        for i, it in ipairs(items) do
            local price, t = ns.Price(it.id)
            if price then
                worth = worth + price * it.q / total
                priced = true
                if t and (not oldest or t < oldest) then oldest = t end
            end
            if i <= 8 then
                local pct = it.n / total * 100
                local right = pct >= 20 and string.format("%d%%  avg %.1f", pct + 0.5, it.q / it.n)
                    or string.format("%d%%  (%d of %d)", pct + 0.5, it.n, total)
                local left = "  " .. ns.ItemName(it.id) .. (price and ("  " .. ns.FormatMoney(price)) or "")
                GameTooltip:AddDoubleLine(left, right, 1, 1, 1, 0.8, 0.8, 0.8)
            end
        end
        if priced then
            GameTooltip:AddLine("Worth about " .. ns.FormatMoney(worth) .. " per harvest", 0.4, 1, 0.4)
            GameTooltip:AddLine("Prices from " .. ns.PriceAge(oldest), 0.5, 0.5, 0.5)
        end
    elseif node.item then
        local price, t = ns.Price(node.item)
        if price then
            GameTooltip:AddLine(ns.ItemName(node.item) .. ": " .. ns.FormatMoney(price) .. " each", 1, 1, 1)
            GameTooltip:AddLine("Price from " .. ns.PriceAge(t), 0.5, 0.5, 0.5)
        end
    end
    GameTooltip:AddLine("Right-click for delete options", 0.5, 0.5, 0.5)
    GameTooltip:Show()
end

local function onLeave(self)
    self:SetAlpha(self.stateAlpha or self.baseAlpha or 1)
    GameTooltip:Hide()
end

local function showMenu(pin)
    local mapID, node = pin.mapID, pin.node
    local label = node.n or ns.TYPES[node.t].label
    MenuUtil.CreateContextMenu(pin, function(_, root)
        root:CreateTitle(label .. "  " .. ns.FormatCoords(node.x, node.y))
        root:CreateButton("Delete this node", function() ns.RemoveNode(mapID, node) end)
    end)
end

local function onMouseUp(self, button)
    if button ~= "RightButton" or not self.node then return end
    GameTooltip:Hide()
    if IsShiftKeyDown() or not (MenuUtil and MenuUtil.CreateContextMenu) then
        ns.RemoveNode(self.mapID, self.node)
    else
        showMenu(self)
    end
end

local function newPin()
    local f = CreateFrame("Frame")
    f:SetSize(16, 16)
    -- Round icon inside a colored ring (the ring color is the profession).
    f.ring = f:CreateTexture(nil, "BACKGROUND")
    f.ring:SetAllPoints()
    f.ringMask = f:CreateMaskTexture()
    f.ringMask:SetAllPoints(f.ring)
    f.ringMask:SetTexture(MASK, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
    f.ring:AddMaskTexture(f.ringMask)
    f.icon = f:CreateTexture(nil, "ARTWORK")
    f.icon:SetPoint("TOPLEFT", 2, -2)
    f.icon:SetPoint("BOTTOMRIGHT", -2, 2)
    f.iconMask = f:CreateMaskTexture()
    f.iconMask:SetAllPoints(f.icon)
    f.iconMask:SetTexture(MASK, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
    f.icon:AddMaskTexture(f.iconMask)
    -- Minimap style: just a colored ring with an empty middle, so the game's
    -- own node dot shows through when the node is up.
    f.hollow = f:CreateTexture(nil, "ARTWORK")
    f.hollow:SetAllPoints()
    f.hollow:SetTexture(RING)
    f:EnableMouse(true)
    f:SetScript("OnEnter", onEnter)
    f:SetScript("OnLeave", onLeave)
    f:SetScript("OnMouseUp", onMouseUp)
    return f
end

-- Pins in use: frame -> true. byNode: node -> { world pin, minimap pin }. miniByMap: mapID -> { minimap pin -> true }.
-- fading: pins drawn as recently harvested (they're rechecked until they aren't). nearHidden: minimap rings
-- hidden because you were standing at them.
local byNode, miniByMap, fading, nearHidden = {}, {}, {}, {}

local function acquire(mapID, node, size, alpha, ringOnly)
    local f = table.remove(pool) or newPin()
    local c = ns.NodeColor(node)
    f.mapID, f.node, f.isMinimap = mapID, node, ringOnly
    f.drawnRecent, f.stateAlpha = false, nil
    f:SetSize(size, size)
    f.baseAlpha = alpha or 1
    f:SetAlpha(f.baseAlpha)
    if ringOnly then
        f.hollow:SetVertexColor(c[1], c[2], c[3], 1)
        f.hollow:Show()
        f.ring:Hide()
        f.icon:Hide()
    else
        f.ring:SetColorTexture(c[1], c[2], c[3], 1)
        f.icon:SetTexture(ns.NodeIcon(node))
        f.icon:SetDesaturated(false)
        f.hollow:Hide()
        f.ring:Show()
        f.icon:Show()
    end
    f:Show()
    active[f] = true
    return f
end

local function release(f)
    active[f], fading[f], nearHidden[f] = nil, nil, nil
    if f.isMinimap and f.mapID and miniByMap[f.mapID] then miniByMap[f.mapID][f] = nil end
    f:Hide()
    f:ClearAllPoints()
    f.node, f.mapID = nil, nil
    table.insert(pool, f)
end

---------------------------------------------------------------------------
-- Which continent: minimap pins are only registered for the one you're on
---------------------------------------------------------------------------
-- HereBeDragons walks every minimap pin each update, so markers on other continents stay off it (they come back
-- when you get there). The world map keeps every marker, for browsing any zone.

local HBD = LibStub("HereBeDragons-2.0", true)
local instanceOf = {} -- mapID -> instance ID, or false when HereBeDragons can't tell (then the pin is kept)
local hereInstance    -- the player's instance when the pins were last built

local function mapInstance(mapID)
    local v = instanceOf[mapID]
    if v == nil then
        v = false
        if HBD and HBD.GetWorldCoordinatesFromZone then
            local ok, _, _, inst = pcall(HBD.GetWorldCoordinatesFromZone, HBD, 0.5, 0.5, mapID)
            if ok and inst then v = inst end
        end
        instanceOf[mapID] = v
    end
    return v
end

local function playerInstance()
    if HBD and HBD.GetPlayerWorldPosition then
        local ok, _, _, inst = pcall(HBD.GetPlayerWorldPosition, HBD)
        if ok then return inst end
    end
    return nil
end

local function wantMinimap(mapID)
    if hereInstance == nil then return true end
    local inst = mapInstance(mapID)
    return inst == false or inst == hereInstance
end

---------------------------------------------------------------------------
-- Live state: faded while respawning, hidden on the minimap when you're at it
---------------------------------------------------------------------------

local NEAR_YARDS = 12
local GRAY = 0.55
local GRAY_COLOR = { GRAY, GRAY, GRAY }

local function isRecent(node, s, now)
    return node.lastHarvest and (s.fadeMinutes or 0) > 0
        and now - node.lastHarvest < s.fadeMinutes * 60
end

local function applyState(f, s, now)
    local node = f.node
    if not node then return end
    local recent = isRecent(node, s, now) and true or false
    if recent ~= f.drawnRecent then -- colours only change when the node starts or stops being recent
        local c = recent and GRAY_COLOR or ns.NodeColor(node)
        if f.isMinimap then
            f.hollow:SetVertexColor(c[1], c[2], c[3], 1)
        else
            f.ring:SetColorTexture(c[1], c[2], c[3], 1)
            f.icon:SetDesaturated(recent)
        end
        f.drawnRecent = recent
    end
    fading[f] = recent or nil
    local alpha = f.baseAlpha * (recent and 0.4 or 1)
    local near = false
    if f.isMinimap and s.hideNear then
        local _, dist = HBDPins:GetVectorToIcon(f)
        if dist and dist < NEAR_YARDS then alpha, near = 0, true end
    end
    nearHidden[f] = near or nil
    if alpha ~= f.stateAlpha then
        f.stateAlpha = alpha
        if not f:IsMouseOver() then f:SetAlpha(alpha) end
        f:EnableMouse(alpha > 0)
    end
end

-- Every pin (after a rebuild or a setting change), or only one node's (it was just harvested).
function ns.UpdatePinStates(node)
    if not ns.db then return end
    local s, now = ns.S(), time()
    if node then
        local pins = byNode[node]
        if pins then
            if pins[1] then applyState(pins[1], s, now) end
            if pins[2] then applyState(pins[2], s, now) end
        end
        return
    end
    for f in pairs(active) do applyState(f, s, now) end
end

-- Twice a second, only what can change: pins still fading, and (hide-near) the minimap rings on your map plus any
-- ring hidden earlier. World map pins wait while the map is closed and catch up when it opens.
local mapWasShown
local seen = {}
function ns.TickPinStates()
    if not ns.db then return end
    local s, now = ns.S(), time()
    local mapShown = WorldMapFrame and WorldMapFrame:IsShown() and true or false
    wipe(seen)
    if mapShown and not mapWasShown then
        for f in pairs(active) do
            if not f.isMinimap then applyState(f, s, now); seen[f] = true end
        end
    end
    mapWasShown = mapShown
    for f in pairs(fading) do
        if not seen[f] and (f.isMinimap or mapShown) then applyState(f, s, now); seen[f] = true end
    end
    for f in pairs(nearHidden) do
        if not seen[f] then applyState(f, s, now); seen[f] = true end
    end
    if s.hideNear then
        local here = C_Map and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
        local set = here and miniByMap[here]
        if set then
            for f in pairs(set) do
                if not seen[f] then applyState(f, s, now) end
            end
        end
    end
end

---------------------------------------------------------------------------
-- Building the pins
---------------------------------------------------------------------------

local function addPins(mapID, node, s)
    if not (ns.TYPES[node.t] and ns.Visible(node)) then return nil end
    local pins = {}
    local wm = acquire(mapID, node, s.size)
    HBDPins:AddWorldMapIconMap(REF, wm, mapID, node.x, node.y)
    pins[1] = wm
    if s.minimap and wantMinimap(mapID) then
        local mm = acquire(mapID, node, math.max(12, s.size - 2), s.minimapAlpha, true)
        HBDPins:AddMinimapIconMap(REF, mm, mapID, node.x, node.y, false, false)
        miniByMap[mapID] = miniByMap[mapID] or {}
        miniByMap[mapID][mm] = true
        pins[2] = mm
    end
    byNode[node] = pins
    return pins
end

local function removePins(node)
    local pins = byNode[node]
    if not pins then return end
    byNode[node] = nil
    if pins[1] then HBDPins:RemoveWorldMapIcon(REF, pins[1]); release(pins[1]) end
    if pins[2] then HBDPins:RemoveMinimapIcon(REF, pins[2]); release(pins[2]) end
end

local function releaseAll()
    HBDPins:RemoveAllWorldMapIcons(REF)
    HBDPins:RemoveAllMinimapIcons(REF)
    for f in pairs(active) do
        f:Hide()
        f:ClearAllPoints()
        f.node, f.mapID = nil, nil
        table.insert(pool, f)
    end
    wipe(active); wipe(byNode); wipe(miniByMap); wipe(fading); wipe(nearHidden)
end

local dirty = {} -- node -> mapID: merged from guild sync since the last redraw

-- Redraws every pin: after a setting, profile, undo or bulk change.
function ns.Refresh()
    if not ns.db then return end
    releaseAll()
    wipe(dirty)
    hereInstance = playerInstance()
    local s = ns.S()
    for mapID, list in pairs(ns.db.nodes) do
        for _, node in ipairs(list) do addPins(mapID, node, s) end
    end
    ns.UpdatePinStates()
    if ns.MapFilterDirty then ns.MapFilterDirty() end
end

local function inList(mapID, node)
    for _, n in ipairs(ns.db.nodes[mapID] or {}) do
        if n == node then return true end
    end
    return false
end

-- Redraws one marker's pins: added, renamed or deleted (then it only loses them).
function ns.RefreshNode(mapID, node)
    if not ns.db then return end
    removePins(node)
    if inList(mapID, node) then
        local pins = addPins(mapID, node, ns.S())
        if pins then ns.UpdatePinStates(node) end
    end
    if ns.MapFilterDirty then ns.MapFilterDirty() end
end

-- Guild sync merged (or renamed) a marker: redrawn with the batch's summary (FlushPins), not one by one.
function ns.PinsChanged(mapID, node)
    dirty[node] = mapID
end

function ns.FlushPins()
    local n = 0
    for _ in pairs(dirty) do n = n + 1 end
    if n > 300 then return ns.Refresh() end -- a whole list arrived: one rebuild beats hundreds of single ones
    for node, mapID in pairs(dirty) do
        dirty[node] = nil
        ns.RefreshNode(mapID, node)
    end
end

-- Twice a second: fade/unfade respawning nodes and hide the ring you're standing at. Moving to another continent
-- (or into an instance) re-registers the minimap pins for where you are.
local ticker = CreateFrame("Frame")
ticker:RegisterEvent("PLAYER_LOGIN")
for _, e in ipairs({ "PLAYER_ENTERING_WORLD", "ZONE_CHANGED_NEW_AREA" }) do
    if not (C_EventUtils and C_EventUtils.IsEventValid) or C_EventUtils.IsEventValid(e) then
        pcall(ticker.RegisterEvent, ticker, e)
    end
end
ticker:SetScript("OnEvent", function(_, event)
    if event == "PLAYER_LOGIN" then
        C_Timer.NewTicker(0.5, ns.TickPinStates)
    elseif ns.db and ns.loggedIn and ns.S().minimap and playerInstance() ~= hereInstance then
        ns.Refresh()
    end
end)
