# Yinqiu Liu · Academic homepage

These files generate the home, publications and CV pages of [yinqiuliu/yinqiuliu.github.io](https://github.com/yinqiuliu/yinqiuliu.github.io). Its source branch is master and its publishing branch is gh-pages.

## Preview and checks

Run the following commands from the repository root. Python 3.9 or later is sufficient for the standalone preview. Node is used only for the interaction tests.

~~~sh
python3 _academic/build.py --preview Yinqiu_Liu_Homepage.html
python3 _academic/test.py
python3 _academic/test_metrics.py
node _academic/check-ui.cjs
~~~

Open the HTML file in a browser. The preview contains the portrait, university artwork, every selected figure and the full publication list. External links open the original publications. The Python test deliberately simulates an unavailable public profile and checks that previous records survive. The JavaScript test exercises the event handlers using local fixtures.

## Navigation and search

The header links to sections of the homepage. The full bibliography is at /publications/. The search icon or the slash key opens a local search over sections, authors, titles, venues and years. Search queries stay in the browser. Each selected paper links to its illustrated entry. Other records link to the corresponding publication in the archive using the Scholar citation suffix. The index is generated with the layouts, including after a successful Scholar refresh.

The venue menu filters the illustrated publications without changing their order. Direct links to hidden results restore the full set.

## Repository changes

Production builds run on master and publish to gh-pages. Pull requests run the checks and build the site without publishing.

The _academic directory contains the editable data and generators. Page contents are generated in _layouts/academic_*.html. Assets live under assets/academic. After editing the data, regenerate the layouts with the following commands.

~~~sh
python3 _academic/sync.py
python3 _academic/build.py
~~~

## Publications

The archive groups entries by year. The left column shows the venue abbreviation in plain blue text with the publication type beneath it. On mobile they appear on one line above the title. The homepage places the year after the full venue name. Its second badge uses class A from the [CCF directory, 7th edition](https://www.ccf.org.cn/Academic_Evaluation/By_category/). Other verified journals use the 2025 two-year Journal Impact Factor, from the [IEEE title list](https://open.ieee.org/wp-content/uploads/IEEE-Title-List-September-2026-CAPES.pdf) and [Comillas JCR data for ACM Computing Surveys](https://www.iit.comillas.edu/publicacion/info_revista/en/658/ACM_Computing_Surveys). These metrics describe the venue. The selected CSUR submission uses its preprint year. Scholar preprints and unmatched venues have no metric badge. Lookup uses the full venue and record type to avoid assigning a conference rating to a workshop. Update the values and report year together in `venue_metrics.json` when a new edition is released.

The archive is based on a Google Scholar snapshot from 14 December 2026. Some titles and authors were expanded using [DBLP](https://dblp.org/pid/239/3478.html) and publisher records. The full list uses the years in Scholar. The homepage uses the issue year where available. Accepted work can appear on the homepage before Scholar indexes it. Venue types remain searchable and filterable in the archive. A generic venue identical to the type is displayed only once. Review status is tracked in the source separately from the venue type. Author roles are keyed by the Scholar citation suffix in identity.json. The manually curated selection, its figures and the CV summary are maintained in identity.json, separately from scholar.json.

The workflow includes a weekly refresh on Monday at 07:17 Singapore time and a manual refresh through the deploy action. The workflow must be present on the default branch before scheduled refreshes can run. A single request reads the latest public [author profile](https://scholar.google.com/citations?user=KCdBiSMAAAAJ&hl=en) entries, requesting up to 100 in date order. No account credentials are used. New entries are matched by citation identifier and normalized title. Author lists for new entries can be abbreviated by Scholar. Unrecognized venues have a neutral category. Existing records and manually reviewed details are kept. To withdraw an entry from the website, remove it from the source JSON and add its citation ID and title to `EXCLUDED_PAPERS` in `sync.py`. This keeps both the deployment cache and later Scholar updates from restoring it.

The latest successful archive lives at assets/academic/scholar.json in the published site. The workflow merges it with the checked-in snapshot in a temporary build directory. It does not write commits to master. If Scholar is unavailable, requires a login, changes its markup or blocks the request, the job emits a warning and keeps the previous list. A failure to read the publishing branch stops the deployment to avoid losing prior additions.

The Scholar card displays lifetime citations, h-index and i10-index. The initial snapshot was read from the public profile on 14 December 2026. The weekly refresh parses the All column in the same response as the publication list, after verifying the profile. The site retains the latest valid metrics.json if any of the figures cannot be read. The card links to Google Scholar and its title shows the snapshot date.

Mentor distinctions are recorded in identity.json. Sources include [NTU](https://personal.ntu.edu.sg/dniyato/), [UCLA](https://www.ee.ucla.edu/ece-newsletter-december-4-2023/), [IEEE VTS](https://vtsociety.org/contact/ping-zhang) and [SKKU](https://wireless.skku.edu/main/sub_page.php?page_idx=379).

## Images and credits

The portrait comes from the existing homepage. The two research illustrations show how agents manage networks and communicate with one another. Ten selected figures are from the articles or manuscripts, including the SEED comparison in Fig. 1, [the covert prompt transmission system in Fig. 1](https://arxiv.org/pdf/2504.21311#page=3), [Sun et al., Fig. 2](https://doi.org/10.1109/TMC.2025.3590723) and [Zhang et al., Fig. 1](https://arxiv.org/html/2404.09134v1). Three come from research presentations on diffusion models, zero trust and secure wireless sensing. Select each figure to see its caption and source.

The NTU, UCLA and NJUPT marks are from the supplied materials. Other institutional marks identify the corresponding schools. Artwork references include [BUPT](https://github.com/supresu/Latex-Templates), [SKKU](https://github.com/dong-jun-2ee/dong-jun-2ee.github.io), [SYSU](https://github.com/chen-yaqin/chen-yaqin.github.io) and [SUSTech](https://github.com/SUSTech-Application/SUSTechapplication). Marks and paper figures remain subject to their respective owners' terms.
