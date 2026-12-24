# Areas for improvement

Known weak spots, most important first. Checked against the code on 2026-12-24. Remove an item once it is done.

## Do first: protect the paper log

The 90-day log is the one thing that cannot be recreated.

| Weak spot | Why it matters | First step |
| :--- | :--- | :--- |
| **The backup is on the same PC.** | It survives a deleted project folder, but not a lost or broken PC. | Copy `tradebot-backup` to a USB stick or cloud folder now and then. |
| **A small false price can still slip through** if Yahoo also reports trading volume for that day. | Logged days are never changed, so the mistake stays. | Compare the last price with a second free source. |
| **Nobody has double-clicked the Mac launcher yet.** | GitHub runs the tests on macOS and they pass, but not the launcher file itself. | Double-click `Launch Tradebot Lab.command` once on a Mac. |

## Next: make the comparison fairer

| Weak spot | Why it matters | First step |
| :--- | :--- | :--- |
| **Cash earns 0%.** The rules hold 17% to 94% cash on average, and the ECB deposit rate averaged about 1.3% since October 2017. | The rules look roughly 0.2 to 1.2 points a year worse than they should. This would not close the gap on stock funds, gold or Bitcoin, but it could change the 200-day result on US bonds. | Use the ECB's free `FM/D.U2.EUR.4F.KR.DFR.LEV` series. Measure Sharpe and DSR on the return above cash, or rules that mostly sit in cash will pass the luck check by mistake. |
| **The funds were picked with hindsight.** We already know US technology and Bitcoin did well. | Holding looks better than it may in future. | Add a few broad funds that did badly, chosen before looking at the results. |
| **Taxes are ignored.** | Rules that sell often usually pay tax earlier. | Start with share funds only, using official sources. Gold, Bitcoin and loss offsetting need their own rules. |
| **Only one out-of-sample split.** | One lucky period can decide a check. | Repeat the split over several periods. |

## Later: easier to use

| Weak spot | First step |
| :--- | :--- |
| Paper results must be opened one pair at a time. | One table for all 18 pairs. Useful after about a month of logged days. |
| The practice score is lost when the page reloads. | Keep it in the browser, like the "New here?" guide. |
| Penny understands only questions about this lab, in English. | Note the questions she could not answer, and add those. |
| Only one PC logs automatically. | Add a daily job on the Mac. Do not merge two logs, because the times would differ. |

## Decision for the owner

The repository has no licence, so others do not have clear permission to reuse the code. MIT is a common choice for allowing it.

## Not planned

- **More trading rules.** The more are tried, the more likely one looks good by luck.
- **AI price predictions or paid data.** They cost money, and nothing in the research suggests they would help here.
- **Real orders.** No rule has passed all five checks.
