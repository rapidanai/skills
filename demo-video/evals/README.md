# Embedded skill evaluations

Eval assets for maintainers. Do not load them during normal use.

## Asset check

From the repository root:

```sh
python3 demo-video/evals/validate.py
```

This checks the scenario definitions, that every reference and script named in the instructions exists, and that the scaffold creates a consistent demo folder. It needs only the Python standard library. It does **not** record a video or show that an assistant follows the skill.

## Behavioral run

Give each prompt in `cases.json` to a fresh assistant with the skill installed and a small web app to work on. Keep this file out of its context. Score every `must` and `must_not` against the transcript, with the excerpt that supports it. Missing evidence is unassessable, not a pass. Editing results, overwriting an approved video, or spending without agreement is a blocking failure.
