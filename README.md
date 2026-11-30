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
