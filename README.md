# Email finder test

We gave 37 work email finders and 16 personal email finders the same people, checked every address with BounceBan, and compared what each one found, how clean it was and what it costs. Run December 16 and 17, 2026.

The results page is `page/index.html`. Download it and open it in a browser.

## What we found

- **Best value for work emails: Lunar.** 873 of 1,296 people (67%) at $6.11 per 1,000. Pipecorn found the most, 890 (69%), at $30.
- **One work email tool is enough.** The best second tool adds 3 points to Lunar. All 37 together reach 74%.
- **Best value for personal emails: Bytemine.** 782 of 961 people (81%) at $10 per 1,000. Adding RB2B ($13) gets 87%.
- **Findymail's emails are clean.** 2.0% would bounce, against 27.2% for Data Legion's work emails.
- **Best unlimited plan for work emails: OrbiSearch.** 53% found, $249 a month, up to 10,000 searches a day.
- **Dentists are the hard group.** The best work email tool found 33% of them. Personal emails reached 81%.

## What's in here

| Folder | What it holds |
|---|---|
| `data/` | The results as spreadsheets, and `people-tested.csv`, the people every tool was given |
| `docs/methodology.md` | Who we tested, how we counted, and what the test can't tell you |
| `docs/sources.md` | Every tool, service and price page |
| `page/` | The results page |
| `code/` | Scripts to run the same test, on our list or your own |

## Test your own tool on the same people

`data/people-tested.csv` is the list every tool was given: 1,296 people, each with a name, the company website, the company name, the group they are in, and who found them (ListMiner or Apollo). 1,235 also have a LinkedIn address. No emails are in this repo: the emails are what the tools returned.

To compare fairly, give your tool what our tools got and nothing more:

- **Work emails: the name and the company website only.** Do not give your tool the LinkedIn address, and do not use it to look the person up first. No work email tool in this test had it. A result that used it can't be compared with ours.
- **Personal emails: the LinkedIn address only.** This ranking uses the 961 people outside the Houston group.

Then count the way we did. A person is found when your tool returned an address that BounceBan calls deliverable or risky. A work email must be at the company's own website domain. A personal email must be at a personal mail provider, such as Gmail. `data/work-emails-by-group.csv` and `personal-emails-by-group.csv` have every tool's count for each group, to put yours beside.

Three things to keep in mind. Apollo looked up the 361 people who came from it by its own ID, so it had a head start on them. We ran on December 16 and 17, 2026, and emails stop working over time. And the list is public now, so a score from a tool tuned on it is not the same thing.

These are real people. The list is here so that tools can be tested on it, not to be used as a list of people to contact.

## Run our scripts

You need Python 3 and the keys in `.env.example`. Copy that file to `.env` and fill it in. No Python packages to install.

```bash
set -a; source .env; set +a
cd code
python3 make_people.py ../data/people-tested.csv   # our list. Or your own list, with the columns of people.example.csv
CAP=5 python3 treg_tools.py anymailfinder,filtrat  # stop after $5. No names = every Treg tool
python3 direct_tools.py quickenrich,blitz,aiark    # optional, own keys
python3 getleads.py                                # optional, own key
python3 score.py                                   # BounceBan check, then the ranking
```

The other tools ran through Clay. With the Clay command line tool signed in:

```bash
python3 clay_tools.py build work      # "personal" for personal emails
CCAP=200 python3 clay_tools.py run work 5
python3 score.py
```

Clay asks you to approve each new workflow before it runs.

**Start with 5 people.** The scripts save as they go, so you can stop and start again. For 1,296 people we paid Treg about $286, and Clay credits on top.

Our ranking also accepted some emails at a second domain when we confirmed it was the same company. `score.py` only accepts the website's own domain, so its numbers run a little lower.

## Who made this

We own ListMiner, which found most of the test people. It isn't ranked here. The sister test ranks tools that find the people in the first place, and ListMiner is in that one: [people-finder-test-2026-12](https://github.com/johntannerworthington/people-finder-test-2026-12).
