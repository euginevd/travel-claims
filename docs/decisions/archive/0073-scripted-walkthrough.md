# 0073. The walkthrough is recorded by a script, from the local stack, with captions and no voice

**Status:** Withdrawn 25 December 2026: how the video is made is in its own README. Accepted 18 November 2026.

## Context

A recording goes stale as soon as a page changes.

## Decision

Playwright drives each scene at 1600×900 drawn at 1.2×, Chrome's screencast keeps every frame sharp, and the page carries the caption, a section tag and a visible cursor. Waits on the model play up to 14 times faster, and `ffmpeg` joins the scenes. The scripts are in `e2e/walkthrough`.

## Rationale

A retake is a few commands and every take is the same; local works today, where AWS needs the bootstrap redeployed; the captions tell the story. A second version is narrated by Kokoro, run locally so no text leaves the machine: the Windows voices were robotic, and an online voice would send the script out. It has its own spoken script (`e2e/walkthrough/narration.txt`), written to be heard, in place of the captions, which were written to be read and ran to four minutes aloud; its scenes are recorded without the caption box, and the script is its captions file. The scenes follow one claim, Oliver's delayed bag in Queenstown, from the portal to the dashboard to its trace, and most of the three minutes go to the control plane.

## Implications

A retake is a few commands.
