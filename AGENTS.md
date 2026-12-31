# Maintaining the current build

The project printer is a Bambu Lab X2D with the AMS on the left and one spool on the right. Default to paired 0.4 mm nozzles unless specified otherwise. Keep manual nozzle mapping in new 3MF projects and check sliced output. Keep prototypes outside current until confirmed.

Use the tested 6.2 mm four-seat LCD keeper for every electronic terrain lid. Desert has no display.

Keep current/ up to date whenever finalized hardware, print files, firmware, documentation or fabrication outputs change. Keep drafts and obsolete alternatives outside current/. Preserve earlier version folders for reference.

Update the versioned files first. For new versions or new kinds of parts, adjust the mapping in tools/sync_current.py and the build notes in tools/current-readme.md, including the file paths and version references. Regenerate affected guides and packages before syncing. Check the included firmware is appropriate for the latest build.

Stage the intended source changes first. Run python tools/sync_current.py to refresh from the Git index, then git add -- current and python tools/sync_current.py --check. Review the staged diff before committing. The generated folder is reserved for release files. Keep personal notes outside it.

On this checkout the pre-commit hook runs the sync and stages its generated changes automatically. On a fresh clone, inspect existing hooks before enabling it with git config --local core.hooksPath .githooks. The hook requires Python 3.9 or newer. It never pushes.
