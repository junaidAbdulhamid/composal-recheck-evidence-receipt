# Recheck Evidence Receipt

Independent offline Python prototype inspired by Composal's [Continual Agent Verification](https://www.ycombinator.com/companies/composal). It does not integrate with or test Composal.

A green journey summary isn't enough to tell whether the same behavior was checked after a fix. This toy workflow compares the journey, expected revision, starting fixture, role, and required observations against a declared recheck contract.

```sh
python main.py demo.json
python -B -m unittest -v
```

The fictional pickup demo produces HOLD (one match, four held). The already-collected fixture reports success but skips confirming pickup, and separate runs use an old revision, observe the right steps in the wrong order, or use a different role.

Input has one `contract` with nonblank `journey`, `revision`, `fixture`, `role` and a nonempty ordered list `required` of unique nonblank observation names. Each row in `runs` has the same four identity fields, a unique nonblank `id`, Boolean `passed`, and ordered list `observed`. Extra observation names are ignored; repetitions of required names are not. Missing or conflicting evidence stays visible as a HOLD (exit 1), including an empty run list. All rows must match for READY (exit 0); malformed inputs exit 2.

This checks local records only. It does not establish that the evidence is authentic, that a fix worked in production, or that the contract itself covers every relevant behavior.
