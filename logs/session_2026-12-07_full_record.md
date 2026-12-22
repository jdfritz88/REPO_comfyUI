# Session record - 2026-12-07

(Work after midnight, from 00:04, is in `session_2026-12-08_full_record.md`. The work of the 6th, before midnight, was
written into `session_2026-12-05_full_record.md`, where that session was still running.)

## The recipes k02a, k02b, k02c, and the rules around them

- k02's settings were frozen as **k02a** at the user's word, written into the rulebook (B9) and the playbook as a
  generic recipe: pose reading, skeleton, ControlNet Union at 0.8, red garment ellipses, the pose sentences, a 0.6
  detail pass. The Yuri menu picture was chosen as k02c's first use.
- The user's correction: the recipes are generic, no woman named; each version must improve on the one before; women's
  parameters sit in the specs section. B10 (k02b) and B11/B11a (k02c and its check stage) were written that way.
- Rulebook spec section: the measured numbers moved into it at the user's word ("All the specs need to rest in the
  rulebook") — skin target, nipple height/colour/place, pubic limits, the wig numbers — each under her own woman and in
  the summary table; the playbook section 4 keeps no numbers, only pointers.
- Check visibility: `check_visibility.py`, ten tests over six pictures, one question per line (can the check find its
  target). Built and fixed: a pose class first, hips/shoulders/head place from her outline, person finder given her
  outline box, a face built from her skin, the brow strip with the darkest fifth, the groin zone, "looked, none".
  Result: 0 blind lines on all three kept versions; the DWPose chin bug (left at 0,0) killed every chest measure and
  was fixed.
- k02b was made at the user's order: three versions, seeds …123/…124/…125; the user liked …124 alone, called the others
  progress. Images labelled; labels corrected to say what was liked.

## The Yuri picture and the mapper as a node

- The user pointed to `complete\gui\menu_art_y.png` — body turned away, head turned back, 481 × 1080 on purpose — as
  the k02c picture, not to be run until seen.
- The mapper became a real stage: `custom_nodes/freedom_pose_map/nodes.py` (`FreedomPoseMap`) reads the pose, draws the
  skeleton, finds the clothes and writes the pose words itself, no AI. The harness calls it once per picture.
- Batch box: a picture whose folder does not name her is now accepted by its file name (`menu_art_y` → yuri);
  `woman_of`, `resolve_photo` and `base_job` changed for it. The harness gained the picture's own shape (long side 1536).
- Runs k01–k09 on the Yuri picture: skeleton plus flat silhouette gave a three-quarter body and a deformed butt (the
  user's complaint); depth control was introduced from the Qwen ControlNet developer notes (0.65, end 30 %, refine
  0.45), which produced real backs but edge-spike nipples; the user picked the skeleton 0.6 + clothes-mask run for its
  kept arm, restored as k08; labels follow every image.
