local _, KM = ...
local UI = KM.UI

-- Docked side panels (2.20.0): King Maker's panels beside the game's windows (Favorites at the auction house, My
-- characters at the mailbox, the profession window's panel) all place themselves through this, so they all behave
-- the same way:
--   docked     beside the window (its right or left edge), stepping past whatever already hangs there: the window's
--              own side tabs, and other addons' panels docked to the same edge. When the chosen side has no room
--              left on the screen, it tries the other side.
--   drag       drag the panel by its background or title to put it anywhere; it stays there (detached) on every
--              visit until you dock it again
--   dock       the Dock button (shown while detached) or a double-click on the panel puts it back beside the window
--   Settings > General > "Dock the side panels again" docks all of them.
-- Our own frames only: nothing here moves, anchors to or changes a Blizzard window or another addon's frame.
--
--   local d = UI.Dock(panel, {
--     key = "mail",                      -- saved as KingMakerDB.ui.docks[key] = { x, y } while detached
--     target = function() return MailFrame end,   -- the window to dock beside (nil: fallback)
--     side = function() return "right" end,       -- the side to try first (default "right")
--     gap = 4,                            -- space between the window (or what hangs off it) and the panel
--     fallback = function(panel) ... end, -- placement when there is no window
--     button = { x = -30, y = -5 },       -- where the Dock button sits, from the panel's top right
--     onPlace = function(d) ... end,      -- after every placement
--   })
--   d:Place()       place it now (and again a moment later, once the window's tabs and other panels are up)
--   d:IsFree()      true while detached
--   d:Redock()      forget the detached spot and dock it
--   d.side, d.clear the side it docked on and how far it stepped past things (for the tests)

local docks = {}
KM.docks = docks

local function store()
    local db = KM.db
    if not (db and db.ui) then return nil end
    db.ui.docks = db.ui.docks or {}
    return db.ui.docks
end

local function scale(r) return (r.GetEffectiveScale and r:GetEffectiveScale()) or 1 end

-- r's rectangle in screen pixels, or nil when it can't be read (no position yet, or forbidden).
local function rect(r)
    local l, rt, t, b = r:GetLeft(), r:GetRight(), r:GetTop(), r:GetBottom()
    if not (l and rt and t and b) then return nil end
    local s = scale(r)
    return l * s, rt * s, t * s, b * s
end

local function anchoredTo(r, f)
    for i = 1, (r.GetNumPoints and r:GetNumPoints()) or 0 do
        local _, rel = r:GetPoint(i)
        if rel == f then return true end
    end
    return false
end

-- How far the panel has to step out from target's edge (in screen pixels) to clear what's already there:
--   hanging off the edge   the window's own pieces that start inside it and stick out up to 120 px (side tabs, a help
--                          button)
--   beside the edge        frames that start at the edge (or past whatever was cleared so far): small ones (tabs
--                          parented to UIParent) and other addons' panels (any width, if they take the mouse), one
--                          after another
-- Only frames that overlap the panel's height count. Anything that can't be read is skipped, never an error.
local function clearance(target, side, panel, height)
    local tl, tr, tt = rect(target)
    if not tl then return 0 end
    local dir = side == "left" and -1 or 1
    local edge = dir == 1 and tr or -tl
    local top = tt
    local bottom = top - (height or (panel.GetHeight and panel:GetHeight()) or 0) * scale(panel)
    local screen = (UIParent and UIParent.GetWidth and UIParent:GetWidth() or 4000) * (UIParent and scale(UIParent) or 1)
    local hang, beside = {}, {}
    local function look(r, ownPiece)
        if r == panel or r == target then return end
        if r.IsForbidden and r:IsForbidden() then return end
        if not (r.IsShown and r:IsShown()) then return end
        if r.GetEffectiveAlpha and (r:GetEffectiveAlpha() or 1) < 0.05 then return end
        local l, rt, t, b = rect(r)
        if not l or b > top or t < bottom then return end
        local w = rt - l
        if w <= 0 or w > screen * 0.6 then return end
        if anchoredTo(r, panel) then return end
        local near, far = dir == 1 and l or -rt, dir == 1 and rt or -l
        if near < edge - 20 then
            if ownPiece and far > edge and far - edge <= 120 then hang[#hang + 1] = far end
        elseif w <= 120 or (r.IsMouseEnabled and r:IsMouseEnabled()) then
            beside[#beside + 1] = { near, far }
        end
    end
    local function try(r, ownPiece, deep)
        pcall(function()
            look(r, ownPiece)
            if deep and r.GetChildren and r:IsShown() then
                for _, c in ipairs({ r:GetChildren() }) do pcall(look, c, ownPiece) end
            end
        end)
    end
    if target.GetChildren then
        for _, c in ipairs({ target:GetChildren() }) do try(c, true, true) end
    end
    if UIParent and UIParent.GetChildren then
        for _, c in ipairs({ UIParent:GetChildren() }) do try(c, false, false) end
    end
    local cur = edge
    for _, far in ipairs(hang) do if far > cur then cur = far end end
    for _ = 1, 8 do -- step past one panel after another
        local moved = false
        for _, b in ipairs(beside) do
            if b[1] <= cur + 40 and b[2] > cur then cur, moved = b[2], true end
        end
        if not moved then break end
    end
    return cur - edge, screen
end
KM.DockClearance = function(target, side, panel, height)
    local ok, c = pcall(clearance, target, side, panel, height)
    return ok and c or 0
end

local Dock = {}
Dock.__index = Dock

function Dock:IsFree()
    local s = store()
    local p = s and s[self.key]
    return type(p) == "table" and type(p.x) == "number" and type(p.y) == "number"
end

local function dockBeside(d, target)
    local panel = d.panel
    local ps = scale(panel)
    local want = (d.opts.side and d.opts.side()) == "left" and "left" or "right"
    local function fits(side)
        local ok, c, screen = pcall(clearance, target, side, panel)
        c = ok and c or 0
        local tl, tr = rect(target)
        if not tl then return true, c end
        local w = ((panel.GetWidth and panel:GetWidth()) or 0) * ps
        local room
        if side == "left" then room = tl - c - d.gap * ps - w else room = (screen or math.huge) - (tr + c + d.gap * ps + w) end
        return room >= 0, c
    end
    local side = want
    local ok, c = fits(want)
    if not ok then
        local other = want == "left" and "right" or "left"
        local ok2, c2 = fits(other)
        if ok2 then side, c = other, c2 end
    end
    local off = d.gap + math.floor(c / ps + 0.5)
    d.side, d.clear = side, math.floor(c / ps + 0.5)
    if side == "left" then
        panel:SetPoint("TOPRIGHT", target, "TOPLEFT", -off, 0)
    else
        panel:SetPoint("TOPLEFT", target, "TOPRIGHT", off, 0)
    end
end

function Dock:Place(again)
    local panel = self.panel
    panel:ClearAllPoints()
    local s = store()
    local p = s and s[self.key]
    if self:IsFree() then
        panel:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", p.x, p.y)
        self.side, self.clear = nil, nil
    else
        local target = self.opts.target and self.opts.target()
        if target then
            dockBeside(self, target)
        elseif self.opts.fallback then
            self.opts.fallback(panel)
        else
            panel:SetPoint("CENTER", UIParent, "CENTER", 0, 0)
        end
    end
    if self.button then self.button:SetShown(self:IsFree()) end
    if self.opts.onPlace then pcall(self.opts.onPlace, self) end
    -- the window's side tabs and other addons' panels can appear a moment after the window does
    if not again and not self:IsFree() and C_Timer and C_Timer.After then
        C_Timer.After(0.2, function() if panel:IsShown() and not self.moving then self:Place(true) end end)
    end
end

function Dock:Redock()
    local s = store()
    if s then s[self.key] = nil end
    self:Place()
end

-- Where the panel is now, saved as its detached spot (its top left, from the bottom left of the screen).
function Dock:Save()
    local panel = self.panel
    local x, y = panel:GetLeft(), panel:GetTop()
    local s = store()
    if not (s and x and y) then return end
    s[self.key] = { x = math.floor(x + 0.5), y = math.floor(y + 0.5) }
end

function UI.Dock(panel, opts)
    opts = opts or {}
    local d = setmetatable({ panel = panel, opts = opts, key = opts.key or (panel.GetName and panel:GetName()) or tostring(panel),
        gap = opts.gap or 4 }, Dock)
    docks[d.key] = d
    panel:SetMovable(true)
    panel:SetClampedToScreen(true)
    panel:EnableMouse(true)
    panel:RegisterForDrag("LeftButton")
    panel:SetScript("OnDragStart", function(self)
        d.moving, d.dragged = true, true
        self:StartMoving()
    end)
    panel:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        if self.SetUserPlaced then pcall(self.SetUserPlaced, self, false) end -- ours to save, not the game's layout file
        d.moving = false
        d:Save()
        d:Place()
    end)
    -- a double-click puts it back beside the window
    panel:SetScript("OnMouseUp", function(_, btn)
        if btn and btn ~= "LeftButton" then return end
        if d.dragged then d.dragged, d.lastUp = false, nil; return end
        local now = GetTime and GetTime() or 0
        if d.lastUp and now - d.lastUp < 0.4 then
            d.lastUp = nil
            if d:IsFree() then UI.Click(); d:Redock() end
            return
        end
        d.lastUp = now
    end)
    local b = opts.button or {}
    d.button = UI.Button(panel, "Dock", b.w or 40, b.h or 20, function() UI.Click(); d:Redock() end)
    d.button:SetPoint("TOPRIGHT", b.x or -30, b.y or -5)
    UI.Tip(d.button, "Put the panel back beside the window. (Double-clicking the panel does it too.)")
    d.button:Hide()
    return d
end

-- Settings > General: every panel back beside its window.
function KM.RedockAll()
    local s = store()
    if s then for k in pairs(s) do s[k] = nil end end
    for _, d in pairs(docks) do
        if d.panel:IsShown() then pcall(d.Place, d) elseif d.button then d.button:Hide() end
    end
end

-- The line every docked panel's tooltips end with.
UI.DOCK_HINT = "Drag the panel to move it anywhere; Dock (or a double-click) puts it back."
