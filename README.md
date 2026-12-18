# King Maker

One addon for **World of Warcraft: Forever** that does the lot: auction house prices and price history, crafting
profits (with a profit panel beside the profession window), your sales ledger, profit and loss on every trade, everything you own
and your net worth, which mobs
are worth farming, one tracker and ledger for every farming session, gathering spots, crafting cooldowns on every
character, your favorites beside the auction house and rested XP. All of it in one window, one minimap button and
one set of auction house prices.

**[Download the latest release](https://github.com/artificial-bones/King_Maker/releases/latest)** (`King_Maker.zip`),
or install **King Maker** from CurseForge.

## New in 2.15

- **Zones in the Farming Ledger.** A new tab adds up every session in each zone, dungeon and raid, so you can see
  where you farm best: gold per hour, your best run, mobs per hour, time and when you were last there. Click one for
  its sessions, its top items and gold per hour of each run.
- Farming sessions now know which **dungeon** you were in, even where the game gives it no map (Stratholme showed as
  "Unknown zone", some dungeons as the whole continent). Older sessions are placed by the mobs they looted.

## New in 2.14

- **Shopping is gone.** Buying tools will live in their own addons. What stays is the quick part: your **favorites
  beside the auction house**. One button adds the item you're looking at, **x** removes one, a click searches it,
  and **Graph** opens its price history. They're the same stars as Price History.
- Your old shopping lists aren't deleted (they stay in your saved data), but King Maker no longer shows them.

## New in 2.8

- **Profit & Loss.** A new page, first in the Gold group: what every trade actually made. Every purchase, loot and
  vendor buy becomes a lot; every sale is matched to what it cost (oldest first, or newest first if you prefer), and
  the cost follows your stock through crafting, disenchanting, mail to your alts, quest rewards and trades. `/pnl`.
- **Home is an overview of your gold**: net worth, this week's results and charts, what needs your attention, where
  your gold came from, the best things to do right now and every character at a glance.
- **Farm Tracker and Farming Ledger.** One floating tracker for mob farming and all gathering (mining, herbs,
  skinning, fishing, pickpocketing, chests, clams and lockboxes), with Start, Pause, Stop and Split. Every session is
  saved: the **Farming Ledger** page shows what each one made, gold per hour, a gold-over-time graph and where the
  money came from. `/farm` or a key binding opens it. It replaces the old farm tracker and farming ledger boxes.
- **Crafting Cooldowns.** Transmutes, Mooncloth and the Salt Shaker on every character: what's ready, what to make,
  profit per craft and per week, and a red count by the page when one is ready on the character you're on. `/cdk`.
- **Shopping, redone.** Deals first (green, biggest saving first), short prices that fit, cost to buy what you still
  want, the 7-day trend, a detail pane with a price chart, and an auction house panel that looks items up, shows how
  many are under your max and steps through the deals (every buy is still your click).
- **Zoom the window**: drag the dots in its bottom-right corner (`/km size 120`, `/km size reset`).
- **Version check**: when a guildmate has a newer King Maker, you get one line in chat. `/km version`.

## New in 2.0: one addon, one window

King Maker used to be eleven separate addons (Scanner King, Econ King, Market King, ...). In 2.0 they're one addon
with one window: a sidebar of pages, a Home page with your numbers at a glance, one Settings page, and one crown on
the minimap. Every feature is still there, and every old slash command still works.

**One folder, one line in your AddOns list.** Since 2.19.0 King Maker is just the `King_Maker` folder. Versions 2.0 to
2.18 also came with small folders under the old names (`Scanner_King`, `Econ_King`, ...) that carried 1.x data in;
your data moved the first time you logged in with one of them, so they're gone now (delete any that are left over).
Still on 1.x? Install 2.18.0 first and log in once, so your old settings and history come along.

## Install

1. Download `King_Maker.zip` from the [latest release](https://github.com/artificial-bones/King_Maker/releases/latest)
   (or let the CurseForge app install it).
2. Unzip it and copy the `King_Maker` folder into your AddOns folder (say yes to replace). On the Forever client it
   is `World of Warcraft\_forever_\Interface\AddOns\` (if your client folder is named differently, use the one that
   holds your Forever client).
3. Restart the game. A `/reload` isn't enough the first time: the game only finds new addons at startup.
4. Click the **crown** on the minimap.

Your settings and data live in `WTF`, not in the addon folders, so updating never loses them.

### The minimap crown

- **Left-click**: a drawer with **King Maker** on top, then every other addon's minimap button (Questie, DBM,
  Details, anything that uses LibDBIcon, and other buttons around the minimap's edge). Each one works exactly as
  before: clicks, right-clicks, tooltips and menus.
- **Right-click**: quick actions: Deep Scan, Material Scan, Market Scan, the Farm Tracker, any page. A small number
  on the crown means a page has something ready (a crafting cooldown, for one).
- **Drag** it anywhere around the minimap. `/km button` hides it.

### For the best experience, also install Questie and QuestieDB

[Questie](https://github.com/Questie/Questie) and its database,
[QuestieDB](https://github.com/Questie/QuestieDB/releases), aren't part of King Maker but make it much better:

- **Mob Farming** gets every mob in the game from QuestieDB (levels, zones, spawn points, drops) instead of only the
  mobs you've seen yourself.


## The pages

| Group | Page | Slash | What it does |
|---|---|---|---|
| | Home | `/km` | Everything at a glance: net worth, P&L, gold per hour and cooldowns up top, a 30-day chart, what needs your attention, where your gold came from, your top items and the numbers for the last 30 days (net worth change, realized profit, return on cost, sell-through, gold per hour) |
| Auction House | Prices | `/sk` | Scans and today's prices |
| Auction House | Price History | `/ek` | Every item's price and supply over time |
| Auction House | Sales Ledger | `/mlk` | What you sold and bought, profit, buyers, what isn't selling |
| Crafting | Crafting Profits | `/mk` | The most profitable crafts for your professions |
| Crafting | Cooldowns | `/cdk` | Transmutes, Mooncloth, salt and Dedicated Study on every character, and what they're worth |
| Gold | Profit & Loss | `/pnl` | Every sale matched to what you paid; what you hold, at cost and at today's price |
| Gold | Inventory | `/ik` | Everything on every character, and your net worth |
| Farming | Farming Ledger | `/farm` | Every farming session: what it made, gold per hour, graphs |
| Farming | Mob Farming | `/fk` | Which mobs are worth farming |
| Farming | Gathering | `/gt` | Mining, herb, fishing and treasure spots on your maps |
| Characters | Rested XP | `/rk` | Rested XP on all your characters |
| Guild | Blacklist | `/bl` | Players your guild won't group with, shared with every guildmate running King Maker: warnings when they join or invite you, BLACKLISTED in chat |
| | Settings | `/km settings` | Everything, module by module |

### Prices (was Scanner King)

The price engine every other page reads from.

- **Three scans**, from buttons on the auction house title bar (or the crown's quick actions):
  - **Material Scan** prices every Trade Goods item plus anything the other pages ask for.
  - **Market Scan** prices your chosen professions: everything they make and use.
  - **Deep Scan** prices every item on the auction house. Its **market price** comes from the cheapest 15 to 30% of
    listings, so one silly listing doesn't decide it, and it keeps the lowest buyout and how many are listed.
- **A King Maker section in every item tooltip**, all about gold: auction house, vendor or disenchant (which pays
  most, and by how much), market price and when it was scanned, what a sale pays you after the 5% cut, the 30-day
  average and trend, what a vendor pays, what it disenchants into (each dust, essence and shard with its chance and
  value), what the materials to craft it cost and whether crafting one to sell pays, which of your characters can
  craft it, what a recipe teaches and who can learn it, and how many you own. Each part can be switched off, or held
  back until you press Shift.
- **The price list**, grouped like the auction house, with search and sortable columns.
- **The neutral auction house** (Gadgetzan, Booty Bay, Everlook), for those who use it: scans there keep their own
  prices, and the Prices page compares them with your faction's (what's cheaper there to bring home, what pays more
  there even after its 15% cut), with a Neutral AH line in tooltips. Your values never use them, and none of it shows
  until you scan a neutral auction house.
- **Guild sharing**: Trade Goods prices go to guildmates running King Maker after every scan, and when you log in
  whoever online holds the newest scan catches you up, even if it was scanned by someone who has since logged off.

[Full guide](AddOns/King_Maker/Modules/Scanner#readme)

### Price History (was Econ King)

The long-term memory of the auction house: every scan is kept, so you can see how any item's price and supply move.

- **Every item, every category**: market price, today against its 30-day average, the 7-day trend, units listed and
  supply against normal.
- **Item pages** with averages, lows and highs, volatility, units leaving per day, and **price and supply graphs**
  over 7 days, 30 days, 90 days, a year or everything, and how price follows supply.
- **Deals** (at least 20% under the 30-day average), **favorites**, and **Ask guild** to fill gaps between your scans.
- **Favorites at the auction house** (new in 2.14): a small panel beside it lists your favorites with their lowest
  price and trend. Click one to search it in the auction house, **Graph** for its price history, **x** to remove it.
  The button on top adds the item the auction house is showing, or takes it off. `/ek panel`.

[Full guide](AddOns/King_Maker/Modules/Econ#readme)

### Sales Ledger (was Mail King)

Your auction house mail as a ledger: what you actually made, where it came from, who's buying, what isn't selling.

- **Every sale, purchase, expired and cancelled auction**, recorded once and dated when it happened.
- **Summary**: profit, income, the auction house cut, spent and deposits lost, with a profit-per-day chart.
- **Strategies** (Herbalism, Mining, Cloth, Mob drops...) so you see which farms pay off.
- **Items**, **Not selling** (and why it might be stuck), **Buyers** and **Sellers**, and **Export** to a spreadsheet.
- **My characters** beside the mailbox: click an alt to put its name in Send Mail. It steps aside when you open a
  letter, and folds down to its title bar with the **-** in its corner.
- **Neutral auction houses**: their sales, purchases and expired auctions are recognised, and once you have any an
  All houses / Faction AH / Neutral AH button splits the ledger by house.

[Full guide](AddOns/King_Maker/Modules/Mail#readme)

### Crafting Profits (was Market King)

For every item your professions make: sell the raw materials, craft and sell, or craft and disenchant?

- **Every WoW: Forever recipe** (over 2,200, Forever's new ones included) for nine professions, ranked most profitable
  first, after the 5% auction cut.
- **Two ways to count materials**: *Buy mats* treats them as a cost (finds flips), *Use my mats* treats them as
  already yours (is crafting worth more than selling them raw?).
- **Profession tabs** across the top, a **search** that finds any part of an item's name, and every recipe shown
  with the ones you don't have greyed out (or **Hide unlearned**).
- **Disenchanting**, or **DE only** to hunt disenchant profits.
- A **red line** where crafting stops paying, and a hover breakdown of every material and price.

[Full guide](AddOns/King_Maker/Modules/Market#readme)

### Profession window panel

Open a profession and King Maker docks a profit panel beside it.

King Maker's side panels (this one, Favorites at the auction house, My characters at the mailbox) can each be dragged
anywhere and stay there, folded down to their title bar, and put back with **Dock** or a double-click. Docked, they
step past other addons' panels instead of covering them.

- **This recipe**: the profit per craft and its margin up front, what the mats cost and the item sells for, how fast
  it sells, how many to make, and, with Profit & Loss on, your profit at what you actually paid for the mats.
- **All crafts**: every recipe you know in that profession, ranked by what it can make you right now (profit per
  craft times how many the auction house will take), with how many your bags can make.

[Full guide](AddOns/King_Maker/Modules/Profession#readme)

### Profit & Loss (new in 2.7)

What every trade actually made. Every auction house purchase, everything you loot, what you buy from vendors, what you
craft, disenchant, get from quests or trade for becomes a lot; every sale uses lots up (oldest first, or newest first
if you'd rather) and its profit is what it brought after the 5% cut minus what those units cost you.

- **Crafting and disenchanting carry the cost** (2.8): a bandage costs what its linen cost you, disenchanted dust its
  share of the item. Mail to your own characters is "in transit", never a gap; mail to anyone else is gone at once.
- **Overview**: realized profit, what you'd make selling what you hold now, stock at cost, what's underwater, and
  beside them (never in them) stock used or gone and sales no purchase covered. Realized per day, where it came from
  (auction buys, farming, crafting, opening stock, vendors and trades) and every item.
- **Trades**: each sale and the lots it used, each purchase and what used it (closed, part, open), what left unsold.
  Search by name.
- **Holdings**: what you hold at cost and at today's price, the underwater ones marked with the price that breaks
  even, and what you listed on the auction house at.
- **Farmed items count as free**, or at their value when looted. Day one reads your whole Sales Ledger, so your past
  flips are matched straight away. A P&L column on the Sales Ledger, your cost in item tooltips and in
  Inventory's Items tab.

`/pnl`. [Full guide](AddOns/King_Maker/Modules/Profit#readme)

### Inventory (was Inventory King)

Everything on every character (bags, bank, warband bank, mailbox, your auctions still up), what it's worth, and your
net worth.

- **Overview**: net worth, gold on characters and in mailboxes, item value, 30 days of net worth, every character
  ranked.
- **Items**: auction house categories, filter by character and place, search, sort any column, **Export**; with
  Profit & Loss, what each item cost you and what selling it now would make.
- **Item tooltips** show how many you own and where (and how many of your auctions are on a neutral auction house).

Log in on each character and open each bank once. [Full guide](AddOns/King_Maker/Modules/Inventory#readme)

### Mob Farming (was Farm King)

Ranks mobs by the average gold a kill is worth: coin plus each drop's chance times what it sells for.

- **Drop rates from real kills**: every loot window you open is recorded.
- **Best farms**, favorites, recent kills, this zone and every zone; **mob pages** with every drop's chance and value.
- **Track on map** (with QuestieDB). Kills and drops also go to the **Farm Tracker** (below).

[Full guide](AddOns/King_Maker/Modules/Farm#readme)

### Gathering (was Gather King)

Marks mining, herb, fishing and treasure spots on your world map and minimap, and tracks what your gathering is worth.

- **Auto-tags nodes when you harvest them**, or mark one by hand: `/gt mine thorium`.
- **Markers** with size, opacity and per-type show/hide; filters like `/gt only thorium, mithril`.
- **A filter button on the world map**: one click opens a small panel with a tick for every node type and name
  (Copper, Thorium, Peacebloom...) and how many are on that map. Untick what you don't want; each profile keeps its own.
- **Loot stats per node**, **profiles**, **guild sync** and share codes. What you gather goes to the **Farm
  Tracker** (below).
- Works with **Leatrix Maps**.

[Full guide](AddOns/King_Maker/Modules/Gather#readme)

### Farm Tracker and Farming Ledger (new in 2.6)

One tracker for everything you farm, and a ledger of every session.

- **The Farm Tracker**: a small floating box with All, Mobs and Gathering tabs. Mob loot and coin, mining,
  herbs, skinning, fishing, pickpocketing, chests and opened clams or lockboxes, valued at the auction house after
  its cut (or a vendor, when that pays more). Start, Pause, Stop & save and Split; it pauses itself when you're idle
  and can start itself when you begin farming. Its lists grow with what you loot; drag its corner dots for more rows
  or wider names. Ctrl + mouse wheel zooms it.
- **The Farming Ledger page**: every session with its gold per hour on a chart; click one for a gold-over-time graph,
  where the money came from, and its items, mobs, gathering and money (repairs, vendor, quest gold) tables.
- `/farm` opens or closes the tracker; Key Bindings > AddOns > King Maker has keys for it. `/fk mini` and
  `/gt ledger` still work.

[Full guide](AddOns/King_Maker/Modules/Tracker#readme)

### Cooldowns (new in 2.6)

Every profession cooldown on every character: the transmutes (one shared timer, Forever's Legionite included),
Mooncloth, the Salt Shaker and the Dedicated Study legacy talent (valued at 3 of an average
Elemental Essence: it gives 2 to 4 of one, at random), plus any other long cooldown your profession window shows.

- **What's ready**, with a red count by the page when one is ready on the character you're on (gold when only alts
  have one), a chat line and a sound when one comes ready, and a login line for your alts.
- **What it's worth**: the materials and product at today's prices, profit per craft and per week, the best
  transmute right now, and what you own of the materials on every character.
- `/cdk` opens it.

[Full guide](AddOns/King_Maker/Modules/Cooldowns#readme)

### Rested XP (was Rested King)

How much rested XP every character has built up, when each one is full, and where they're resting.

[Full guide](AddOns/King_Maker/Modules/Rested#readme)

### Guild Blacklist (new in 2.10)

Scammers, ninja looters and the toxic ones, on one list your whole guild shares. Anyone in the guild running King
Maker can add, edit or remove an entry: right-click a name in chat, a portrait or a party frame and pick **Add to
Blacklist**, Alt-click a group finder listing, or press **Add** on the page. A reason and a short note say why.

- **Warned in time**: a red warning in the middle of the screen, a sound and the note when a listed player joins your
  group or invites you, before you accept.
- **Marked everywhere**: a big red **BLACKLISTED** before their name in chat (a setting turns it off), a line in
  their tooltip, and marks in the group finder and the Who list.
- **Shared, lightly**: only the list travels (names, reasons, notes, who and when), only what differs at login.
  Not in a guild, it's your own list. Nobody is ever kicked or declined: it warns and marks. `/bl`.

[Full guide](AddOns/King_Maker/Modules/Blacklist#readme)

## Credits

Thank you to the [Questie](https://github.com/Questie/Questie) team for Questie and
[QuestieDB](https://github.com/Questie/QuestieDB). Their quest, NPC and item database is what lets Mob Farming know
every mob, spawn point and drop in the game. King Maker only reads that data; it
doesn't include or change any of it, so install Questie and QuestieDB from their own pages and support their authors.

**Recipe data from [ForeverDB.net](https://foreverdb.net)** (GPL-3.0): every Forever recipe, its reagents, skill
ranges and where it's learned, used by Crafting Profits, the profession panel and the item tooltips. Thank you to ForeverDB for
collecting it and sharing it.

Thanks also to the authors of LibStub, CallbackHandler and HereBeDragons, which King Maker includes.

King Maker is free software under the [GNU General Public License v3](LICENSE).

## For maintainers

The addon is `AddOns/King_Maker` (design: [docs/unified.md](docs/unified.md)), the only folder players get (2.0 to
2.18 also shipped 1.x stub folders that moved old saved data in). Tests: `cd AddOns/King_Maker && python tests/run.py`. To publish a release,
push a tag like `v2.0.0` (or run the **Release** workflow from the Actions tab): it zips `AddOns` into
`King_Maker.zip`, attaches it to a GitHub release and uploads it to CurseForge. `./build.sh` makes the same zip
locally.
