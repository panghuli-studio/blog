# Xcode screenshots

The `capture` workflow runs only on GitHub-hosted `xcode-27` disposable macOS runners. It has read-only repository permissions, does not persist checkout credentials, and never receives signing credentials, Apple accounts or repository secrets. Do not route this job to a personal Mac or a self-hosted runner with credentials.

Scenes in `capture/scenes.json`, and optional `workflow_dispatch` input `script`, describe bounded steps from `scripts/capture/xcode.py`. Unknown steps, extra keys, unsafe paths and duplicate screenshot names are rejected before driving Xcode. Inline Swift is compiled and run for the demonstration: the step vocabulary is not a security sandbox for Swift. Treat scenes as executable code; use fictional data and never put credentials in a scene. New scene code is reviewed through a PR.

Run `python3 -m unittest discover -s tests -p test_xcode_capture.py -v` for zero-UI validation. The PR workflow runs the checked-in `xcode/first-app` scene on the hosted runner. A failed scene fails the job while still writing `manifest.json` and diagnostic artifacts. Read both the job result and each manifest scene status; an artifact alone does not prove capture succeeded.

Screenshots use an empty demonstration account and `Your Name` in Xcode headers. Review the images and diagnostics for unintended personal data before copying approved screenshots into a post's `screenshots/` directory. Debug artifacts expire after three days; output artifacts after seven. These jobs neither sign nor upload an application and do not replace physical-device testing.
