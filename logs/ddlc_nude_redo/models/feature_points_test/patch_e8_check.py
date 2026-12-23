p = r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_picture_conversion\sansclothes.py"
s = open(p, encoding="utf-8").read()
old = '''                why = groin_unlike(look, None, woman)
                return ("groin %.3f hip widths squared, top %.2f, strands on her mound %s, middle %.2f (no body card in this test)"'''
new = '''                why = groin_unlike(look, None, woman)
                if look.get("reach") is not None and look["reach"] > 1.0:      # E8: no higher than one hip width
                    why = (why + "; " if why else "") + (
                        "her pubic hair reaches %.2f hip widths above her crotch (at most 1.00)" % look["reach"])
                return ("groin %.3f hip widths squared, top %.2f, strands on her mound %s, middle %.2f (no body card in this test)"'''
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("ok")
