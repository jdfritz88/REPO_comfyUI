# Portrait Master "random 🎲" and the seed input - what the developer and others have said

Researched 2026-10-07. Node: ComfyUI Portrait Master (github.com/florestefano1975/comfyui-portrait-master),
installed 3.6.0, commit dbf65b8 (2026-02-09). Reddit was not used (user's rule).

**The question in plain words:** Portrait Master can pick things at random (hair colour, age, and so on)
when a menu is set to "random 🎲". Each node also has a "seed" plug - a number that, in most of
ComfyUI, works like a recipe card: the same number gives the same result. The README says that plug
gives "reproducible randomization" - the same seed giving the same random picks. The code never uses
the number, so that promise does not hold. This file collects what anyone has said about it.

**Short answer:** nobody - developer or public - has written about it. The plug's real job, by the
developer's own older wording, was to make the node run again each time. Details below, each with its source.

Method: the full repo history was cloned and searched (`git log -S"seed"`, `git log -G"random\.seed|Random\("`,
`git log -G"IS_CHANGED"`); every issue, pull request and comment was downloaded via the GitHub API (58 issues/PRs,
82 comments); all 222 forks (86 direct + 136 forks of forks) were compared against the original, and the ones
with their own changes were cloned and searched. Working copies are in the session scratchpad, not the repo.

---

## (a) Developer statements and code history

**The seed plug arrived with the first random switches, in version 2.6 (21 Feb 2024).**
- Commit d774eb5 "Version 2.6" adds `"seed": ("INT", {"forceInput": False})` to the node and
  `random.choice(...)` / `random.randint(18,75)` calls for the new switches.
  CHANGELOG for that day: "Add randomizer switches for some parameters".
  https://github.com/florestefano1975/comfyui-portrait-master/commit/d774eb5
- The seed number is not used inside the node in that version or any later one.

**No version ever seeded the random picks.** Searching the whole history (211 commits, 2023-12-17 to
2026-02-09) for `random.seed` or `Random(` finds nothing. No version ever had `IS_CHANGED` either
(the method ComfyUI uses to ask "should I run this node again?" - see section f).
Today `__init__.py` has 69 and `legacy.py` 31 calls of `random.choice` / `random.uniform` / `random.randint`, all on
Python's shared random generator, never seeded from the plug. In 3.6.0 the seed is only named once more, to
keep it OUT of saved presets (`__init__.py:58`, `if k not in ['text_in', 'seed', ...]`).

**What the developer said the plug was for (Portrait Master 3.0, 13 Jul 2024):**
- README, commit 8ac712b, by florestefano1975: "To enable the casual generation options, connect a random seed
  generator to the nodes." ("casual" here is Italian *casuale* = random.)
  https://github.com/florestefano1975/comfyui-portrait-master/commit/8ac712b
- This asks for a *changing* number, so the node runs again and draws new picks. It says nothing about
  getting the same picks back.

**The "reproducible" wording came later (14 Sep 2025):**
- Commit eaf6e04 "Doc update", author stefanoflore (same developer, s.flore@inoke.studio), rewrote the README.
  It removed the 3.0 sentence above and added:
  "**Seed Control**: Connect a seed input for reproducible randomization", and under trouble-shooting
  "**Random options not working** - Connect a seed input to enable randomization ... Check that the seed is
  properly connected".
  https://github.com/florestefano1975/comfyui-portrait-master/commit/eaf6e04
- The code did not change with it: no seeding was added at that time or since.
- Earlier, PR #53 "Doc Update" (opened by the bot google-labs-jules, merged 2025-08-13) changed only README.md
  and kept the 3.0 sentence as it was. https://github.com/florestefano1975/comfyui-portrait-master/pull/53

**Other changelog lines about random** (CHANGELOG.md, no mention of seed in any of them):
"New randomizer switches for some parameters" (27 and 28 Feb 2024), "Added face shape randomizer" (2 May 2024),
and for 3.0: "Eliminated randomization switches: selectors now have the built-in selectable option."

**No developer statement** anywhere (code comments, CHANGELOG, issues, PRs) says whether a fixed seed
gives the same random picks.

## (b) GitHub issues and pull requests

All 58 issues/PRs (open and closed) and all 82 comments were searched for seed, random, reproducible,
same face, consistent, deterministic. **None reports that random picks change when the seed is fixed, and
none asks for the seed to control them.** The ones that touch the area:

- **#28 "KSampler Inspire Error"** (pankajnirwan103, 2024-05-03): "is there a way to get consistent output ...
  Not able to acieve that even if Seed is fixed." This is about the same person in different poses (the
  picture), not the node's random picks. No reply, closed.
  https://github.com/florestefano1975/comfyui-portrait-master/issues/28
- **#39 "Why do the generated faces all look similar?"** (izonewonyoung, 2024-09-01): "I have used random seed
  and other settings." Developer reply (2024-09-08): "It all depends on the model you use. The node creates a
  prompt and you can ask for some specific features, but they have no effect if the checkpoint does not
  'understand' the requests." Nothing about the seed plug.
  https://github.com/florestefano1975/comfyui-portrait-master/issues/39#issuecomment-2336692601
- **#37 "How to create multiple image in multiple pose all having same face..."** (2024-07-18): no comments.
  https://github.com/florestefano1975/comfyui-portrait-master/issues/37
- **#26 "Enhancement: Add a custom list, and change random switch position"**: developer (2024-05-02):
  "I am planning the possibility of dividing node into two parts, one dedicated only to randomization switches."
  Nothing about seed. https://github.com/florestefano1975/comfyui-portrait-master/issues/26#issuecomment-2089816993
- **#27 "Enhancement: randomize face shape"**: developer (2024-05-02): "Added face shape randomizer switch".
  https://github.com/florestefano1975/comfyui-portrait-master/issues/27#issuecomment-2090074895
- **#51 "how to have weighted random options?"** (2025-07-28): no comments.
- **#56 "...free and random combination of keywords..."** (2025-12-01): no comments.
- **#49** (comment by zhl111, 2025-11-18): a list of loading errors; nothing about seed.
- **PR #52 "feat: Implement preset system for nodes"** (developer, merged 2025-08-13): the body says nothing
  about seed. It is the change that leaves the seed out of saved presets (section a).

The repo has GitHub Discussions turned off, so there is no other thread there.

## (c) Forks

- 222 forks found (86 direct, 136 forks of forks). Most have no changes of their own. The 16 that do were
  cloned and searched for `random.seed`, `Random(`, `np.random`, `IS_CHANGED`. **None seeds the random picks
  from the seed plug.**
- **ZHO-ZHO-ZHO/comfyui-portrait-master-zh-cn** (Chinese version, last commit 327916a, 2024-04-18): has no
  random features and no seed input at all - 0 lines using `random` in its Python file. Its many copies
  (about 130 forks) are the same.
  https://github.com/ZHO-ZHO-ZHO/comfyui-portrait-master-zh-cn
- **dseditor/comfyui-portrait-master-zh-tw**, **godlockin**, **Romangas**, **haochunlong**, **jiukong311271**,
  **Erwin11**, **fujohnwang**, **tobias-hui/tameme_comfyui_pets**: no random and no seed in their code.
- **DropFan/comfyui-portrait-master-cn**, **Light-x02/comfyui-portrait-master.FR**, **k-sunflower**,
  **Render-AI-Team**, **ChaiZhi**, **Rockyheler/comfyui-portrait-master-Es-ui**: random picks exist, the seed
  is accepted (`seed=0`) and never used. (DropFan's only `IS_CHANGED` is in a separate image-saver node.)
- **zeus-onl/comfyui-portrait-master** (Marcus Haupt, version "3.6.1", 2026-07-31) is the only fork that
  touches the seed. Its CHANGELOG: "Fixed: seed widget ... would show NaN after ComfyUI reload / session
  restore. Root cause: seed INT input was missing default/min/max in INPUT_TYPES". It gives the seed box a
  default and limits, so it stops showing "NaN" (not-a-number) after a reload. It does **not** make the random
  picks follow the seed. https://github.com/zeus-onl/comfyui-portrait-master
- Five forks could not be compared (GitHub returned "Not Found": Navezjt, RealCoolSnow, AdamBear, lcchan2018,
  prog-ape - deleted or renamed).

## (d) Civitai and node-documentation sites

- **Civitai article 3405 "ComfyUI Portrait Master 2.3"** by aiwizart (published 2023-12-21) - read in the
  user's signed-in Chrome. It was written for version 2.3, before the seed plug existed. No sentence mentions
  seed or random. No comment section showed on the page. https://civitai.com/articles/3405/comfyui-portrait-master-23
- The developer's Civitai profile (aiwizart) lists **1 article** - this one. https://civitai.com/user/aiwizart/articles
- Civitai model 730913 "ComfyUI Portrait Master Workflow" is by another user (EshaSharma); "There are no
  comments for this model yet." Nothing about seed. https://civitai.com/models/730913/comfyui-portrait-master-workflow
- **comfy.icu** extension page repeats the current README word for word, including "Seed Control: Connect a
  seed input for reproducible randomization" - copied text, not a test.
  https://comfy.icu/extension/florestefano1975__comfyui-portrait-master
  Its node page lists `seed` (optional, INT) with no description. https://comfy.icu/node/PortraitMasterBaseCharacter
- **comfyonline.app** repeats the 3.0 README line: "To enable the casual generation options, connect a random
  seed generator to the nodes." https://www.comfyonline.app/comfyui-nodes/comfyui-portrait-master
- **runcomfy.com** node page (PortraitMaster v2.9): no sentence about seed or random.
  https://www.runcomfy.com/comfyui-nodes/comfyui-portrait-master/PortraitMaster
  Its workflow page: "The randomizer option, when enabled, ignores manually entered values, opting for random
  selection instead." Nothing about seed.
  https://www.runcomfy.com/comfyui-workflows/create-stunning-portraits-with-comfyui-portrait-master
- **comfyai.run** documentation pages now redirect (301) to stackblend.com; their text could not be read. A web
  search snippet described the seed as "Random seed for output consistency", but the page itself could not be
  opened to confirm the wording, so this is not counted as a source.
- **OpenArt** "ComfyUI Portrait Master 2.3" (stefano_flore_75): nothing about seed or random.
  https://openart.ai/workflows/stefano_flore_75/comfyui-portrait-master-23/YOztNw3AMwxZhCgjtLQV
- **Comfy Registry**: the entry exists but its publisher is "Unclaimed", it has no versions listed, and the
  description is only "A node designed to help AI image creators to generate prompts for human portraits."
  https://api.comfy.org/nodes/comfyui-portrait-master
- **instasd.com**: returned 403 (blocked); not read.

## (e) Other sources

- Three YouTube tutorials were found (3i0xyODXDHQ "...Portrait Master 2.3!", RfXQQHc8pAI, 8UHrg2PJMNs). Their
  descriptions could not be read through the fetch tool (only YouTube's page footer came back). Nothing
  recorded from them.
- Web searches for Portrait Master with seed / reproducible / same face found no blog or forum post about it.
  Search summaries that "explained" how the seed works only repeated the README; they were not used.
- ComfyUI issue #11905 (hl2dm, 2026-01-16, open), "Randomize/Increment seed does not trigger re-execution":
  about ComfyUI in general, does not mention Portrait Master, and has no maintainer reply.
  https://github.com/Comfy-Org/ComfyUI/issues/11905
- anthropics/claude-code issue #98585 came up in searches; it was filed by this user's own account (jdfritz88)
  and is about this project, so it is not an outside source.

## (f) ComfyUI's caching, and how nodes normally use a seed

**ComfyUI reuses a node's last result when nothing going into it changed.** Like a cook who does not re-cook
a dish when the order is identical, it saves work - but it also means a node that picks at random will not
pick again unless something about it changed.

- Official docs, "Server Overview", IS_CHANGED section (https://docs.comfy.org/custom-nodes/backend/server_overview):
  - "A great feature of Comfy is that it caches outputs, and only executes nodes that might produce a different
    result than the previous run."
  - "By default, Comfy considers that a node has changed if any of its inputs or widgets have changed. This is
    normally correct, but you may need to override this if, for instance, the node uses a random number (and
    does not specify a seed - it's best practice to have a seed input in this case so that the user can control
    reproducibility and avoid unnecessary execution)."
  - "To specify that your node should always be considered to have changed (which you should avoid if possible,
    since it stops Comfy optimising what gets run), return float("NaN")."
- The code that does it, in the installed ComfyUI (app_cabinet/comfyui, commit 78368ea, 2026-09-25, upstream
  github.com/comfyanonymous/ComfyUI):
  - `comfy_execution/caching.py`, `get_immediate_node_signature()`: a node's "fingerprint" is its type, its
    IS_CHANGED answer, and every input value (`signature.append((key, inputs[key]))`). Same fingerprint = the
    stored result is used and the node is not run.
  - `execution.py`, class `IsChangedCache`: a node with no `IS_CHANGED` (Portrait Master has none) gets
    `self.is_changed[node_id] = False`, so only its inputs decide.
- How ComfyUI's own code turns a seed into randomness: it makes a fresh generator from the seed each time,
  e.g. `comfy/sample.py:27` `generator = torch.manual_seed(seed)` in `prepare_noise` ("creates random noise
  given a latent image and a seed"). Same seed in, same noise out.

**What this means for Portrait Master (from the facts above, not from any source saying so):** the seed plug
is one of its inputs, so changing the seed makes the node run again and draw new picks - that matches the 3.0
README. Keeping the seed fixed with everything else the same makes ComfyUI reuse the last result, so the picks
look "stuck" until ComfyUI restarts or something else changes; then they are drawn fresh from Python's shared
random generator, which the seed does not set. So a fixed seed does not bring back earlier picks.

## (g) What no source covered

- No developer statement that the seed makes random picks repeatable, or that it does not.
- No issue, comment, PR, fork, article or video reporting that a fixed seed gives different random picks,
  and no workaround posted by anyone.
- No fork that seeds the random picks from the seed plug (checked all 222 that GitHub lists).
- No explanation of why the 2025-09-14 README says "reproducible" when the code was not changed.
- No Civitai comments on the developer's only article (none shown).
- YouTube video descriptions and the comfyai.run pages could not be read.
