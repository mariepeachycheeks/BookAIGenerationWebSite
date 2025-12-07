#!/usr/bin/env python3
import argparse, json, os, time, urllib.parse, requests, re
from collections import defaultdict, deque

# ------------------- HTTP / base -------------------

def detect_base_url():
    for url in ("http://127.0.0.1:8000", "http://127.0.0.1:8188"):
        try:
            r = requests.get(f"{url}/system_stats", timeout=1.5)
            if r.ok:
                return url
        except Exception:
            pass
    return "http://127.0.0.1:8000"

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def deep_copy(obj):
    return json.loads(json.dumps(obj))

# ------------------- introspection du graph ComfyUI -------------------

def find_nodes_by_class(wf, class_type):
    ct = class_type.lower()
    return {nid: node for nid, node in wf.items()
            if str(node.get("class_type", "")).lower() == ct}

def build_reverse_adj(wf):
    rev = defaultdict(list)
    for dst_id, node in wf.items():
        for _, val in node.get("inputs", {}).items():
            if isinstance(val, list) and len(val) >= 2:
                src = str(val[0])
                rev[str(dst_id)].append(str(src))
    return rev

def bfs_upstream_find_first(wf, start_id, class_name_set):
    target = {c.lower() for c in class_name_set}
    rev = build_reverse_adj(wf)
    q = deque([str(start_id)])
    seen = set()
    while q:
        nid = q.popleft()
        if nid in seen:
            continue
        seen.add(nid)
        node = wf.get(nid, {})
        ctype = str(node.get("class_type", "")).lower()
        if ctype in target and nid != str(start_id):
            return nid
        for src in rev.get(nid, []):
            q.append(src)
    return None

def ref_count(wf, src_id):
    cnt = 0
    for n in wf.values():
        for v in n.get("inputs", {}).values():
            if isinstance(v, list) and len(v) >= 2 and str(v[0]) == str(src_id):
                cnt += 1
    return cnt

def next_node_id(wf):
    m = 0
    for k in wf.keys():
        try:
            m = max(m, int(k))
        except Exception:
            pass
    return str(m + 1)

def clone_node(wf, node_id):
    new_id = next_node_id(wf)
    wf[new_id] = deep_copy(wf[str(node_id)])
    return new_id

def rewire_input(node, key, new_src_id, slot_idx):
    node.setdefault("inputs", {})
    node["inputs"][key] = [str(new_src_id), slot_idx]

# ------------------- édition des prompts / KSamplers -------------------

def sanitize_prefix(s):
    safe = re.sub(r'[^A-Za-z0-9._-]+', '_', s).strip("_")
    return safe or "Image"

def set_saveimage_prefixes_add_personnage(wf, personnage):
    safe = sanitize_prefix(personnage)
    for node in wf.values():
        ct = str(node.get("class_type", "")).lower()
        if ct in ("saveimage", "enregistrer image"):
            node.setdefault("inputs", {})
            base = str(node["inputs"].get("filename_prefix", "")).rstrip("_")
            node["inputs"]["filename_prefix"] = f"{safe}_{base}_" if base else f"{safe}_"

def set_all_ksampler_clips(wf, positive_text, negative_text):
    # Applique un prompt global à tous les KSampler
    for ks in find_nodes_by_class(wf, "KSampler").values():
        ins = ks.get("inputs", {})
        for key, text in (("positive", positive_text), ("negative", negative_text)):
            if not text:
                continue
            src = ins.get(key)
            if isinstance(src, list) and len(src) >= 2:
                src_id = str(src[0])
                node = wf.get(src_id, {})
                if "inputs" in node and "text" in node["inputs"]:
                    node["inputs"]["text"] = text

def set_ksampler_clips_for_node(wf, ksampler_id, pos_text=None, neg_text=None):
    ks = wf.get(str(ksampler_id), {})
    ins = ks.get("inputs", {})
    if pos_text:
        src = ins.get("positive")
        if isinstance(src, list) and len(src) >= 2:
            src_id = str(src[0]); node = wf.get(src_id, {})
            if "inputs" in node and "text" in node["inputs"]:
                node["inputs"]["text"] = pos_text
    if neg_text:
        src = ins.get("negative")
        if isinstance(src, list) and len(src) >= 2:
            src_id = str(src[0]); node = wf.get(src_id, {})
            if "inputs" in node and "text" in node["inputs"]:
                node["inputs"]["text"] = neg_text

def optionally_set_sampler_params(wf, seed=None, steps=None, cfg=None, width=None, height=None):
    for n in wf.values():
        if n.get("class_type") == "KSampler":
            if seed  is not None: n["inputs"]["seed"]  = int(seed)
            if steps is not None: n["inputs"]["steps"] = int(steps)
            if cfg   is not None: n["inputs"]["cfg"]   = float(cfg)
    for n in wf.values():
        if n.get("class_type") in ("EmptyLatentImage", "Image Latente Vide"):
            if width  is not None: n["inputs"]["width"]  = int(width)
            if height is not None: n["inputs"]["height"] = int(height)

# --- duplication de CLIP/VAEDecode/KSampler par branche ---

def ensure_unique_chain_for_save(wf, save_id):
    """
    Pour un SaveImage donné, remonte à VAEDecode et KSampler.
    Si partagés par plusieurs sorties, clone VAEDecode et KSampler,
    et clone également les CLIP (positive/negative) reliés au KSampler cloné.
    Rebranche le SaveImage sur sa chaîne dédiée.
    Retourne l'ID du KSampler (celui dédié après clonage).
    """
    # 1) VAEDecode amont
    vae_id = bfs_upstream_find_first(wf, save_id, {"VAEDecode"})
    if not vae_id:
        return None
    # 2) KSampler amont de ce VAEDecode
    ks_id = bfs_upstream_find_first(wf, vae_id, {"KSampler"})
    if not ks_id:
        return None

    # Si VAEDecode est partagé, on clone et on rebranche ce SaveImage
    if ref_count(wf, vae_id) > 1:
        new_vae = clone_node(wf, vae_id)
        # Rebrancher le SaveImage vers new_vae
        rewire_input(wf[str(save_id)], "images", new_vae, 0)
        vae_id = new_vae

    # Si KSampler est partagé, on clone et on rebranche VAEDecode vers lui
    if ref_count(wf, ks_id) > 1:
        new_ks = clone_node(wf, ks_id)
        # Rebrancher VAEDecode.samples <- new_ks
        rewire_input(wf[str(vae_id)], "samples", new_ks, 0)
        ks_id = new_ks
    else:
        # Si pas partagé, s'assurer que le VAEDecode pointe déjà dessus (au cas où on a recréé VAE)
        rewire_input(wf[str(vae_id)], "samples", ks_id, 0)

    # Cloner CLIP positifs/négatifs si partagés avec d'autres KSampler
    ks = wf[str(ks_id)]
    for key in ("positive", "negative"):
        val = ks.get("inputs", {}).get(key)
        if isinstance(val, list) and len(val) >= 2:
            clip_id, slot = str(val[0]), val[1]
            if ref_count(wf, clip_id) > 1:
                new_clip = clone_node(wf, clip_id)
                rewire_input(ks, key, new_clip, slot)

    return ks_id

# ------------------- API prompt / historique / téléchargement -------------------

def queue_prompt(base_url, wf, outputs=None):
    try:
        payload = {"prompt": wf}
        if outputs:
            payload["outputs"] = [str(x) for x in outputs]
        r = requests.post(f"{base_url}/prompt", json=payload)
        r.raise_for_status()
        return r.json().get("prompt_id")
    except Exception:
        return None

def history_images(base_url, prompt_id):
    try:
        res = requests.get(f"{base_url}/history/{prompt_id}")
        if not res.ok or not res.text.strip():
            return [], {}
        data = res.json()
        if prompt_id not in data:
            return [], {}
        outputs = data[prompt_id].get("outputs", {})
        names = []
        for node_data in outputs.values():
            if "images" in node_data:
                for im in node_data["images"]:
                    fn = im.get("filename")
                    if fn:
                        names.append(fn)
        return names, outputs
    except Exception:
        return [], {}

def download_images(base_url, outputs, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    saved_any = False
    for node_data in outputs.values():
        if "images" in node_data:
            for im in node_data["images"]:
                fn  = im.get("filename"); sub = im.get("subfolder", "")
                if not fn:
                    continue
                view = f"{base_url}/view?filename={urllib.parse.quote(fn)}&subfolder={urllib.parse.quote(sub)}&type=output"
                try:
                    resp = requests.get(view)
                    if resp.ok:
                        out_path = os.path.join(out_dir, os.path.basename(fn))
                        with open(out_path, "wb") as f:
                            f.write(resp.content)
                        saved_any = True
                except Exception:
                    pass
    return saved_any

def wait_for_n_images_and_download(base_url, prompt_id, out_dir, expected_n):
    seen = set()
    last_name = None
    while True:
        names, outputs = history_images(base_url, prompt_id)
        if names:
            for n in names:
                seen.add(n)
            download_images(base_url, outputs, out_dir)
            last_name = sorted(seen)[-1]
            if len(seen) >= expected_n:
                return True, last_name
        time.sleep(0.3)

def set_loadimageoutput_with_remote(wf, remote_filename):
    tag = f"{remote_filename} [output]"
    for node in wf.values():
        if str(node.get("class_type", "")).lower() == "loadimageoutput":
            node.setdefault("inputs", {})
            node["inputs"]["image"] = tag
            node["inputs"]["refresh"] = "refresh"

# ------------------- parsing fichier de prompts -------------------

def parse_prompts_json(path):
    data = load_json(path)
    if isinstance(data, dict):
        data = [data]
    out = []
    for it in data:
        row = {
            "Personnage": str(it.get("Personnage", "") or "").strip() or "Image",
            "POSITIVE":   str(it.get("POSITIVE", "") or "").strip(),
            "NEGATIVE":   str(it.get("NEGATIVE", "") or "").strip(),
        }
        for i in range(1, 7):
            row[f"POSITIVE_Img{i}"] = str(it.get(f"POSITIVE_Img{i}", "") or "").strip()
            row[f"NEGATIVE_Img{i}"] = str(it.get(f"NEGATIVE_Img{i}", "") or "").strip()
        out.append(row)
    return [e for e in out if e["POSITIVE"] or any(e[f"POSITIVE_Img{i}"] for i in range(1, 7))]

def parse_prompts_txt(path):
    txt = open(path, "r", encoding="utf-8").read()
    blocks = [b.strip() for b in txt.split(";") if b.strip()]
    out = []
    for b in blocks:
        def grab(key):
            m = re.search(rf"(?mi)^\s*{re.escape(key)}\s*:\s*(.+)$", b)
            return m.group(1).strip() if m else ""
        row = {
            "Personnage": grab("Personnage") or "Image",
            "POSITIVE":   grab("POSITIVE"),
            "NEGATIVE":   grab("NEGATIVE"),
        }
        for i in range(1, 7):
            row[f"POSITIVE_Img{i}"] = grab(f"POSITIVE_Img{i}")
            row[f"NEGATIVE_Img{i}"] = grab(f"NEGATIVE_Img{i}")
        out.append(row)
    return [e for e in out if e["POSITIVE"] or any(e[f"POSITIVE_Img{i}"] for i in range(1, 7))]

def load_entries(path):
    ext = os.path.splitext(path.lower())[1]
    return parse_prompts_json(path) if ext == ".json" else parse_prompts_txt(path)

# ------------------- mapping Img1..Img6 -> SaveImage / KSampler -------------------

IMG_LABELS = [f"Img{i}" for i in range(1, 7)]

def map_img_saves(wf):
    """
    Retourne [(label, save_node_id)].
    1) cherche 'Img1'..'Img6' dans filename_prefix
    2) sinon, prend l'ordre des SaveImage restants.
    """
    saves = []
    for nid, node in wf.items():
        if str(node.get("class_type", "")).lower() in ("saveimage", "enregistrer image"):
            pref = str(node.get("inputs", {}).get("filename_prefix", ""))
            saves.append((nid, pref))
    labeled = []
    for lbl in IMG_LABELS:
        found = None
        for nid, pref in saves:
            if re.search(lbl, pref, re.IGNORECASE):
                found = nid
                break
        if found:
            labeled.append((lbl, found))
    remaining = [nid for nid, _ in saves if nid not in [sid for _, sid in labeled]]
    for lbl, nid in zip([l for l in IMG_LABELS if l not in [x for x, _ in labeled]], remaining):
        labeled.append((lbl, nid))
    return labeled

def apply_per_image_prompts_on_genim2(wf2, entry):
    """
    Pour chaque SaveImage Img1..Img6:
      - garantit une chaîne dédiée (VAEDecode + KSampler + CLIP)
      - applique POSITIVE_ImgN / NEGATIVE_ImgN si présents
    Retourne l'ensemble des IDs de KSampler édités (prompts dédiés).
    """
    edited_ksamplers = set()
    pairs = map_img_saves(wf2)
    for lbl, save_id in pairs:
        ks_id = ensure_unique_chain_for_save(wf2, save_id)
        if not ks_id:
            continue
        pos = entry.get(f"POSITIVE_{lbl}", "") or ""
        neg = entry.get(f"NEGATIVE_{lbl}", "") or ""
        if pos or neg:
            set_ksampler_clips_for_node(wf2, ks_id, pos_text=pos or None, neg_text=neg or None)
            edited_ksamplers.add(str(ks_id))
    return edited_ksamplers

def apply_global_only_to_unedited(wf, edited_ksamplers, pos_text, neg_text):
    """Applique le prompt global uniquement aux KSampler qui n'ont reçu aucun prompt dédié."""
    for ks_id, ks in find_nodes_by_class(wf, "KSampler").items():
        if str(ks_id) in edited_ksamplers:
            continue
        ins = ks.get("inputs", {})
        if pos_text:
            src = ins.get("positive")
            if isinstance(src, list) and len(src) >= 2:
                clip_id = str(src[0])
                node = wf.get(clip_id, {})
                if "inputs" in node and "text" in node["inputs"]:
                    node["inputs"]["text"] = pos_text
        if neg_text:
            src = ins.get("negative")
            if isinstance(src, list) and len(src) >= 2:
                clip_id = str(src[0])
                node = wf.get(clip_id, {})
                if "inputs" in node and "text" in node["inputs"]:
                    node["inputs"]["text"] = neg_text

# ------------------- helpers sorties -------------------

def list_saveimage_ids(wf):
    return [nid for nid, node in wf.items()
            if str(node.get("class_type", "")).lower() in ("saveimage", "enregistrer image")]

# ------------------- main -------------------

def main():
    p = argparse.ArgumentParser(description="FairyTailes — GenIm1 puis GenIm2 avec prompts Img1..Img6")
    base_dir = os.path.join(os.path.dirname(__file__), "..")
    p.add_argument("--workflow1", default=os.path.join(base_dir, "workflows", "GenIm1.json"))
    p.add_argument("--workflow2", default=os.path.join(base_dir, "workflows", "GenIm2.json"))
    p.add_argument("--prompts-file", help="prompts.json ou prompts.txt (avec POSITIVE_Img1..Img6 optionnels)")
    # fallback mono-image
    p.add_argument("--positive"); p.add_argument("--negative", default="")
    p.add_argument("--seed", type=int); p.add_argument("--steps", type=int); p.add_argument("--cfg", type=float)
    p.add_argument("--width", type=int); p.add_argument("--height", type=int)
    p.add_argument("--out", default=os.path.join(base_dir, "..", "ComfyUI", "output"))
    args = p.parse_args()

    try:
        base_url = detect_base_url()
        wf1_base = load_json(args.workflow1)
        wf2_base = load_json(args.workflow2)

        entries = []
        if args.prompts_file and os.path.exists(args.prompts_file):
            entries = load_entries(args.prompts_file)
        elif args.positive:
            entries = [{"Personnage": "Image", "POSITIVE": args.positive, "NEGATIVE": args.negative}]
        if not entries:
            return

        for e in entries:
            # --- Workflow 1 : génération du personnage ---
            wf1 = deep_copy(wf1_base)
            set_all_ksampler_clips(wf1, e.get("POSITIVE", ""), e.get("NEGATIVE", ""))
            set_saveimage_prefixes_add_personnage(wf1, e["Personnage"])
            optionally_set_sampler_params(wf1, args.seed, args.steps, args.cfg, args.width, args.height)

            outputs_wf1 = list_saveimage_ids(wf1)
            expected1 = max(1, len(outputs_wf1))
            pid1 = queue_prompt(base_url, wf1, outputs=outputs_wf1)
            if not pid1:
                continue
            _, last_remote = wait_for_n_images_and_download(base_url, pid1, args.out, expected1)
            if not last_remote:
                continue

            # --- Workflow 2 : 6 scènes avec prompts dédiés ---
            wf2 = deep_copy(wf2_base)
            set_loadimageoutput_with_remote(wf2, last_remote)
            set_saveimage_prefixes_add_personnage(wf2, e["Personnage"])

            # (A) prompts Img1..Img6 -> KSamplers dédiés
            edited = apply_per_image_prompts_on_genim2(wf2, e)

            # (B) prompt global uniquement sur les branches non éditées
            apply_global_only_to_unedited(
                wf2, edited,
                e.get("POSITIVE", ""),
                e.get("NEGATIVE", "")
            )

            optionally_set_sampler_params(wf2, args.seed, args.steps, args.cfg, args.width, args.height)

            outputs_wf2 = list_saveimage_ids(wf2)
            expected2 = max(1, len(outputs_wf2))
            pid2 = queue_prompt(base_url, wf2, outputs=outputs_wf2)
            if not pid2:
                continue
            wait_for_n_images_and_download(base_url, pid2, args.out, expected2)

            print(f"Images générées pour {e['Personnage']} (1 perso + {expected2} scènes).")

    except KeyboardInterrupt:
        pass
    except Exception as ex:
        import traceback
        print(f"ERROR: {ex}", flush=True)
        traceback.print_exc()

if __name__ == "__main__":
    main()
