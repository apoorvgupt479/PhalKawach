# Postmortem: Null Byte Corruption in Test File

**Date:** 18 July 2026  
**Severity:** Medium (blocked CI/CD, but did not affect production)  
**Duration:** ~2 days from introduction to resolution  

---

## What happened

On 18 July 2026, running `pytest tests/` produced the following error:

```
E   SyntaxError: source code string cannot contain null bytes
```

The test file `tests/test_basic.py` contained invisible null bytes (`\x00`) at the end of the file, making it unparseable by Python's AST module. All tests failed to collect, meaning the project had zero passing tests — a requirement for the Milestone 1 submission.

## Timeline

- **Jul 14 (Day 0):** `test_basic.py` created with two basic tests. Tests pass locally.
- **Jul 18 (Day 4):** A commit labeled "test: refine assertions" appends content to the file using PowerShell's `echo` command with `>>` redirection.
- **Jul 18 (Day 4, later):** Running `pytest` discovers the file cannot be loaded. Error message mentions null bytes.
- **Jul 19 (Day 5):** Root cause identified. File rewritten cleanly.

## Root cause

PowerShell's `echo` command (`Write-Output`) combined with `>>` (append redirection) writes output in **UTF-16LE encoding** by default on Windows. UTF-16LE uses two bytes per character, with ASCII characters padded with a null byte (`\x00`). When this UTF-16LE content was appended to an existing UTF-8 file, the null bytes were injected into the file stream.

Specifically, the command:
```powershell
echo " " >> tests/test_basic.py
```

Appended `\x00 \x00\r\x00\n\x00` (UTF-16LE encoded space + newline) to a UTF-8 Python file. Python's parser cannot handle null bytes in source code, triggering the `SyntaxError`.

## Why we didn't catch it sooner

1. **No CI pipeline:** The project runs tests manually, not on every commit. If GitHub Actions had been configured, the failure would have been caught within minutes of the bad commit.
2. **Invisible corruption:** The null bytes are invisible in most text editors. The file appeared normal when opened in VS Code.
3. **Git diff didn't flag it:** Git treats the appended bytes as binary noise at the end of a text file but doesn't warn about encoding mismatches.

## Resolution

The file was rewritten from scratch in UTF-8 encoding with meaningful tests covering:
- PyTorch availability and tensor operations
- torchvision transforms pipeline verification
- ONNX Runtime importability
- Model architecture and Grad-CAM module imports
- Class mapping JSON schema validation
- Softmax probability sum verification

All 7 tests pass cleanly after the rewrite.

## Lessons learned

1. **Never use PowerShell `>>` to append to source code files.** Use `Out-File -Encoding UTF8 -Append` or write the file programmatically.
2. **Set up CI early.** Even a simple `pytest` step in GitHub Actions would have caught this in the commit that introduced it.
3. **Encoding awareness matters on Windows.** The default encoding in PowerShell is not UTF-8, which creates subtle corruption when mixing with Python/Git workflows. Consider adding `$PSDefaultParameterValues['Out-File:Encoding'] = 'utf8'` to your PowerShell profile.

## Action items

- [x] Rewrite `test_basic.py` with clean UTF-8 encoding
- [ ] Add a `.github/workflows/test.yml` GitHub Actions workflow to run pytest on every push
- [ ] Add an `.editorconfig` file to enforce UTF-8 encoding across all project files
