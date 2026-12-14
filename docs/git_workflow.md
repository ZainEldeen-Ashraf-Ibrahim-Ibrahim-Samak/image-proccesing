# Git workflow (Weeks 2-4)

## Staging versus committing
`git add` puts the chosen changes in the staging area; nothing is saved in history yet.
`git commit` saves what is staged as a named snapshot with an author, time and message.

## Everyday loop
`git status` -> edit -> `git diff` -> `git add` -> `git diff --staged` -> `git commit` -> `git log --oneline`

## Three meaningful commits
- `f894288` fixes the darkening of small images.
- `ea96afe` makes Arabic file names work and turns a crash into an error message.
- `b83c405` removes the if-chain so a new method is added in one place.

## Branches
```
main    o---o-------M---------M--------M---> 
             \     /         /        /
feature/*     o---o    fix/* o    refactor/* o
```
Commands: `git switch -c <branch>`, `git commit`, `git switch main`, `git merge --no-ff <branch>`.

## Conflict exercise (deliberate)
`feature/stronger-contrast` set the default clip limit to 4.0 and `feature/less-noise` set it to 1.0
on the same line. The first merge was a fast-forward, the second stopped with:

```
<<<<<<< HEAD
DEFAULT_CLIP_LIMIT = 4.0
=======
DEFAULT_CLIP_LIMIT = 1.0
>>>>>>> feature/less-noise
```
Decision (`d089603`): keep 2.0. In the parameter study 4.0 raised flat-area noise from 7.7 to 12.6 and
1.0 lowered local contrast from 20.6 to 17.6. All markers were removed and the tests were run before
committing. Testing after a resolution matters because Git only checks text, not behaviour.

## Safe undo (deliberate)
`6d3fa70` tried a 5x5 median window. SSIM got worse (0.630 -> 0.606), so `git revert` created `de559e1`,
which undoes it without rewriting history. Other safe commands: `git restore <file>` discards
unstaged edits, `git restore --staged <file>` unstages and keeps the edits.

## git log --oneline --graph
```
* 82d5c69 Run the tests on GitHub Actions
* de559e1 Revert "Try a 5x5 median window by default"
* 6d3fa70 Try a 5x5 median window by default
*   d089603 Resolve clip limit conflict: keep 2.0
|\  
| * f6b2728 Lower default clip limit to reduce noise
* | 7cab6c1 Raise default clip limit for stronger contrast
|/  
* 6e36651 Name the default CLAHE clip limit
*   b7e0b58 Merge branch 'refactor/method-table'
|\  
| * b83c405 Refactor method dispatch into a single table
|/  
*   bc4009c Merge branch 'feature/compare-all'
|\  
| * ce0ae13 Add Compare all methods button to the GUI
|/  
*   9734bcf Merge branch 'fix/unicode-paths'
|\  
| * ea96afe Support non-ASCII image paths and report save errors
|/  
*   99928f0 Merge branch 'feature/gui'
|\  
| * 242357f Add Tkinter GUI with live preview, histograms and metrics
|/  
*   e20a553 Merge branch 'fix/small-image-darkening'
|\  
| * f894288 Fix CLAHE darkening small images by limiting the tile grid
|/  
*   c2fcc1c Merge branch 'feature/experiments'
|\  
| * 94b88a3 Add quality metrics, comparison experiments and first results
|/  
*   fa8e73b Merge branch 'feature/clahe'
|\  
| * 776f6c6 Add CLAHE with clipping and bilinear interpolation
|/  
* 9ec440f Add histogram equalization and median filter with tests
* ddcec65 Set up project skeleton and requirements
```
