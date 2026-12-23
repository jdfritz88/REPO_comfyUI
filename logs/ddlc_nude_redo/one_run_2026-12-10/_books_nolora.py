R = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10\steps.md"
s = open(R, "rb").read().decode("utf-8")
a = "its card naming each drop**"
n = ("its card naming each drop** **No LoRA is loaded** - the angle LoRA was uninstalled on 2026-12-22 and the map and "
     "the words carry the angle alone.")
assert a in s and s.count(a) == 1
open(R, "wb").write(s.replace(a, n, 1).encode("utf-8"))
print("ok steps.md")

P = r"F:\Apps\freedom_system\REPO_comfyUI\codex\Claudes_Fashion_Nude_Playbook.md"
t = open(P, "rb").read().decode("cp1252")
m = t.index("**upto50e is upto50d")
head, block = t[:m], t[m:]
a2 = "cfg is 3.0, steps 25, sampler euler, scheduler simple;"
n2 = ("cfg is 3.0, steps 25, sampler euler, scheduler simple, and no LoRA is loaded - the angle LoRA was uninstalled on "
      "2026-12-22 and the map and the words carry the angle alone;")
assert a2 in block
open(P, "wb").write((head + block.replace(a2, n2, 1)).encode("cp1252"))
print("ok upto50e")
