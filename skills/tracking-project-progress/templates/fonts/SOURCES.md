# Font files

Both families are under the SIL Open Font License, Version 1.1. The license texts are `OFL-ChakraPetch.txt` and `OFL-IBMPlexSans.txt`. The IBM Plex Sans files are the files that IBM publishes, without a change, because IBM reserves the font name "Plex". The Chakra Petch files are the Latin files that Google Fonts serves; that family reserves no name.

| File | Family | Weight | Origin | Version | SHA-256 |
|---|---|---|---|---|---|
| `ChakraPetch-Medium-Latin.woff2` | Chakra Petch | 500 | Google Fonts, Latin subset | v13 | `36ad966cb653de70ba37355c41003b02de8940b2df6cbcd46480a6ad8cadd65d` |
| `ChakraPetch-SemiBold-Latin.woff2` | Chakra Petch | 600 | Google Fonts, Latin subset | v13 | `a5888696e9eb1b4bbbecc8eb3922b8369f49d4bddb72263e033cbd17f399be76` |
| `IBMPlexSans-Regular-Latin1.woff2` | IBM Plex Sans | 400 | github.com/IBM/plex, `packages/plex-sans/fonts/split/woff2/` | `@ibm/plex-sans@1.3.6` | `bdb53f2af84b15e0a742428f5e199dacc3e6fd60776f0aebd9f700e2c97c960f` |
| `IBMPlexSans-Medium-Latin1.woff2` | IBM Plex Sans | 500 | github.com/IBM/plex, `packages/plex-sans/fonts/split/woff2/` | `@ibm/plex-sans@1.3.6` | `668a0d9eabbfac0925f431988f56222b8b989ad66a0a78e91bc5889f73fe274a` |

The script `project_tracker.py` puts these files into each page it builds. The page then needs no network.
