# Page checks of the project tracker (2026-12-16)

The page was built by `project_tracker.py build` in two temporary labs: one with the example data of the template, and one with two withdrawn items, a long item name and a project name that is partly in Arabic. Each page was opened from its `file:` address.

| Browser | Version | How |
|---|---|---|
| Microsoft Edge | 159.0.4402.55 | headless, a new data folder, network emulation set to offline, every host name blocked |
| Google Chrome | 159.0.8154.59 | the same |
| Firefox | 159.0 (the build that ships with a browser automation package) | headless, a new data folder, name lookups off; a picture only |

Edge and Chrome gave the same result for every line below.

| Check | Result |
|---|---|
| The fonts load with the network off | All four faces have the state `loaded`. A text width measured with Chakra Petch differs from the fallback font. The only requests are the page itself and four `data:font/woff2` addresses. In Firefox the picture shows both families. |
| The page looks like the baseline | At 1000px the picture of the example page matches the picture of the live design, except the footer text. The line under the header runs from `#a755f7` over `#3c82f6` to `#23d3ef` in the pixels. |
| 400px wide | No horizontal scroll: the content is 385px wide. The long withdrawn name breaks over three lines. |
| Keyboard only | The first Tab reaches the first phase, with a 2px solid outline in `rgb(198, 244, 50)`. Enter opens the closed phase. |
| Reduced motion | 11 elements have a transition by default, and 0 with `prefers-reduced-motion: reduce`. |
| Withdrawn items | A faint bar as the mark, a struck name, "2 withdrawn" in the counts and one more entry in the legend. The totals leave them out. The page without such items shows no trace of the status. |

Open: one private publish of the page from a Claude client and one update to the same link. The owner does this check, because it uses the owner's account.
