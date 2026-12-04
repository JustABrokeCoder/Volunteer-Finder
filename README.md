# Volunteer-Finder

Finding volunteering events around Houston for teens.

The site is a single page, `index.html`. Open it in a browser, or visit the GitHub Pages link once Pages is turned on.

## What it does

- Lists Houston volunteer opportunities that accept high schoolers.
- Filters by age, cause, timing, and "no parent needed". Saved listings stay in your browser.
- Links to searches on Eventbrite, Instagram, Facebook, X, Volunteer Houston, Idealist, VolunteerMatch, JustServe, TeenLife, DoSomething and Generation Serve.

## Pages and availability

The site has four tabs: Find, Get updates, Where to look, and More sites. Each tab has its own link (for example `#where`).

Every listing is either "Open now" or "Opens later". This is set in the `STATUS` list in `index.html`. A listing that isn't in `STATUS` counts as open now. To change one, add or edit its line: `"id": ["later", "When it opens", "YYYY-MM-DD"]`. The date is used by "Soonest date first". One-day events with an `until` date disappear after that day.

## Weekly automatic race search

Every Monday a GitHub Action (`.github/workflows/weekly-races.yml`) runs `scripts/fetch_races.py`. The script searches RunSignup for races within 40 miles of downtown Houston over the next 4 months and saves them to `auto-events.json`. The site shows them as "found automatically" listings that link to each race's volunteer page. They disappear after the race date.

To run it right away, go to the **Actions** tab, pick **Weekly race search**, and click **Run workflow**. If RunSignup can't be reached, the script keeps the old file and the site still works. If RunSignup ever requires an API key, add `RUNSIGNUP_API_KEY` and `RUNSIGNUP_API_SECRET` under Settings → Secrets and variables → Actions.

## Date filter

The Dates filter shows listings whose date falls between From and To. Ongoing programs without a date stay visible unless you untick "Include ongoing programs".

## Adding or fixing a listing

Listings live in the `LISTINGS` list near the bottom of `index.html`. Copy an existing entry and change it:

- `minAge` / `maxAge`: youngest and oldest age allowed.
- `parentUnder`: must bring a parent if younger than this (use `0` if never).
- `when`: any of `"year"`, `"summer"`, `"school"`, `"oneday"`.
- `official: true` if the details came from the organization's own site. Otherwise set `srcName` and `srcUrl` to say where they came from.

Always check ages and dates on the organization's own page before adding them.

## Distance from your address

Type your address or ZIP into "My address or ZIP" and each card shows roughly how far away it is (straight-line miles). You can sort by "Closest first" or filter by distance. Your address is looked up once with OpenStreetMap's free search and saved in your browser only.

Places live in the `PLACES` list in `index.html`: the listing's `id`, then its address, latitude and longitude. The coordinates are approximate. To add one, look the address up on a map and copy its coordinates.

## Get updates from organizations

Near the bottom of the page is a checklist of organizations and volunteer sites to get updates from. Type your email once, and each "Copy email & open" button copies it and opens that site's sign-up page. Tick each one off when you're done. Your email and checkmarks are saved in your browser only. Add a site by adding an entry to the `SOURCES` list in `index.html`.

## Ideas for later

- Pull upcoming events automatically from chosen Eventbrite organizers (needs a free Eventbrite private token).
- A "share an event" box so people can submit Instagram or Facebook posts they find.

## Past events tab

Listings whose `until` date has passed move to the **Past events** tab instead of disappearing. The `PAST` array in `index.html` holds extra past events worth remembering (most repeat every year), each with a "where to look next time" note.

## Keyword search tab

The **Keyword search** tab lists holidays and seasons (the `HOLIDAYS` array in `index.html`), soonest first, with one-tap searches for each keyword plus "volunteer Houston" and the year. Holidays in the next 90 days are marked "Search now". Holidays whose date moves each year (Easter, Lunar New Year, Diwali and so on) have a `dates` list. Add the next years' dates when they run out. Your own keywords are saved in this browser.

## Free weekly keyword search

Every Monday the same GitHub Action also runs `scripts/keyword_search.py`. For each holiday in the next 120 days it searches Google News and Bing News for "<keyword> volunteer Houston". These are free RSS feeds and need no key. It also searches every week for the groups in `ALWAYS` (cultural centers, cultural festivals, church and neighborhood festivals), whatever the date. Results show at the top of the **Keyword search** tab.

To add your own Google Alerts: go to google.com/alerts, type a search, click **Show options**, set **Deliver to** to **RSS feed**, then click **Create alert**. Right-click the orange RSS icon, copy the link, and paste it as a new line in `scripts/alert-feeds.txt`. You can edit that file on GitHub in the browser.

## Exporting a list

On the **Find** tab, tick **Select** on any event. You can also use **Select all matching** (every event that matches your current filters, on all pages) or **Select this page**. Then click **Export selected**. It downloads a CSV file that opens in Excel or Google Sheets, with these columns: Event name, Event date (when there is one), Sign up / link, Location. Rows are sorted by date.
