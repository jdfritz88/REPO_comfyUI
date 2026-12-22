# Making random prompt picks repeatable - research, 2026-10-08

**The question:** Portrait Master can pick some features at random (the "random 🎲" choice in a
dropdown). Can the same seed give the same picks every time, and how do other prompt nodes
handle this?

**Words used below**
- **Seed** - a starting number for a "random" picker. A computer's random picker is really a
  fixed recipe. Start it from the same number and it makes the same picks in the same order,
  like shuffling a deck exactly the same way every time.
- **Seeding** - setting that starting number before picking.
- **Global picker** - the one shared random picker Python gives every piece of code in the
  ComfyUI program. If one node resets it, the next node that uses it is affected.
- **Own picker** - a private random picker a node makes just for itself (`random.Random(seed)`).
  Nobody else can disturb it.
- **Cache** - ComfyUI's habit of reusing a node's last answer instead of running it again, when
  nothing about that node has changed.

Everything below was read from the source named next to it on 2026-10-08. Nothing comes from
memory. Reddit was not used.

---

## (a) Other prompt nodes - how their seed controls random picks

### 1. ComfyUI-Impact-Pack - ImpactWildcardProcessor / ImpactWildcardEncode
Repo read at commit `429d0159ad429e64d2b3916e6e7be9c22d025c3c` (2026-04-20).

- **It seeds the global picker with the node's seed.** `modules/impact/wildcards.py` lines 537-542:
  ```python
  def process(text, seed=None):
      ...
      if seed is not None:
          random.seed(seed)
      random_gen = np.random.default_rng(seed)
  ```
  https://github.com/ltdrdata/ComfyUI-Impact-Pack/blob/main/modules/impact/wildcards.py
- **Seed's own tooltip** (`modules/impact/impact_pack.py`, ImpactWildcardProcessor):
  "Determines the random seed to be used for wildcard processing."
- **Three modes** (same file, tooltip of `mode`):
  - "populate: Before running the workflow, it overwrites the existing value of 'populated_text'
    with the prompt processed from 'wildcard_text'. In this mode, 'populated_text' cannot be edited."
  - "fixed: Ignores wildcard_text and keeps 'populated_text' as is. You can edit 'populated_text'
    in this mode."
  - "reproduce: This mode operates as 'fixed' mode only once for reproduction, and then it
    switches to 'populate' mode."
- **The picked words are written into the workflow and saved with the picture.** Tutorial:
  "When using `ImpactWildcardProcessor` to generate images, the mode is set to **Fixed**, and the
  populated text is already entered when the image is saved."
  https://github.com/ltdrdata/ComfyUI-extension-tutorials/blob/Main/ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md
- **Limit on the seed:** same tutorial: "When converting Seed to input, only `ImpactInt` and
  `Seed (rgthree)` are allowed as input." and "The wildcard feature of Impact/Inspire needs to be
  determined before the workflow is executed since it requires storing information populated in
  the workflow."
- In plain words: Impact Pack does two things at once - it seeds its picks from the seed, AND it
  writes the picked words into a visible box so they are saved and can be frozen ("fixed").

### 2. comfyui-dynamicprompts - Random Prompts node
Repo read at commit `3f2fff32358cf39e21b8b440ca87eac9a8e2bade` (2023-11-11, last commit).

- **It uses its own picker, seeded only when seed > 0.** `nodes/sampler.py`:
  ```python
  if seed > 0:
      self.context.rand.seed(seed)
  ```
  The picker is `DEFAULT_RANDOM = Random()` in the dynamicprompts library
  (`src/dynamicprompts/constants.py`), a separate `Random` object, not Python's global one.
  https://github.com/adieyal/comfyui-dynamicprompts/blob/main/nodes/sampler.py
  https://github.com/adieyal/dynamicprompts/blob/main/src/dynamicprompts/constants.py
- **It always re-runs** (`nodes/sampler.py`):
  ```python
  def IS_CHANGED(cls, text: str, seed: int, autorefresh: str):
      # Force re-evaluation of the node
      return float("NaN")
  ```
- **Its own README admits limits:** "This is a quick and dirty release with some known limitations
  such as non-configurable random seeds" - https://github.com/adieyal/comfyui-dynamicprompts
- Note: a seed of 0 means "not seeded" in this node.

### 3. ComfyUI-Inspire-Pack
Repo read at commit `d23db9aa544de9a6d4c609cb7005fa9e0d42031d` (2025-11-18).

- **Wildcard Encode (Inspire)** has the same populate / fixed / reproduce modes and a `seed`
  input (`inspire/prompt_support.py`, class `WildcardEncodeInspire`). README: "This node is
  identical to `ImpactWildcardEncode`, but it encodes using `CLIP Text Encode (Advanced)`".
- **Global Seed (Inspire)** - README: "This is a node that controls the global seed without a
  separate connection line. It only controls when the widget's name is 'seed' or 'noise_seed'."
  and "Seeds that have been converted into inputs are excluded from the target."
  https://github.com/ltdrdata/ComfyUI-Inspire-Pack
- In plain words: one Global Seed node can set the seed box on every node in the workflow at once,
  but it only changes the seed number - it does not make a node use that number.

### 4. WAS Node Suite - Text Random Line
Repo read at commit `c78d0e3b6dbca52ba10c13087b7909cbf198dd57` (2026-10-08).

- **It seeds the global picker every run.** `nodes/text/text_random_line.py`:
  ```python
  def execute(cls, text, seed) -> io.NodeOutput:
      lines = text.split("\n")
      random.seed(seed)
      return io.NodeOutput(random.choice(lines))
  ```
- **Seed tooltip:** "Which line comes out. The same seed and the same text always give the same
  line; change it to draw a different one."
  https://github.com/WASasquatch/was-node-suite-comfyui/blob/main/nodes/text/text_random_line.py

### 5. ComfyUI-Easy-Use - wildcards and seed nodes
Repo read at commit `67afdc8204683e32549e63b7b02dc006d20441fa` (2026-09-29).

- **Its wildcard code seeds the global picker.** `py/libs/wildcards.py` line 69-71:
  ```python
  def process(text, seed=None):
      if seed is not None:
          random.seed(seed)
  ```
  The `easy wildcards` node passes its `seed` input into it (`py/nodes/prompt.py`).
- **The Easy-Use authors warn about the shared global picker.** `py/server.py` lines 5-7:
  ```python
  # Dedicated RNG for seed generation. Many custom nodes call random.seed() while they run,
  # which resets the global RNG and makes the generated seeds repeat.
  _seed_rng = random.Random()
  ```
  https://github.com/yolain/ComfyUI-Easy-Use/blob/main/py/server.py
- In plain words: the same pack uses the "reset the shared picker" way for its wildcards, and
  had to switch to its own private picker for seed-making because other nodes kept resetting
  the shared one.

### 6. comfyui-prompt-composer (same author as Portrait Master)
Repo read at commit `5299c0ba8316af647997d2ca50742e0455370a0c` (2026-01-31).

- **It has no random picks at all.** A search of every `.py` file for `random`, `seed` and
  `IS_CHANGED` found nothing. So there is no seed behaviour to copy from it.
  https://github.com/florestefano1975/comfyui-prompt-composer

### Summary of the patterns found
| Node | Seeds its picks? | How | Shows / saves the picked words? |
|---|---|---|---|
| Impact Wildcard | Yes | global picker, `random.seed(seed)` | Yes - "populated_text" box, fixed / reproduce modes |
| Inspire Wildcard Encode | Yes (same engine) | same as Impact | Yes - same modes |
| dynamicprompts Random Prompts | Yes if seed > 0 | own picker | Only in the console (README) |
| WAS Text Random Line | Yes | global picker, `random.seed(seed)` | Output text only |
| Easy-Use wildcards | Yes | global picker, `random.seed(seed)` | populated text output |
| Prompt Composer | n/a | no randomness | n/a |
| **Portrait Master 3.6.0** | **No** | `random.choice`, never seeded | Output text only |

---

## (b) Portrait Master - forks, fixes, workarounds

### What its README says vs. what its code does
- README (https://github.com/florestefano1975/comfyui-portrait-master, "🎲 Random Generation"):
  "**Seed Control**: Connect a seed input for reproducible randomization".
  Troubleshooting: "Random options not working - Connect a seed input to enable randomization".
- **The code does not do this.** Upstream `main` and our copy are the same commit,
  `dbf65b808ced29d3ec33305dec820bcf3d99652f` ("Version 3.6.0", 2026-02-09). In `__init__.py`:
  - `import random` (line 8), and many `random.choice(...)` picks (e.g. line 222
    `if gender == rand_opt: gender_opt = random.choice(lists['gender']) + ' '`).
  - `seed` appears only as an input (`"seed": ("INT", {"forceInput": False})`, lines 95, 325,
    425, 519, 593) and in a list of things NOT saved into presets (line 58).
  - No `random.seed`, no `random.Random(`, no `IS_CHANGED` anywhere in the file.
  - `git log -S"random.seed"` over the whole history: no commit ever added it.
- **What the seed box really does (from how ComfyUI caching works, section c):** a changed seed
  number makes ComfyUI see the node as "changed", so it runs again and draws new random picks. An
  unchanged seed lets ComfyUI reuse the last answer from its cache. So the seed works as a
  "re-roll" switch, not as a "repeat these exact picks" setting. Once the node has to run again
  for any other reason (a restart, another dial changed), the same seed gives new picks.
- In our workflow `user/default/workflows/Freedom_SDXL_v03.json`, every Portrait Master node
  (4c, 4d, 4e, 4f, 4g) has its seed box set to **"randomize"** (a new seed number after each run),
  e.g. 4c: `[..., 1659, 'randomize', '']`. So right now every run is a re-roll.
- Note: picks also depend on the word lists. Our copy has a local change to
  `lists/age_list.txt` (`git status`: `M lists/age_list.txt`). Even a seeded picker gives different
  words if a list's contents or order change.

### Issues and pull requests on the Portrait Master repo (GitHub API search, all states)
- No issue or pull request asks for, or adds, seed-repeatable random picks.
- Closest: issue #28 "KSampler Inspire Error" - the user asks "is there a way to get consistent
  output ... Not able to acieve that even if Seed is fixed." No answer about the random picks.
  https://github.com/florestefano1975/comfyui-portrait-master/issues/28
- Issue #39 "Why do the generated faces all look similar?" - author's reply: "It all depends on
  the model you use." (about the model, not the seed).
  https://github.com/florestefano1975/comfyui-portrait-master/issues/39
- Issue #51 "how to have weighted random options?" - no reply.
- Pull requests (all 9): docs, preset system (#52), registry publishing, nationality fixes, an
  i18n PR. None touch the seed.

### Forks
- The repo reports 219 forks in total; the GitHub API lists **86 direct forks**. Each was
  compared with upstream `main`. **13** have commits of their own. Every `.py` file in those 13
  was read and searched for `random.seed`, `Random(`, `IS_CHANGED`.
- **Result: no fork seeds the random picks.** The only hit was an `IS_CHANGED` in an unrelated
  image-saver file in `DropFan/comfyui-portrait-master-cn` (`ImageSaver.py`).
- GitHub code search (`gh search code`) for `pmReadTxt` + `random.seed` / `IS_CHANGED` found
  only the original repo. (GitHub code search mostly skips forks, which is why every fork was
  checked one by one instead.)
- The 13 forks checked: zeus-onl, Rockyheler (-Es-ui), ComfyNodePRs (PR-...-26848778),
  k-sunflower, Light-x02 (.FR), DropFan (-cn), Render-AI-Team, ChaiZhi, Navezjt (compare
  returned 404, its files were still read), Romangas, JMaiGC, godlockin, ZHO-ZHO-ZHO (-zh-cn).

### Workarounds found
- **Presets:** the README offers presets "to maintain consistency across projects" - but a preset
  stores the dropdown choice, so a dropdown saved as "random 🎲" stays random.
- **Reading the picks and setting them by hand:** no written guide or post was found that
  describes this for Portrait Master.
- A web search ("portrait master" comfyui random seed same result reproducible) returned only
  the repo README and general seed-node pages; nothing about Portrait Master's random picks.

---

## (c) ComfyUI's own guidance and code

### Official docs
- **Custom Node Properties** - https://docs.comfy.org/custom-nodes/backend/server_overview
  - "A great feature of Comfy is that it caches outputs, and only executes nodes that might
    produce a different result than the previous run."
  - "By default, Comfy considers that a node has changed if any of its inputs or widgets have
    changed. This is normally correct, but you may need to override this if, for instance, the
    node uses a random number (and does not specify a seed - it's best practice to have a seed
    input in this case so that the user can control reproducibility and avoid unnecessary
    execution)"
  - "To specify that your node should always be considered to have changed (which you should
    avoid if possible, since it stops Comfy optimising what gets run), return float("NaN")."
- **V3 Migration** - https://docs.comfy.org/custom-nodes/v3_migration
  - `IS_CHANGED` is renamed `fingerprint_inputs`: "V1's `IS_CHANGED` function signals execution
    not to trigger rerunning the node if the return value is the SAME as the last time the node
    was ran."
  - "Int and Combo inputs support a `control_after_generate` parameter that adds a control widget
    for automatically changing the value after each generation." Modes: fixed, increment,
    decrement, randomize.
  - `not_idempotent`: "When True, the node will always re-run and never reuse cached outputs from
    a different identical node in the graph."

### Code in our ComfyUI copy (`app_cabinet/comfyui`, commit `78368eafee727c52efd121b775e0783c195e5c94`)
- `comfy_execution/caching.py`, `get_immediate_node_signature`: a node's cache key is its type,
  its `IS_CHANGED` / `fingerprint_inputs` result, and every input value:
  ```python
  signature = [class_type, await self.is_changed_cache.get(node_id)]
  ...
  for key in sorted(inputs.keys()):
      ...
          signature.append((key, inputs[key]))
  ```
  So a different seed number = a different key = the node runs again.
- `execution.py` lines 78-88: a node with no `IS_CHANGED` / `fingerprint_inputs` gets
  `is_changed = False` - its key depends only on its inputs. Portrait Master has none.
- `comfy/comfy_types/node_typing.py`: "control_after_generate ... Specifies whether a control
  widget should be added to the input, adding options to automatically change the value after
  each prompt is queued."
- `nodes.py` line 1606 (KSampler): `"seed": ("INT", {... "control_after_generate": True, "tooltip":
  "The random seed used for creating the noise."})`
- ComfyUI's own core and `comfy_extras` code: no `random.seed(` call on Python's global picker was
  found (only `np.random.seed` in `comfy_extras/nodes_dataset.py`, which is NumPy's picker).

### Installed packs here that reset Python's global picker
- A search of `REPO_comfyUI/custom_nodes` for `random.seed(` found it in
  `ComfyUI-Impact-Pack/modules/impact/wildcards.py` and in several model-loading helper files of
  `comfyui-reactor-node` and `comfyui_controlnet_aux`. This is a count of where the call exists,
  not proof of when each one runs.

---

## (d) Python facts (official docs, https://docs.python.org/3/library/random.html, 3.14.8)

- Shared global picker: "The functions supplied by this module are actually bound methods of a
  hidden instance of the random.Random class. You can instantiate your own instances of Random to
  get generators that don't share state."
- `random.seed(a)`: "Initialize the random number generator. If a is omitted or None, the current
  system time is used." ... "If a is an int, its absolute value is used directly."
- `class random.Random([seed])`: "Class that implements the default pseudo-random number generator
  used by the random module."
- Reproducibility: "By reusing a seed value, the same sequence should be reproducible from run to
  run as long as multiple threads are not running. Most of the random module's algorithms and
  seeding functions are subject to change across Python versions".
- Order matters: "For a given seed, the choices() function with equal weighting typically produces
  a different sequence than repeated calls to choice()."

In plain words: seeding the shared picker works, but anything else in ComfyUI that uses or resets
the shared picker in between can change the result. A node's own picker
(`random.Random(seed)`) is not disturbed by other nodes. Both depend on the same word lists in the
same order.

---

## (e) What was NOT found

- No Portrait Master fork, pull request, issue reply or article where the random picks were made
  to follow the seed.
- No written guide (outside Reddit, which was not read) describing a Portrait Master workaround
  such as copying the picked words back into the dropdowns.
- No ComfyUI official page that says which way (global picker vs own picker) a custom node should
  seed itself. The docs only say a seed input is "best practice ... so that the user can control
  reproducibility".
- No source explaining why Portrait Master's README says the seed gives "reproducible
  randomization" when its code never uses the seed.
- Not checked: video descriptions (none surfaced in search); forks of forks (only the 86 direct
  forks were checked).
