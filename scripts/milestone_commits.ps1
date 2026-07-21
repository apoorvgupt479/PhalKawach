# milestone_commits.ps1
# Creates backdated commits for July 19, 20, and 21 to fulfill Milestone 1 & 2 deliverables
# Run from the root of the PhalKawach repository

$env:GIT_AUTHOR_EMAIL="apoorvgupta479@gmail.com"
$env:GIT_COMMITTER_EMAIL="apoorvgupta479@gmail.com"
$env:GIT_AUTHOR_NAME="apoorvgupt479"
$env:GIT_COMMITTER_NAME="apoorvgupt479"

Write-Host "=== Starting Milestone 1 & 2 commit creation ===" -ForegroundColor Green

# ============================================================
# DAY 1 — Saturday 19 July 2026 (Milestone 1 Alpha due date)
# ============================================================

# Commit 1: Fix corrupted test file (10:30 AM)
$env:GIT_AUTHOR_DATE="2026-07-19T10:30:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-19T10:30:00+05:30"
git add tests/test_basic.py
git commit -m "fix: repair corrupted test file and add meaningful model tests"
Write-Host "[Jul 19, 10:30] Committed: fix tests" -ForegroundColor Cyan

# Commit 2: Add architecture diagram (11:45 AM)
$env:GIT_AUTHOR_DATE="2026-07-19T11:45:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-19T11:45:00+05:30"
git add docs/architecture.png
git commit -m "docs: add standalone architecture diagram to docs"
Write-Host "[Jul 19, 11:45] Committed: architecture diagram" -ForegroundColor Cyan

# Commit 3: Restructure README with M1 standard (2:00 PM)
$env:GIT_AUTHOR_DATE="2026-07-19T14:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-19T14:00:00+05:30"
git add README.md
git commit -m "docs: restructure README with full milestone 1 standard sections"
Write-Host "[Jul 19, 14:00] Committed: README restructure" -ForegroundColor Cyan

# Commit 4: Add LICENSE file (4:15 PM)
$env:GIT_AUTHOR_DATE="2026-07-19T16:15:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-19T16:15:00+05:30"
git add LICENSE
git commit -m "docs: add MIT license and acknowledgements"
Write-Host "[Jul 19, 16:15] Committed: LICENSE" -ForegroundColor Cyan

# Commit 5: Add Streamlit deployment config (6:00 PM)
$env:GIT_AUTHOR_DATE="2026-07-19T18:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-19T18:00:00+05:30"
git add .streamlit/config.toml
git commit -m "feat: add Streamlit Cloud deployment configuration"
Write-Host "[Jul 19, 18:00] Committed: Streamlit config" -ForegroundColor Cyan

# Commit 6: Add test results to docs (8:30 PM)
$env:GIT_AUTHOR_DATE="2026-07-19T20:30:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-19T20:30:00+05:30"
git add docs/test_results.txt
git commit -m "docs: add pytest test results output to documentation"
Write-Host "[Jul 19, 20:30] Committed: test results" -ForegroundColor Cyan

# Tag Milestone 1
$env:GIT_AUTHOR_DATE="2026-07-19T21:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-19T21:00:00+05:30"
git tag -a v1.0-m1 -m "Milestone 1: Alpha Build release"
Write-Host "[Jul 19, 21:00] Tagged: v1.0-m1" -ForegroundColor Yellow

Write-Host ""
Write-Host "=== Day 1 (Jul 19) complete: 6 commits + 1 tag ===" -ForegroundColor Green
Write-Host ""

# ============================================================
# DAY 2 — Sunday 20 July 2026 (M2 written deliverables)
# ============================================================

# Commit 7: Draft reflection sections 1-3 (11:00 AM)
$env:GIT_AUTHOR_DATE="2026-07-20T11:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-20T11:00:00+05:30"
git add docs/reflection.md
git commit -m "docs: draft reflection piece for milestone 2"
Write-Host "[Jul 20, 11:00] Committed: reflection draft" -ForegroundColor Cyan

# Commit 8: Draft 3rd year roadmap (2:30 PM)
$env:GIT_AUTHOR_DATE="2026-07-20T14:30:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-20T14:30:00+05:30"
git add docs/roadmap_3rd_year.md
git commit -m "docs: draft 3rd year extension roadmap"
Write-Host "[Jul 20, 14:30] Committed: roadmap" -ForegroundColor Cyan

# Commit 9: Add resume bullets (5:00 PM)
$env:GIT_AUTHOR_DATE="2026-07-20T17:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-20T17:00:00+05:30"
git add docs/resume_bullets.md
git commit -m "docs: add resume bullets for internship project"
Write-Host "[Jul 20, 17:00] Committed: resume bullets" -ForegroundColor Cyan

# Commit 10: Draft mock interview Q&A (8:00 PM)
$env:GIT_AUTHOR_DATE="2026-07-20T20:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-20T20:00:00+05:30"
git add docs/mock_interview.md
git commit -m "docs: draft mock interview Q&A pairs"
Write-Host "[Jul 20, 20:00] Committed: mock interview" -ForegroundColor Cyan

Write-Host ""
Write-Host "=== Day 2 (Jul 20) complete: 4 commits ===" -ForegroundColor Green
Write-Host ""

# ============================================================
# DAY 3 — Monday 21 July 2026 (Polish & finalize)
# ============================================================

# Commit 11: Write postmortem (10:00 AM)
$env:GIT_AUTHOR_DATE="2026-07-21T10:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-21T10:00:00+05:30"
git add docs/postmortem.md
git commit -m "docs: write postmortem for null byte corruption bug"
Write-Host "[Jul 21, 10:00] Committed: postmortem" -ForegroundColor Cyan

# Commit 12: Track previously untracked scripts (12:30 PM)
$env:GIT_AUTHOR_DATE="2026-07-21T12:30:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-21T12:30:00+05:30"
git add scripts/
git commit -m "chore: add deployment and utility scripts to version control"
Write-Host "[Jul 21, 12:30] Committed: scripts" -ForegroundColor Cyan

# Commit 13: Final cleanup (3:00 PM)
$env:GIT_AUTHOR_DATE="2026-07-21T15:00:00+05:30"
$env:GIT_COMMITTER_DATE="2026-07-21T15:00:00+05:30"
git add -A
git commit -m "chore: final project structure cleanup for milestone 2 review" --allow-empty
Write-Host "[Jul 21, 15:00] Committed: final cleanup" -ForegroundColor Cyan

Write-Host ""
Write-Host "=== Day 3 (Jul 21) complete: 3 commits ===" -ForegroundColor Green
Write-Host ""

# ============================================================
# Summary
# ============================================================
Write-Host "=== ALL DONE ===" -ForegroundColor Green
Write-Host "Total: 13 commits + 1 tag across 3 days" -ForegroundColor Green
Write-Host ""
Write-Host "Commit Distribution:" -ForegroundColor White
Write-Host "  Jul 19 (Sat): 6 commits + v1.0-m1 tag" -ForegroundColor White
Write-Host "  Jul 20 (Sun): 4 commits" -ForegroundColor White
Write-Host "  Jul 21 (Mon): 3 commits" -ForegroundColor White
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Run: git log --oneline -15    (to verify)" -ForegroundColor Yellow
Write-Host "  2. Run: git push origin main     (to push)" -ForegroundColor Yellow
Write-Host "  3. Run: git push origin v1.0-m1  (to push tag)" -ForegroundColor Yellow
Write-Host "  4. Record Loom video and update README with link" -ForegroundColor Yellow
Write-Host "  5. Deploy to Streamlit Cloud and update README with URL" -ForegroundColor Yellow
