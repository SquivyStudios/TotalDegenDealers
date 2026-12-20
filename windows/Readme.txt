TOTAL DEGEN DEALERS | Windows Publisher 1.0.0 | Squivy Studios
Game baseline 9.0.0 is commit 6261ee025846bab9764be37f33eecbccd722529c.
The repository is https://github.com/SquivyStudios/TotalDegenDealers
The play link is https://squivystudios.github.io/TotalDegenDealers/

Install Python 3.9+, Git for Windows and GitHub CLI. In a terminal run
gh auth login --hostname github.com --web
Use the SquivyStudios account with write access. No tokens belong in this folder.

Extract into a fresh folder. Double-click Publish.cmd. Each session shows recent
commits and available versions. Run it again for another action.
D downloads the current game into a NEW site folder. If site already exists,
rename it first. Open site/index.html to play. The GitHub publisher branch also
contains a snapshot at its root. Always use D for the latest main release.
P publishes changes in site. Replace site with your tested web build, keeping
index.html and assets together. Use the Space web builder for hashed graphics.
The standalone HTML with embedded art is not a Pages build. Keep saves private.
Only the game HTML, referenced hashed artwork, .nojekyll and tdd-release.json
are managed. Inspect HTML before publishing. Unreferenced old game artwork is
removed. Unrelated files such as README.md are preserved.
Enter a short public change note and higher game version, for example 9.0.1.
Review the file list, then type PUBLISH 9.0.1 to confirm that example.
Git pushes main and the matching tag together. Never reuse a release number.
R restores a previous game version as a NEW release without rewriting history.
For example, after 9.0.1, restore 9.0.0 under 9.0.2. Refresh your local site
with D after rollback. Rollback does not restore player saves.
V checks the public HTML and artwork against main. If delivery times out,
check GitHub Actions and use V again. A failed check does not undo the push.

Do not manually edit main outside this process. An unrecognized commit, missing
tag or changed main stops publishing. Compare main with the last known release
before reconciling manual changes. No automatic merge, force push, repository
creation or Pages configuration is performed.
Optional local regression test after D: python test_publish.py
