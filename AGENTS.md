# Maintaining the current build

Use current/ as the only build tree. Keep superseded files in Git history. Edit the current sources and regenerate the affected print files, illustrations and guide in place. Keep any unrequested experiments and temporary build directories outside the repository. Label new designs that need physical fit checks.

Use the Bambu Lab X2D with the AMS on the left, one external spool on the right, paired 0.4 mm nozzles and manual mapping. Check slicing after project changes. Use the tested 6.2 mm four-seat LCD keeper on all electronic lids. Desert is passive.

Follow current/Build.md and run python current/check_release.py before committing. Review staged changes. The included .githooks/pre-commit checks files only and does not stage or publish changes. To enable it on a fresh clone, inspect existing hook settings before using git config --local core.hooksPath .githooks.
