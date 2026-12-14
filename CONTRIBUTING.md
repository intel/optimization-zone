# Contributing

### Adding or changing a guide

AI agents find guides through [`llms.txt`](llms.txt) and the router skill in [`skills/xeon-tuning/SKILL.md`](skills/xeon-tuning/SKILL.md), so keep both up to date. You don't need to change the guide itself or add front matter.

1. **Add or update the guide's line in `llms.txt`**, in the section that matches its folder (Software, Workloads, Tools or Hardware). Use this format on one line:

   ```
   - [Title](https://github.com/intel/optimization-zone/blob/main/<path>): what it covers. CPU: … · Workload: … · Keywords: … · See also: …
   ```

   - **CPU**: only what the guide states (e.g. `Xeon 6 (GNR 6980P)`, `4th Gen Xeon or newer`). Write `not stated` if it doesn't say.
   - **Keywords**: the words someone would actually type, such as product names, common abbreviations (`postgres`, `k8s`), key settings or flags, and cloud instance families. Agents search this line, so a missing keyword means the guide won't be found.
   - **See also**: related guides in other sections (e.g. `hardware/NUMA`), so agents know where to look without loading them.

   If you move or rename a guide, update its path here as well.
2. **Update the table of contents in [README.md](README.md).**
3. **If the guide covers a product or area the router skill doesn't already name**, add that name to the `description` in `skills/xeon-tuning/SKILL.md`. The description decides whether agents use the skill at all. Keep it under 1,536 characters, and put the most important terms first.
4. **Optional check:** with [Claude Code](https://code.claude.com), run `claude --plugin-dir .` from the repo root and ask a question your guide answers. The skill should trigger, find your guide's line in `llms.txt`, and read your guide.

### License

Optimization Zone is licensed under the terms in [LICENSE](LICENSE.md). By contributing to the project, you agree to the license and copyright terms therein and release your contribution under these terms.

### Sign your work

Please use the sign-off line at the end of the patch. Your signature certifies that you wrote the patch or otherwise have the right to pass it on as an open-source patch. The rules are pretty simple: if you can certify
the below (from [developercertificate.org](http://developercertificate.org/)):

```
Developer Certificate of Origin
Version 1.1

Copyright (C) 2004, 2006 The Linux Foundation and its contributors.
660 York Street, Suite 102,
San Francisco, CA 94110 USA

Everyone is permitted to copy and distribute verbatim copies of this
license document, but changing it is not allowed.

Developer's Certificate of Origin 1.1

By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I
    have the right to submit it under the open source license
    indicated in the file; or

(b) The contribution is based upon previous work that, to the best
    of my knowledge, is covered under an appropriate open source
    license and I have the right under that license to submit that
    work with modifications, whether created in whole or in part
    by me, under the same open source license (unless I am
    permitted to submit under a different license), as indicated
    in the file; or

(c) The contribution was provided directly to me by some other
    person who certified (a), (b) or (c) and I have not modified
    it.

(d) I understand and agree that this project and the contribution
    are public and that a record of the contribution (including all
    personal information I submit with it, including my sign-off) is
    maintained indefinitely and may be redistributed consistent with
    this project or the open source license(s) involved.
```

Then you just add a line to every git commit message:

    Signed-off-by: Joe Smith <joe.smith@email.com>

Use your real name (sorry, no pseudonyms or anonymous contributions.)

If you set your `user.name` and `user.email` git configs, you can sign your
commit automatically with `git commit -s`.
