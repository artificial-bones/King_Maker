# Price History (was Econ King)

![Econ King](../../../../screenshots/Econ_King.png)

The long-term memory of the auction house, inside King Maker. It keeps every
scan the Scanner makes, so for any item you can see how its price and supply
have moved over days, weeks and months, and spot what's cheap right now,
what's drying up and what's flooding the market.

Since King Maker 2.0 it has no window or minimap button of its own: it's the
**Auction House > Price History** page of the King Maker window. Your Econ
King 1.x history, favorites and settings move in by themselves.

## Where things are

| What | Where |
|---|---|
| The list and every item's page | King Maker window, **Auction House > Price History** (`/ek` or `/km history`) |
| Open it from the minimap | Right-click the King Maker crown: **Price History** |
| Your favorites at the auction house | A panel beside it while it's open (**Favorites** brings it back after x) |
| Tooltip, history and panel settings | King Maker **Settings > Price History** |

## Getting data in

At the auction house, click **Deep Scan** in the title bar (next to Material
Scan and Market Scan). It prices every item on the auction house, and Price
History records it. Material Scans and Market Scans are recorded too, for the
items they cover.

The more often you Deep Scan, the better the history: once or twice a day is
plenty. Scans less than two days apart also tell you how much **left** the
auction house in between (see below).

## The page

**Left side.** **Favorites** at the top, then **Deals**, **All items**, and
every item category the auction house has (Trade Goods, Consumable, Armor,
Weapon, Recipe...). Click a category to open its subcategories (Armor: Cloth,
Leather, Mail, Plate...). Scroll the list with the mouse wheel.

**The list.** Click any column to sort by it, click again to flip it:

| Column | What it means |
|---|---|
| Market | Market price at the last scan |
| vs 30d | Market price now compared with its 30-day average. Below zero: cheaper than usual |
| 7d trend | This week's average price compared with last week's (with less than two weeks of scans: the change over the days there are) |
| Listed | Units on the auction house at the last scan |
| Supply | Listed now compared with the 30-day average. Below zero: drying up |
| Scanned | When it was last seen |

Click the star (or right-click a row) to make it a favorite. Shift-click links
it in chat. **Search every item** at the top looks across everything, whatever
tab you're on.

**Ask guild** (top right) asks guildmates running King Maker (or Scanner King
1.x) for their latest prices of the items in that list: favorites, a category,
deals or a search. Their answers fill in prices and become points in each
item's history, so their scans fill the gaps between yours. Only the items you
ask for are sent, which keeps guild traffic small; items you scanned yourself
in the last hour are skipped.

**An item's page.** Click any item and its page takes the list's place. At the
top: **< Back** to the list, and the arrows step to the previous and next item
in the list without going back. The page shows:

- Market price, lowest buyout, how many are listed and in how many auctions.
- 7-day and 30-day averages, today against the 30-day average, the 7-day trend.
- Average listed over 7 days and supply against it, **price vs supply** (how the price moves when more are listed:
  near -1, more listed means cheaper), and when it was last scanned.
- 30-day low and high, and **volatility** (how far the price usually swings
  from its average).
- Average listed over 30 days, and supply now against that.
- **Gone per day**: units that left the auction house between Deep Scans.
- **Ask guild** for the latest price of just this item.
- Two graphs over **7D, 30D, 90D, 1Y or All**: market price (gold) with the
  lowest buyout (grey), and supply: units listed (blue bars) with units gone
  (red). Hover a graph for the numbers on that day.

**Deals** lists items whose market price is at least 20% under their 30-day
average, with at least 5 days of history and a price from the last 2 days.

## Reading the numbers

Blizzard doesn't tell addons what actually sells, so Price History works with
what the auction house shows:

- **Market price** is the average of the cheapest 15 to 30% of what's listed
  (the Deep Scan works it out from every auction), not just the single cheapest
  one, so one silly listing doesn't move it. Material Scans, Market Scans and
  Deep Scans done by browsing (within 15 minutes of the last full one) only see
  the lowest buyout: that goes on the grey line, never the market one. An item
  with no full Deep Scan in 30 days uses its lowest buyout instead, and its
  page says so.
- **Gone** compares two full Deep Scans less than two days apart, auction by
  auction: units listed at the first scan that aren't there at the second were
  sold, cancelled or expired. It can't tell those apart, but over time it's a
  fair sign of demand, especially next to the supply graph: supply falling
  while lots go means people are buying.
- Some ways to use them: a price under its 30-day average with steady demand
  is a buy; supply drying up ahead of a price rise is worth watching; a high
  volatility item is one to buy low and relist, not to hold.

## How much it keeps

A whole auction house is thousands of items, so older history is summed up as
it ages. Each summary point keeps the averages with every scan's weight, so the
7-day and 30-day numbers come out the same.

| Age | What's kept | Setting |
|---|---|---|
| Up to 7 days | Every scan | **Keep every scan for** (7 to 30 days) |
| Up to 30 days | One point a day | **Keep a point a day for** (14 to 180 days) |
| Up to 180 days | One point a week | |
| Older | One point per 4 weeks | |

Favorites keep a point a day forever. Items nobody has listed for 90 days are
forgotten (**Forget items not seen for**, 30 to 365 days, or never); favorites
never are.

It all happens by itself, a little each frame so the game doesn't freeze: after a
scan for the items it saw, and for everything once a day. **Settings > Price History > Compact now** (or
`/ek compact`) does it straight away, for example after lowering a setting, and
says how much space it saved. `/ek status` shows how many items and points you
have and about how much space they take.

History is saved packed into one short line per item, so even a whole auction
house loads quickly at login and `/reload`. History from older versions
converts itself the first time you log in with 2.6.1, a few items a frame; if
you log out halfway it carries on next time.

## At the auction house: your favorites

While the auction house is open, your favorites sit in a small panel beside it, A to Z, each with its lowest price
and 7-day trend.

| Do | What happens |
|---|---|
| The button on top | **Add** the item the auction house is showing (the one you searched or clicked) to your favorites, or **Remove** it |
| Click an item | Its name goes into the auction house's search, so it comes up there to buy |
| **Graph** | Its Price History page: the graph, averages, lows and highs |
| **x** | Take it off your favorites |
| Hover | The item's tooltip with its prices, average and trend |
| Shift-click | Link it in chat |

They're the same favorites as the stars on the Price History page. Close the panel with x; the **Favorites** button
beside the auction house brings it back. **-** folds it down to its title bar (**+** brings it back). **Settings > Price History** or `/ek panel` turns it on or off. It never buys
anything.

Drag the panel by its background or title to put it anywhere, and it stays there on every visit; **Dock** (or a
double-click on it) puts it back. Docked, it steps past other addons' panels on the same edge instead of covering them.

## Tooltips

Item tooltips show the Scanner's prices, and under them the 30-day average,
today against it, and the weekly trend. `/ek tooltip off` (or the setting)
hides these lines; `/sk tooltip off` hides the Scanner's.

| Command | What it does |
|---|---|
| `/ek` | Open or close Price History |
| `/ek item [link]` | Open an item's page |
| `/ek fav [link]` | Add or remove a favorite |
| `/ek panel` | Show or hide the Favorites panel at the auction house |
| `/ek status` | How much history you have and about how much space it takes |
| `/ek compact` | Sum up old history and forget long-gone items now |
| `/ek tooltip on` / `off` | Price History's lines in item tooltips |

`/ek button` now points you to the King Maker crown (`/km button`).

## For addon authors

```lua
EconKing.GetStats(itemID)    -- market, avg7, avg30, vs30, trend7, listed, supply, gonePerDay, ... or nil
EconKing.GetHistory(itemID)  -- { { time, market, lowest, listed, auctions, added, gone, scans, gap }, ... } oldest first
                             -- (daily and older points are averages; scans says how many each stands for)
EconKing.IsFavorite(itemID)
```

## Tests

`python tests/run.py econ` from `AddOns/King_Maker` runs Price History with the
Scanner against a stand-in for the game (needs `pip install lupa`).
