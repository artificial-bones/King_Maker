local _, KM = ...
local ns = KM.Module("Market")

-- Things Market King learns while you play:
--   * what vendors charge for reagents (when you open a vendor), and
--   * recipes from your own trade skill windows, which covers anything new in
--     Forever that the built-in recipe list doesn't know, and
--   * which recipes this character knows, so pattern recipes count as yours.

-- Recipe spells that make an item, by profession and item, for windows that
-- only give the item (Classic's trade skill and craft lists).
local byItem
local function spellsMaking(profID, itemID)
    if not byItem then
        byItem = {}
        for spell, r in pairs(ns.RECIPES) do
            local key = r[2] .. ":" .. r[1]
            byItem[key] = byItem[key] or {}
            table.insert(byItem[key], spell)
        end
    end
    return byItem[profID .. ":" .. itemID]
end

-- Marks a recipe known on this character; returns true if that's news.
local function markKnown(spell)
    local known = ns.Char().known
    if known[spell] then return false end
    known[spell] = true
    ns.Changed()
    return ns.PATTERNS[spell] ~= nil
end

-- Classic's trade skill window (GetTradeSkillInfo) and Enchanting's craft
-- window (GetCraftInfo) list only what you know. Recipes under collapsed
-- headers or hidden by a filter are missed until they're shown; we only ever
-- add, so nothing is lost.
local function learnClassicList(profName, count, info, recipeLink, itemLink)
    local prof = profName and ns.PROF_BY_NAME[profName]
    if not prof or not count or not info then return 0 end
    local news = 0
    for i = 1, count do
        local _, kind = info(i)
        if kind and kind ~= "header" and kind ~= "subheader" then
            local link = recipeLink and recipeLink(i)
            local spell = link and tonumber(link:match("enchant:(%d+)"))
            if spell then
                if markKnown(spell) then news = news + 1 end
            else
                link = itemLink and itemLink(i)
                local item = link and tonumber(link:match("item:(%d+)"))
                for _, s in ipairs(item and spellsMaking(prof.id, item) or {}) do
                    if markKnown(s) then news = news + 1 end
                end
            end
        end
    end
    return news
end

local function learnKnown()
    local news = 0
    if GetNumTradeSkills and GetTradeSkillLine then
        local ok, name = pcall(GetTradeSkillLine)
        local ok2, n = pcall(GetNumTradeSkills)
        if ok and ok2 and n and n > 0 then
            news = news + learnClassicList(name, n, GetTradeSkillInfo, GetTradeSkillRecipeLink, GetTradeSkillItemLink)
        end
    end
    if GetNumCrafts and GetCraftDisplaySkillLine then
        local ok, name = pcall(GetCraftDisplaySkillLine)
        local ok2, n = pcall(GetNumCrafts)
        if ok and ok2 and n and n > 0 then
            news = news + learnClassicList(name, n, GetCraftInfo, GetCraftRecipeLink, GetCraftItemLink)
        end
    end
    return news
end

local function recordMerchant()
    local n = GetMerchantNumItems and GetMerchantNumItems() or 0
    for i = 1, n do
        local id = GetMerchantItemID and GetMerchantItemID(i)
        local price, quantity, available, extended
        if C_MerchantFrame and C_MerchantFrame.GetItemInfo then
            local ok, info = pcall(C_MerchantFrame.GetItemInfo, i)
            if ok and info then price, quantity, available, extended = info.price, info.stackCount, info.numAvailable, info.hasExtendedCost end
        elseif GetMerchantItemInfo then
            local _, _, p, q, a, _, _, e = GetMerchantItemInfo(i)
            price, quantity, available, extended = p, q, a, e
        end
        -- Only items the vendor always has, for plain gold.
        if id and price and price > 0 and available == -1 and not extended then
            local each = price / math.max(quantity or 1, 1)
            if ns.db.vendor[id] ~= each then ns.db.vendor[id] = each; ns.Changed() end
        end
    end
end

-- What the window shows for a recipe: { item, prof, 0, reagents, made } or nil.
local function fromWindow(recipeID, profID)
    local ok, s = pcall(C_TradeSkillUI.GetRecipeSchematic, recipeID, false)
    if not (ok and s and s.outputItemID) then return nil end
    local reagents = {}
    for _, slot in ipairs(s.reagentSlotSchematics or {}) do
        local r = slot.reagents and slot.reagents[1]
        if r and r.itemID then
            table.insert(reagents, r.itemID)
            table.insert(reagents, slot.quantityRequired or 1)
        end
    end
    if #reagents == 0 then return nil end
    local lo = s.quantityMin or 1
    local hi = math.max(s.quantityMax or lo, lo)
    return { s.outputItemID, profID, 0, reagents, (lo + hi) / 2 }
end

local readThisSession = {} -- profession id -> true: a window's recipes are read once per session

local function learnTradeSkill()
    if not (C_TradeSkillUI and C_TradeSkillUI.GetAllRecipeIDs and C_TradeSkillUI.GetRecipeSchematic) then return end
    local profName
    if C_TradeSkillUI.GetBaseProfessionInfo then
        local ok, info = pcall(C_TradeSkillUI.GetBaseProfessionInfo)
        profName = ok and info and info.professionName
    end
    local prof = profName and ns.PROF_BY_NAME[profName]
    if not prof then return end
    local ok, ids = pcall(C_TradeSkillUI.GetAllRecipeIDs)
    if not ok or not ids then return end
    local added, changed, news = 0, 0, 0
    local learned = ns.db.learned
    local function learn(id, w)
        if learned[id] ~= w then learned[id] = w; ns.RecipesChanged() end
    end
    local readAll = not readThisSession[prof.id]
    readThisSession[prof.id] = true
    for _, recipeID in ipairs(ids) do
        if C_TradeSkillUI.GetRecipeInfo then
            local ok3, info = pcall(C_TradeSkillUI.GetRecipeInfo, recipeID)
            if ok3 and info and info.learned and markKnown(recipeID) then news = news + 1 end
        end
        -- new recipes always; the ones we have, once a session, in case Forever changed them since our data was made
        local built = ns.RECIPES[recipeID]
        if readAll or not (built or ns.db.learned[recipeID]) then
            local w = fromWindow(recipeID, prof.id)
            if w then
                if not built then
                    if not learned[recipeID] then added = added + 1 end
                    learn(recipeID, w)
                elseif ns.SameRecipe(built, w) then
                    learn(recipeID, nil) -- the built-in data is right
                else
                    if not learned[recipeID] then changed = changed + 1 end
                    learn(recipeID, w)
                end
            end
        end
    end
    if added > 0 then
        KM.Print(ns, "Learned " .. added .. " new " .. prof.name .. " recipe(s) from your trade skill window.")
    end
    if changed > 0 then
        KM.Print(ns, changed .. " " .. prof.name .. " recipe(s) differ from King Maker's data: using what your window shows.")
    end
    return news
end

local function onTradeSkill()
    local ok, news = pcall(learnTradeSkill)
    local ok2, news2 = pcall(learnKnown)
    news = (ok and news or 0) + (ok2 and news2 or 0)
    if news > 0 then KM.Print(ns, "Noted " .. news .. " pattern recipe(s) this character knows.") end
    ns.Refresh()
end

-- The trade skill window fires its updates many times a second while you craft, and reading it walks every recipe:
-- the first update is read straight away, the rest at most every TRADE_WAIT seconds (2.20.0).
local TRADE_WAIT = 0.5
local tradeAt, tradePending = nil, false
local function tradeSkillSoon()
    if tradePending then return end
    local now = GetTime()
    if not tradeAt or now - tradeAt >= TRADE_WAIT or now < tradeAt then
        tradeAt = now
        return onTradeSkill()
    end
    tradePending = true
    C_Timer.After(TRADE_WAIT - (now - tradeAt), function()
        tradePending = false
        tradeAt = GetTime()
        onTradeSkill()
    end)
end

-- (Item details trickling in, GET_ITEM_INFO_RECEIVED, are handled by the King Maker window: it redraws the open page.)
local f = CreateFrame("Frame")
KM.Register(f, "MERCHANT_SHOW", "TRADE_SKILL_LIST_UPDATE", "TRADE_SKILL_SHOW", "TRADE_SKILL_UPDATE", "CRAFT_SHOW", "CRAFT_UPDATE",
    "NEW_RECIPE_LEARNED", "PLAYER_LOGIN", "SKILL_LINES_CHANGED", "PLAYER_LEVEL_UP")
f:SetScript("OnEvent", function(_, event, ...)
    if not ns.db then return end
    if event == "MERCHANT_SHOW" then
        pcall(recordMerchant)
    elseif event == "TRADE_SKILL_LIST_UPDATE" or event == "TRADE_SKILL_SHOW" or event == "TRADE_SKILL_UPDATE"
        or event == "CRAFT_SHOW" or event == "CRAFT_UPDATE" then
        tradeSkillSoon()
    elseif event == "NEW_RECIPE_LEARNED" then
        -- (spellID) when the client gives it; otherwise the next window opening catches it
        local spell = ...
        if type(spell) == "number" then markKnown(spell); ns.Refresh() end
    elseif event == "SKILL_LINES_CHANGED" or event == "PLAYER_LEVEL_UP" then
        pcall(ns.ReadSkills)
    elseif event == "PLAYER_LOGIN" then
        pcall(ns.ReadSkills)
        if ScannerKing and ScannerKing.RegisterCallback then
            ScannerKing.RegisterCallback("Market_King", function(e, ...)
                if e == "PRICES_UPDATED" then ns.Refresh() end
            end)
        end
        -- The Scanner's one Scan prices what's ticked here (db.profs) in every quick scan; we tell it what to scan.
        if ScannerKing and ScannerKing.RegisterScanProvider then
            local options = {}
            for _, p in ipairs(ns.PROFESSIONS) do table.insert(options, { key = p.id, label = p.name }) end
            ScannerKing.RegisterScanProvider("Market_King", {
                options = options,
                items = ns.ItemsToScan,
                selected = function() return ns.db.profs end,
                finished = function() ns.Refresh() end,
            })
        end
    end
end)
