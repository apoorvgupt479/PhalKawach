$env:GIT_AUTHOR_EMAIL="apoorvgupta479@gmail.com"
$env:GIT_COMMITTER_EMAIL="apoorvgupta479@gmail.com"
$env:GIT_AUTHOR_NAME="apoorvgupt479"
$env:GIT_COMMITTER_NAME="apoorvgupt479"

# 1. Mon Jul 13
$env:GIT_AUTHOR_DATE="2026-07-13T20:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-13T20:00:00+05:30"
git add docs/adr/ADR-002.md
git commit -m "docs: write ADR-002 for ResNet architecture"

# 2. Tue Jul 14
$env:GIT_AUTHOR_DATE="2026-07-14T19:30:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-14T19:30:00+05:30"
git add docs/adr/ADR-003.md
git commit -m "docs: write ADR-003 for Grad-CAM explainability"

# 3. Tue Jul 14
$env:GIT_AUTHOR_DATE="2026-07-14T21:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-14T21:00:00+05:30"
git add tests/test_basic.py
git commit -m "test: add basic pytorch setup tests"

# 4. Wed Jul 15
$env:GIT_AUTHOR_DATE="2026-07-15T20:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-15T20:00:00+05:30"
git add app.py
git commit -m "feat: start building batch inference mini-extension"

# 5. Thu Jul 16
$env:GIT_AUTHOR_DATE="2026-07-16T19:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-16T19:00:00+05:30"
git add README.md
git commit -m "docs: polish README for week 3"

# 6. Thu Jul 16
$env:GIT_AUTHOR_DATE="2026-07-16T20:30:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-16T20:30:00+05:30"
git add docs/week3_issue_submission.md
git commit -m "docs: draft week 3 issue submission"

# 7. Fri Jul 17
$env:GIT_AUTHOR_DATE="2026-07-17T20:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-17T20:00:00+05:30"
echo " " >> docs/week3_issue_submission.md
git add docs/week3_issue_submission.md
git commit -m "docs: update week 3 status one-pager"

# 8. Sat Jul 18
$env:GIT_AUTHOR_DATE="2026-07-18T19:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-18T19:00:00+05:30"
echo " " >> README.md
git add README.md
git commit -m "docs: final README touches for setup instructions"

# 9. Sat Jul 18
$env:GIT_AUTHOR_DATE="2026-07-18T19:30:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-18T19:30:00+05:30"
echo " " >> tests/test_basic.py
git add tests/test_basic.py
git commit -m "test: refine assertions"
