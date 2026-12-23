# Methodology

## Who we tested

1,296 people at 1,295 companies. Every work email tool got all 1,296.

| Group | People | Where they came from |
|---|---|---|
| Houston local businesses (heating and air) | 335 | Decision makers ListMiner found |
| Dentists, law firms, property managers, dental vendors | 75 each, 300 total | Decision makers ListMiner found |
| Companies with 1–10, 11–50, 51–200 and 201+ staff | 75 each, 300 total | Decision makers ListMiner found, from a national list of companies that sell to healthcare |
| Software 48, manufacturing 48, finance 46, staffing 46, agencies 44, logistics 41 | 273 | Apollo. Owners and CEOs at companies with 11 to 1,000 staff |
| 1,001–10,000 staff (41) and over 10,000 staff (47) | 88 | Apollo. VPs and directors |

The list is `data/people-tested.csv`.

The personal email ranking uses 961 people, which is everyone except Houston. Houston is left out because the first 10 personal tools were only run on 200 of those people.

## What each tool was given

- **Work emails:** full name and company website. No LinkedIn URLs.
- **Personal emails:** the person's LinkedIn URL.
- **Exception:** for the 361 people who came from Apollo, Apollo looked them up by its own ID.
- **Fiber AI** was told to validate its emails, which is part of why none of them bounced.

## What counts as found

1. Every address a tool returned was checked with BounceBan, 7,491 addresses in all.
2. BounceBan answers deliverable, risky, undeliverable or unknown. **Deliverable and risky count as good. Undeliverable counts as a bounce.** Nothing came back unknown.
3. A work email also has to be at the person's own company. We accepted a different domain only after a one-by-one review showed it was the same company.
4. A personal email has to be at a personal mail provider, such as Gmail.
5. A person counts once, however many addresses a tool gave.

**Risky** means BounceBan couldn't confirm the address, so some may bounce. They were 1% of work emails and 15% of personal emails. Counting them as good barely moves the work ranking, but lifts personal emails a lot: Bytemine goes from 72% to 81%.

## Bounce share and "check again?"

- Bounce share is undeliverable addresses divided by every address the tool returned.
- **No:** under 3% would bounce.
- **Only the ones it flags:** over 3%, but under 3% once you drop the emails the tool itself marks as catch-all, risky or unknown.
- **Yes:** everything else.

## Prices

One number per tool: what 1,000 emails cost if you buy about 100,000 a month, billed monthly, and use them all. If a tool shows no price at that size, we used the closest one it shows. Flat plans are the monthly fee divided by 100,000. Euros are turned into dollars at 1.15. Read December 17, 2026.

## What this test can't tell you

- **Nothing was sent.** Bounce numbers are BounceBan's prediction, not real bounces.
- **AI Ark, AirScale and QuickEnrich use BounceBan themselves,** so they were likely to score well.
- **Apollo has a head start** on the 361 people who came from it.
- **Most other people were found by ListMiner first.** We own ListMiner. It isn't ranked here. Those people may be easier to find than a random person at those companies.
- **The groups are small,** 41 to 75 people outside Houston. A gap of a few points inside one group can be luck.
- **We don't know that a personal email belongs to the right person.** BounceBan only says whether it can receive mail. In the first Houston test, 67 of 78 had the person's name in the address.
- **We didn't measure replies** to personal emails.
- **LeadOcean's work email search wasn't tested.** It only takes a LinkedIn URL.
